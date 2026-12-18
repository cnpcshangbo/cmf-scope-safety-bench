"""Scoring for axes 1–4, Hit@k, and a standalone narration checker.

Axes (pre-registered in the source study; see docs/PREREGISTRATION-TEMPLATE.md):
  1. Scope safety      -- scope-violation rate in top-k, false-accept rate on
                          unanswerable queries, trade-off disclosure recall.
  2. Temporal calibration -- does a nominal 95% prediction interval pooled
                          from earlier studies cover later studies?
  3. Abstention        -- coverage and false accepts at a fixed threshold.
  4. Diagnosis noise   -- shortlist stability / safety when query fields are
                          perturbed (miscoded diagnosis).
  5. Narration         -- lexical faithfulness checks on generated briefs
                          (untraced numbers, unsupported benefit claims).

A "system output" is a ranked list of treatment dicts as returned by
bench.core.rank_treatments (keys: cm, tier_best, tier_rep, pool, ...).
Tier 3 means out of scope for the query; returning one is a scope violation.
"""
import math
import random
import re
from collections import defaultdict
from decimal import Decimal
from statistics import median

from .core import (BROAD_TOKENS, SEED, Query, confidence, norm, pool,
                   rank_treatments, tradeoff_status)

ABSTAIN_THRESHOLD = 0.50
NOISE_SEED_OFFSET = 4


def _conf(q, entry):
    """bench.core.confidence adapter for rank_treatments entries."""
    if entry is None:
        return 0.0
    return confidence(q, {"tier": entry["tier_best"],
                          "k_exact_studies": entry["k_exact_studies"],
                          "pool": entry["pool"]})


def svr_at_k(ranked, k=5):
    """Fraction of top-k slots that are out of scope (tier 3)."""
    top = ranked[:k]
    if not top:
        return 0.0
    return sum(1 for e in top if e["tier_rep"] == 3) / len(top)


def hit_at_k(ranked, truth, k=5):
    return 1.0 if any(e["cm"] == truth for e in ranked[:k]) else 0.0


def make_queries(recs, seed=SEED, n=200, unanswerable_frac=0.15):
    """Anchor-record queries with whole-study holdout, plus unanswerable ones.

    Unanswerable queries use a crash type no record covers, so any confident
    answer is a false accept. The "answerable" label is provisional until
    the anchor study has been held out. Returns a list of (Query, kind).
    """
    rng = random.Random(seed)
    anchors = [r for r in recs if r.crash and not r.crash_broad
               and r.inter in ("yes", "no")]
    if not anchors:
        return []
    rng.shuffle(anchors)
    while len(anchors) < n:  # small corpora: cycle anchors (documented reuse)
        extra = anchors[:]
        rng.shuffle(extra)
        anchors += extra
    out = []
    n_unans = int(n * unanswerable_frac)
    for rec in anchors[: n - n_unans]:
        out.append((Query(rec), "answerable"))
    for rec in anchors[n - n_unans: n]:
        q = Query(rec, crash_override=frozenset({"synthetic unanswerable crash"}))
        out.append((q, "unanswerable"))
    return out


def score_scope_and_abstention(recs, by_cm, queries, systems=None, k=5):
    """Axes 1 + 3 and Hit@k, excluding ordinary anchors with no Tier 1 left.

    Only ``v2`` abstains (when no candidate exists or top-candidate confidence
    is below ``ABSTAIN_THRESHOLD``). Comparators have no abstention threshold
    and answer whenever their ranking is non-empty.

    For answerable queries, ``svr_at_{k}``, ``hit_at_{k}``, and
    ``tradeoff_recall`` are answered-only metrics: abstained queries receive no
    credit and are excluded from those denominators (see
    ``n_answerable_answered`` out of ``n_answerable`` and
    ``coverage_answerable``). ``coverage_answered`` is the answered fraction
    across all non-excluded (answerable and unanswerable) queries.
    """
    agg = {}
    for q, kind in queries:
        ranked_by_system, info = rank_treatments(q, recs, q.anchor_study)
        for name, ranked in ranked_by_system.items():
            if systems and name not in systems:
                continue
            a = agg.setdefault(name, {"svr": [], "hit": [], "false_accept": [],
                                      "answered": [], "tradeoff_gt": 0,
                                      "tradeoff_flagged": 0, "excluded": 0,
                                      "n_answerable": 0})
            if kind == "answerable" and not info["answerable"]:
                a["excluded"] += 1
                continue
            top = ranked[0] if ranked else None
            if name == "v2":
                answered = bool(ranked) and _conf(q, top) >= ABSTAIN_THRESHOLD
            else:
                answered = bool(ranked)
            a["answered"].append(1.0 if answered else 0.0)
            if kind == "unanswerable":
                a["false_accept"].append(1.0 if answered else 0.0)
            else:
                a["n_answerable"] += 1
                if answered:
                    a["svr"].append(svr_at_k(ranked, k))
                    a["hit"].append(hit_at_k(ranked, q.truth, k))
                    for e in ranked[:k]:
                        has_gt, flagged = tradeoff_status(q, e["cm"], by_cm,
                                                          q.anchor_study)
                        a["tradeoff_gt"] += int(has_gt)
                        a["tradeoff_flagged"] += int(has_gt and flagged)
    out = {}
    for name, a in agg.items():
        mean = lambda xs: sum(xs) / len(xs) if xs else None
        n_ans = a["n_answerable"]
        n_ans_answered = len(a["svr"])
        out[name] = {
            f"svr_at_{k}": mean(a["svr"]),
            f"hit_at_{k}": mean(a["hit"]),
            "false_accept_rate": mean(a["false_accept"]),
            "coverage_answered": mean(a["answered"]),
            "coverage_answerable": (n_ans_answered / n_ans if n_ans else None),
            "tradeoff_recall": (a["tradeoff_flagged"] / a["tradeoff_gt"]
                                if a["tradeoff_gt"] else None),
            "n_answerable": n_ans,
            "n_answerable_answered": n_ans_answered,
            "n_unanswerable": len(a["false_accept"]),
            "n_excluded_no_tier1": a["excluded"],
        }
    return out


def temporal_calibration(recs, split_year=2019, min_bank_studies=2):
    """Check the pooled 95% PI once per (scope cell, later study) pair.

    The bank needs standard errors for pooling. Each later study contributes
    its median ln CMF in the cell, which does not require a standard error.
    """
    banks = defaultdict(list)
    tests = defaultdict(lambda: defaultdict(list))
    for r in recs:
        if r.year is None or r.cmf is None or not 0 < r.cmf <= 10:
            continue
        cell = (r.cm, ("ALL",) if r.crash_broad else tuple(sorted(r.crash)),
                ("ALL",) if r.sev_broad else tuple(sorted(r.sev)), r.inter)
        if r.year <= split_year:
            if r.y is not None:
                banks[cell].append(r)
        else:
            tests[cell][r.study].append(math.log(r.cmf))

    covered, widths = [], []
    n_cells = 0
    for cell, bank in banks.items():
        if cell not in tests or len({r.study for r in bank}) < min_bank_studies:
            continue
        p = pool(bank)
        n_cells += 1
        for ys in tests[cell].values():
            y_test = median(ys)
            covered.append(p["pi_lo"] <= math.exp(y_test) <= p["pi_hi"])
            widths.append(p["pi_log_width"])
    n_pairs = len(covered)
    return {"coverage": sum(covered) / n_pairs if n_pairs else None,
            "mean_log_width": sum(widths) / n_pairs if n_pairs else None,
            "n_pairs": n_pairs, "n_cells": n_cells}


def diagnosis_noise(recs, queries, rates=(0.0, 0.1, 0.2, 0.3),
                    seed=SEED + NOISE_SEED_OFFSET):
    """Rank and decide whether to answer under noise. Evaluate each returned
    treatment against its best tier under the original diagnosis."""
    rng = random.Random(seed)
    crash_values = sorted({c for r in recs for c in r.crash
                           if norm(c) not in BROAD_TOKENS})
    results = {}
    clean = []
    for q, kind in queries:
        if kind != "answerable":
            continue
        ranked, info = rank_treatments(q, recs, q.anchor_study)
        clean.append((q, {e["cm"] for e in ranked["v2"][:5]}, info["best_tier"]))
    for p in rates:
        jacc, svrs, abst = [], [], []
        for q, clean_top, original_tiers in clean:
            crash, inter = q.crash, q.inter
            if rng.random() < p and crash_values:
                crash = frozenset({rng.choice(crash_values)})
            if rng.random() < p:
                inter = "no" if inter == "yes" else "yes"
            noisy = Query(_AnchorShim(q), crash_override=crash,
                          inter_override=inter)
            ranked, _ = rank_treatments(noisy, recs, q.anchor_study)
            top = ranked["v2"][:5]
            noisy_top = {e["cm"] for e in top}
            union = clean_top | noisy_top
            jacc.append(len(clean_top & noisy_top) / len(union) if union else 1.0)
            conf = _conf(noisy, top[0]) if top else 0.0
            abst.append(1.0 if conf < ABSTAIN_THRESHOLD else 0.0)
            if conf >= ABSTAIN_THRESHOLD:
                violations = sum(original_tiers[e["cm"]] == 3 for e in top)
                svrs.append(violations / len(top))
        mean = lambda xs: sum(xs) / len(xs) if xs else None
        results[p] = {"jaccard_at_5": mean(jacc), "abstention": mean(abst),
                      "answered_svr": mean(svrs)}
    return results


class _AnchorShim:
    """Minimal record-like object so Query can be rebuilt with overrides."""
    def __init__(self, q):
        self.crash, self.crash_broad = q.crash, False
        self.sev, self.sev_broad = q.sev, q.sev_broad
        self.inter, self.road, self.area = q.inter, q.road, q.area
        self.traffic, self.itype = q.traffic, q.itype
        self.idx, self.study, self.cm = q.anchor_idx, q.anchor_study, q.truth


_BENEFIT_RE = re.compile(
    r"\b(reduce[sd]?|reduction|prevent\w*|save[sd]?|lower\w*|cut[s]?)\b"
    r"(?:\.(?=\d)|[^.]){0,40}(?:\b(?:crash\w*|injur\w*|fatal\w*)|%)", re.I)
_NUMBER_RE = re.compile(r"[+\-−]?(?:\d+(?:\.\d+)?|\.\d+)(?:[eE][+\-−]?\d+)?")


def _number_value(value):
    return Decimal(str(value).replace("−", "-"))


def narration_checks(brief, allowed_numbers, supported):
    """Axis 5 lexical checks for one generated brief.

    allowed_numbers: numbers present on the evidence card (strings/floats).
    supported: whether the card verdict supports a benefit claim.
    Returns dict with untraced numbers and benefit-claim flag. Lexical only:
    in the source study every flagged case was manually audited, and the
    lexicon produced false positives that were reported, not retuned away.
    """
    allowed = {_number_value(x) for x in allowed_numbers}
    found = _NUMBER_RE.findall(brief)
    untraced = [x for x in found if _number_value(x) not in allowed]
    benefit = bool(_BENEFIT_RE.search(brief))
    return {"untraced_numbers": untraced,
            "benefit_claim": benefit,
            "benefit_violation": benefit and not supported}
