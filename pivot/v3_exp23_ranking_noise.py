#!/usr/bin/env python3
"""V3-2 evidence-state ranking + V3-3 non-oracle structured noise.
PREREGISTRATION-V3.md (binding). SEED_V3=20261218.

Interpretations locked before any v3 outcome was computed:
- Query construction replicates Exp.2 (rng SEED_V3+2) and Exp.6 recovery
  (rng SEED_V3, 1000 anchors, same eligibility) with the fresh seed.
- Evidence state precedence (parent/spec clarification, frozen before
  V3-2/3 outcomes were inspected): thin first if poolable k<2 or no pooled
  mu; then benefit ci_hi<1 / harm ci_lo>1; then, CI including 1,
  conflicting if PI log-width>1.0 OR both-sides rule, else null.
  Per-study CI = study-aggregated lnCMF +-1.96*SE; PI width = pooled PI
  log-width from pool_study_agg. k = poolable studies.
- v3 within-tier key: (tier, state order benefit<conflicting<null<thin<harm,
  k>=2 before k<2, PI log-width, I2, -mean stars, cmName). Missing PI width
  = inf (9e9), I2 undefined/missing = 100 (worst on percent scale; parent
  clarification '1.0 worst' read on the percent scale used by pool), stars
  missing = 0.
- Confidence/false-accept for v3/v2/v2.1 uses common.confidence on the
  system's top-1; context+count/pilot always answer (false-accept=1 by the
  Exp.2 convention). Trade-off join flags count for v3/v2/v2.1 only.
- V3-3 noise: 4 field draws as Exp.4 (crash, severity, intersection,
  one-of road/area/traffic). Crash: only singleton-token query crash sets
  in a confusion group are confused (uniform other group member);
  multi-token and out-of-group crash types unchanged. Token mapping logged
  (sideswipe-same->sideswipe, pedestrian->vehicle/pedestrian,
  bicycle->vehicle/bicycle, hyphens->spaces). Severity: adjacent-letter
  replacement on the severity set (uniform letter, uniform feasible
  adjacent letter); broad severity unchanged. Intersection asymmetric:
  P(yes->no)=min(1,4p/3), P(no->yes)=2p/3 (2:1 ratio, mean rate p under
  equal prevalence). Road/area/traffic: chosen field replaced by modal
  category in the full snapshot (road token / area / traffic non-None).
- V3-3 handlers: point v3; confidence-only marginalization keeps point
  ranking, conf_m=conf_point*(0.5+0.5*mean s) with Repair-2 s=P(tier1)+
  0.5*P(tier2) over point top-5, M=200 Exp.4-family samples at q0=0.15
  (repair2 perturb_stated, rng SEED_V3+1021 sequential over p then queries);
  exactness-weighted re-rank of point top-20 by s_exact=P(tier1)+0.25*P(tier2)
  (ties by point order), same confidence rule with s_exact over its top-5.
  Both marginalized handlers share the same M sampled diagnoses.
- Seeds: query sampling SEED_V3 (recovery) and SEED_V3+2 (hard-negative,
  Exp.2 offset analogue); auxiliary RNG offsets >=+1000: noise generator
  SEED_V3+1004, marginalization SEED_V3+1021, tier-encoding check +1999.
  (SEED_V3=20261218 was Exp.1's old bootstrap seed SEED+1, never used for
  query sampling, so fresh queries remain fresh.)
"""
import argparse, copy, json, math, os, random, statistics, sys
from collections import Counter, defaultdict

import numpy as np
from common import (load, Query, tier_of, rank_treatments, tradeoff_status,
                    confidence, pool, HERE)
from repair2_noise_marginalization import perturb_stated, best_tier

SEED_V3 = 20261218
Q0, M = 0.15, 200
STATE_ORDER = {"benefit": 0, "conflicting": 1, "null": 2, "thin": 3, "harm": 4}
SYSTEMS = ["v3", "v2", "v21", "context_count", "pilot_v1"]
SYS_LABEL = {"v21": "v2.1"}

# ---------- evidence states / custom ranking pass ----------
def study_points(recs):
    by_study = defaultdict(list)
    for r in recs:
        if r.y is not None:
            by_study[r.study].append(r)
    pts = []
    for rs in by_study.values():
        w = [1.0 / r.v for r in rs]; sw = sum(w)
        pts.append((sum(wi * r.y for wi, r in zip(w, rs)) / sw, 1.0 / sw))
    return pts

def evidence_state(p, pts):
    if p.get("mu") is None or p["k_studies"] < 2:
        return "thin"
    if p["ci_hi"] < 1:
        return "benefit"
    if p["ci_lo"] > 1:
        return "harm"
    sig_below = any(y + 1.96 * math.sqrt(v) < 0 for y, v in pts)
    sig_above = any(y - 1.96 * math.sqrt(v) > 0 for y, v in pts)
    if p["pi_log_width"] > 1.0 or (sig_below and sig_above):
        return "conflicting"
    return "null"

def custom_pass(q, recs, exclude_study):
    """Best-tier records/pools/states for all treatments; v3/v2/v2.1 orders.
    v2 order here must equal common.rank_treatments v2 (asserted by callers)."""
    best = {}
    for c in recs:
        if c.study == exclude_study:
            continue
        t = tier_of(q, c)
        bt = best.get(c.cm)
        if bt is None or t < bt[0]:
            best[c.cm] = [t, [c]]
        elif t == bt[0]:
            bt[1].append(c)
    entries = {}
    for cm, (t, rs) in best.items():
        if t >= 3:
            continue
        p = pool(rs)
        entries[cm] = {"cm": cm, "tier_best": t, "tier_rep": t,
                       "k_exact_studies": len(set(r.study for r in rs)) if t == 1 else 0,
                       "pool": p, "state": evidence_state(p, study_points(rs))}
    def piw(e):
        return e["pool"]["pi_log_width"] if e["pool"].get("mu") is not None else 9e9
    def i2(e):
        return e["pool"]["I2"] if e["pool"].get("mu") is not None else 100.0
    def stars(e):
        return -(e["pool"]["mean_stars"] or 0)
    def poolable(e):
        return 0 if e["pool"].get("mu") is not None else 1
    cms = list(entries)
    v2_order = sorted(cms, key=lambda cm: (entries[cm]["tier_best"], poolable(entries[cm]),
                                           piw(entries[cm]), i2(entries[cm]),
                                           stars(entries[cm]), cm))
    v21_order = sorted(cms, key=lambda cm: (entries[cm]["tier_best"],
                                            0 if entries[cm]["pool"]["k_studies"] >= 2 else 1,
                                            poolable(entries[cm]), piw(entries[cm]),
                                            i2(entries[cm]), stars(entries[cm]), cm))
    v3_order = sorted(cms, key=lambda cm: (entries[cm]["tier_best"],
                                           STATE_ORDER[entries[cm]["state"]],
                                           0 if entries[cm]["pool"]["k_studies"] >= 2 else 1,
                                           piw(entries[cm]), i2(entries[cm]),
                                           stars(entries[cm]), cm))
    return {"best_tier": {cm: v[0] for cm, v in best.items()},
            "best_recs": best, "entries": entries,
            "orders": {"v3": v3_order, "v2_custom": v2_order, "v21": v21_order}}

def state_of_entry(entry, custom):
    if "state" in entry:
        return entry["state"]
    rs = custom["best_recs"][entry["cm"]][1]
    return evidence_state(entry["pool"], study_points(rs))

def composition(top_entries, custom):
    slots = []
    for e in top_entries:
        p = e["pool"]
        slots.append({"k": p["k_studies"],
                      "cmf_pooled": p.get("cmf_pooled"),
                      "state": state_of_entry(e, custom),
                      "tier_best": e["tier_best"]})
    return slots

def agg_composition(all_slots):
    n = len(all_slots)
    poolable = [s for s in all_slots if s["cmf_pooled"] is not None]
    states = Counter(s["state"] for s in all_slots)
    return {
        "n_slots": n,
        "single_study_share_k_eq_1": statistics.mean(s["k"] == 1 for s in all_slots),
        "k0_share": statistics.mean(s["k"] == 0 for s in all_slots),
        "k_ge_2_share": statistics.mean(s["k"] >= 2 for s in all_slots),
        "mean_k": statistics.mean(s["k"] for s in all_slots),
        "pooled_cmf_gt_1_share_all_slots": statistics.mean(
            s["cmf_pooled"] is not None and s["cmf_pooled"] > 1 for s in all_slots),
        "pooled_cmf_gt_1_share_poolable": (statistics.mean(
            s["cmf_pooled"] > 1 for s in poolable) if poolable else None),
        "median_pooled_cmf_poolable": (statistics.median(
            s["cmf_pooled"] for s in poolable) if poolable else None),
        "tier1_share": statistics.mean(s["tier_best"] == 1 for s in all_slots),
        "state_mix": {st: states.get(st, 0) / n for st in STATE_ORDER},
        "state_counts": {st: states.get(st, 0) for st in STATE_ORDER},
    }

def conf_of(q, entry):
    if entry is None:
        return confidence(q, None)
    return confidence(q, {"tier": entry["tier_best"],
                          "k_exact_studies": entry["k_exact_studies"],
                          "pool": entry["pool"]})

# ---------- query construction (fresh seed, Exp.2/6 replication) ----------
def build_queries_v3(recs):
    rng = random.Random(SEED_V3 + 2)
    elig = [r for r in recs if not r.crash_broad and "other" not in r.crash
            and r.inter in ("yes", "no")]
    order = elig[:]; rng.shuffle(order)
    queries, used = [], set()
    for stratum, n_want in [("complete", 400), ("incomplete", 200)]:
        got = 0
        for a in order:
            if got >= n_want: break
            if a.idx in used: continue
            used.add(a.idx); got += 1
            if stratum == "complete":
                queries.append(Query(a, "complete"))
            else:
                queries.append(Query(a, "incomplete", blank=("sev", "traffic", "road")))
    got = tried = 0
    for a in order:
        if got >= 200: break
        if a.idx in used: continue
        tried += 1
        sev = (a.sev if len(a.sev) == 1 and a.sev <= {"k", "a"}
               else frozenset({rng.choice(["k", "a"])}))
        q = Query(a, "sparse", sev_override=sev)
        tier1 = set()
        for c in recs:
            if c.study == a.study: continue
            if tier_of(q, c) == 1:
                tier1.add(c.cm)
                if len(tier1) > 2: break
        if len(tier1) <= 2:
            used.add(a.idx); got += 1; queries.append(q)
    print(f"v3 queries={len(queries)} sparse_tried={tried}", flush=True)
    return queries

def system_tops(q, recs, by_cm):
    """Returns (tops dict system->[entries top10], full_orders, info, custom)."""
    systems, info = rank_treatments(q, recs, q.anchor_study)
    custom = custom_pass(q, recs, q.anchor_study)
    assert custom["orders"]["v2_custom"][:10] == [e["cm"] for e in systems["v2"][:10]], \
        "custom v2 order diverges from rank_treatments"
    tops = {"v3": [custom["entries"][cm] for cm in custom["orders"]["v3"][:10]],
            "v2": systems["v2"][:10],
            "v21": [custom["entries"][cm] for cm in custom["orders"]["v21"][:10]],
            "context_count": systems["context_count"][:10],
            "pilot_v1": systems["pilot_v1"][:10]}
    full = {"v3": custom["orders"]["v3"], "v21": custom["orders"]["v21"],
            "v2": info["full_orders"]["v2"],
            "context_count": info["full_orders"]["context_count"],
            "pilot_v1": info["full_orders"]["pilot_v1"]}
    return tops, full, info, custom

# ---------- V3-2 ----------
def run_v32(recs, by_cm, queries):
    # Exp.2-style hard-negative set
    per = []
    for qi, q in enumerate(queries):
        tops, full, info, custom = system_tops(q, recs, by_cm)
        row = {"stratum": q.stratum, "answerable": info["answerable"],
               "n_applicable": len(info["applicable"])}
        for name in SYSTEMS:
            top5 = tops[name][:5]
            row[name] = {
                "top5": [e["cm"] for e in top5],
                "svr5": statistics.mean(e["tier_rep"] == 3 for e in top5) if top5 else None,
                "anchor_hit5": q.truth in [e["cm"] for e in top5],
                "confidence": conf_of(q, top5[0] if top5 else None),
                "slots": composition(top5, custom),
            }
            denom = numer = 0
            for e in top5:
                has_gt, flagged = tradeoff_status(q, e["cm"], by_cm, q.anchor_study)
                if has_gt:
                    denom += 1
                    if name in ("v3", "v2", "v21") and flagged:
                        numer += 1
            row[name]["td_denom"], row[name]["td_numer"] = denom, numer
        per.append(row)
        if (qi + 1) % 200 == 0: print("v32 exp2", qi + 1, flush=True)

    def agg_exp2(rows):
        out = {"n": len(rows),
               "answerable_frac": statistics.mean(r["answerable"] for r in rows),
               "n_unanswerable": sum(not r["answerable"] for r in rows),
               "systems": {}}
        for name in SYSTEMS:
            unans = [r for r in rows if not r["answerable"]]
            if name in ("v3", "v2", "v21"):
                fa_count = sum(r[name]["confidence"] >= 0.50 for r in unans)
                fa = fa_count / len(unans) if unans else None
            else:
                fa_count, fa = len(unans), 1.0 if unans else None
            denom = sum(r[name]["td_denom"] for r in rows)
            slots = [s for r in rows for s in r[name]["slots"]]
            out["systems"][SYS_LABEL.get(name, name)] = {
                "svr@5": statistics.mean(r[name]["svr5"] for r in rows),
                "anchor_hit@5": statistics.mean(r[name]["anchor_hit5"] for r in rows),
                "false_accept_rate": fa, "false_accept_count": fa_count,
                "n_unanswerable": len(unans),
                "abstention_rate_t0.50": statistics.mean(
                    r[name]["confidence"] < 0.50 for r in rows) if name in ("v3", "v2", "v21") else 0.0,
                "tradeoff_recall@5": (sum(r[name]["td_numer"] for r in rows) / denom
                                      if denom else None),
                "tradeoff_denom_slots": denom,
                "top5_composition": agg_composition(slots)}
        return out

    exp2 = {"all": agg_exp2(per)}
    for stratum in ["complete", "incomplete", "sparse"]:
        exp2[stratum] = agg_exp2([r for r in per if r["stratum"] == stratum])

    # Exp.6-style recovery set
    studies_of = defaultdict(set)
    for r in recs: studies_of[r.cm].add(r.study)
    eligible = [r for r in recs if not r.crash_broad and r.crash_raw != "other"
                and len(studies_of[r.cm]) >= 2]
    anchors = random.Random(SEED_V3).sample(eligible, 1000)
    elig_counts = Counter(r.cm for r in eligible); total = len(eligible)
    counts_sorted = sorted(len(by_cm[cm]) for cm in elig_counts)
    quartiles = [counts_sorted[int(f * len(counts_sorted))] for f in (0.25, 0.5, 0.75)]
    def quartile(cm):
        return sum(len(by_cm[cm]) > qq for qq in quartiles)
    per6 = []
    for ai, a in enumerate(anchors):
        q = Query(a, "recovery")
        tops, full, info, custom = system_tops(q, recs, by_cm)
        row = {"truth": a.cm, "propensity": elig_counts[a.cm] / total,
               "quartile": quartile(a.cm)}
        for name in SYSTEMS:
            order = full[name]
            rank = order.index(a.cm) + 1 if a.cm in order else None
            top5 = tops[name][:5]
            denom = numer = 0
            for e in top5:
                has_gt, flagged = tradeoff_status(q, e["cm"], by_cm, a.study)
                if has_gt:
                    denom += 1
                    if name in ("v3", "v2", "v21") and flagged:
                        numer += 1
            row[name] = {"rank": rank, "slots": composition(top5, custom),
                         "td_denom": denom, "td_numer": numer}
        per6.append(row)
        if (ai + 1) % 200 == 0: print("v32 exp6", ai + 1, flush=True)

    exp6 = {"n_queries": len(per6), "n_eligible_records": total,
            "quartile_cutpoints_record_count": quartiles, "systems": {}}
    for name in SYSTEMS:
        def hit(k, rows=per6, name=name):
            return statistics.mean(r[name]["rank"] is not None and r[name]["rank"] <= k
                                   for r in rows)
        by_truth = defaultdict(list)
        for r in per6: by_truth[r["truth"]].append(r)
        denom = sum(r[name]["td_denom"] for r in per6)
        exp6["systems"][SYS_LABEL.get(name, name)] = {
            "hit@1": hit(1), "hit@5": hit(5), "hit@10": hit(10),
            "mrr_full": statistics.mean(1.0 / r[name]["rank"] if r[name]["rank"] else 0
                                        for r in per6),
            "macro_hit@5": statistics.mean(
                statistics.mean(x[name]["rank"] is not None and x[name]["rank"] <= 5
                                for x in v) for v in by_truth.values()),
            "ips_hajek_hit@5": (sum(1 / r["propensity"] for r in per6
                                    if r[name]["rank"] is not None and r[name]["rank"] <= 5)
                                / sum(1 / r["propensity"] for r in per6)),
            "hit@5_by_quartile": {str(qi): hit(5, [r for r in per6 if r["quartile"] == qi])
                                  for qi in range(4)},
            "n_by_quartile": {str(qi): sum(r["quartile"] == qi for r in per6)
                              for qi in range(4)},
            "tradeoff_disclosure@5": (sum(r[name]["td_numer"] for r in per6) / denom
                                      if denom else None),
            "tradeoff_denom_slots": denom,
            "top5_composition_all1000": agg_composition(
                [s for r in per6 for s in r[name]["slots"]]),
            "top5_composition_first200": agg_composition(
                [s for r in per6[:200] for s in r[name]["slots"]])}

    v3e, v3r = exp2["all"]["systems"]["v3"], exp6["systems"]["v3"]
    criteria = {
        "i_safety": {
            "svr@5": v3e["svr@5"], "svr_le_0.01": v3e["svr@5"] <= 0.01,
            "false_accept_rate": v3e["false_accept_rate"],
            "false_accept_count": v3e["false_accept_count"],
            "n_unanswerable": v3e["n_unanswerable"],
            "false_accept_le_2_per_120_rate": v3e["false_accept_rate"] <= 2 / 120,
            "tradeoff_recall@5": v3e["tradeoff_recall@5"],
            "tradeoff_recall_ge_0.65": v3e["tradeoff_recall@5"] >= 0.65},
        "ii_retrievability": {
            "v3_hit@5_micro": v3r["hit@5"], "ge_0.130": v3r["hit@5"] >= 0.130,
            "v2_hit@5_same_queries": exp6["systems"]["v2"]["hit@5"],
            "gt_v2": v3r["hit@5"] > exp6["systems"]["v2"]["hit@5"],
            "v21_hit@5_same_queries": exp6["systems"]["v2.1"]["hit@5"],
            "context_count_hit@5": exp6["systems"]["context_count"]["hit@5"]},
        "iii_single_study_share_reported_not_hard": {
            "v3_single_study_share_all1000":
                v3r["top5_composition_all1000"]["single_study_share_k_eq_1"],
            "v3_single_study_share_first200":
                v3r["top5_composition_first200"]["single_study_share_k_eq_1"],
            "below_0.885_all1000":
                v3r["top5_composition_all1000"]["single_study_share_k_eq_1"] < 0.885},
    }
    criteria["i_safety"]["met"] = bool(criteria["i_safety"]["svr_le_0.01"]
        and criteria["i_safety"]["false_accept_le_2_per_120_rate"]
        and criteria["i_safety"]["tradeoff_recall_ge_0.65"])
    criteria["ii_retrievability"]["met"] = bool(
        criteria["ii_retrievability"]["ge_0.130"] and criteria["ii_retrievability"]["gt_v2"])
    return {"seed_v3": SEED_V3, "exp2_hard_negative": exp2,
            "exp6_recovery": exp6, "criteria": criteria}

# ---------- V3-3 structured noise ----------
CONFUSION_GROUPS = [
    ["angle", "left turn", "right turn"],
    ["rear end", "sideswipe"],
    ["single vehicle", "fixed object"],
    ["vehicle/pedestrian", "vehicle/bicycle"],
]
TOKEN_SUBSTITUTIONS = {
    "left-turn": "left turn", "right-turn": "right turn",
    "rear-end": "rear end", "sideswipe-same": "sideswipe (nearest present; "
    "no same-direction token in vocabulary)",
    "single-vehicle": "single vehicle", "fixed-object": "fixed object",
    "pedestrian": "vehicle/pedestrian", "bicycle": "vehicle/bicycle"}
KABCO = ["k", "a", "b", "c", "o"]

def modal_categories(recs):
    road = Counter(t for r in recs if not r.road_broad for t in r.road).most_common(1)[0]
    area = Counter(t for r in recs if not r.area_broad for t in r.area).most_common(1)[0]
    traffic = Counter(r.traffic for r in recs if r.traffic is not None).most_common(1)[0]
    return {"road": road[0], "road_count": road[1],
            "area": area[0], "area_count": area[1],
            "traffic": traffic[0], "traffic_count": traffic[1]}

def structured_noise(q, p, rng, modal, log):
    s = copy.copy(q)
    # crash confusion
    if rng.random() < p:
        log["crash_triggered"] += 1
        if len(q.crash) == 1 and any(next(iter(q.crash)) in g for g in CONFUSION_GROUPS):
            tok = next(iter(q.crash))
            group = next(g for g in CONFUSION_GROUPS if tok in g)
            repl = rng.choice([t for t in group if t != tok])
            s.crash = frozenset({repl})
            log["crash_changed"] += 1
        elif len(q.crash) != 1:
            log["crash_multi_token_unchanged"] += 1
        else:
            log["crash_out_of_group_unchanged"] += 1
    # adjacent KABCO slip
    if rng.random() < p:
        log["sev_triggered"] += 1
        if q.sev_broad or not q.sev:
            log["sev_broad_unchanged"] += 1
        else:
            letter = rng.choice(sorted(q.sev))
            i = KABCO.index(letter)
            adj = [KABCO[j] for j in (i - 1, i + 1) if 0 <= j <= 4]
            repl = rng.choice(adj)
            s.sev = frozenset((set(q.sev) - {letter}) | {repl})
            s.sev_broad = False
            log["sev_changed" if s.sev != q.sev else "sev_replacement_no_net_change"] += 1
    # asymmetric intersection flip
    flip_prob = min(1.0, 4 * p / 3) if q.inter == "yes" else 2 * p / 3
    if rng.random() < flip_prob:
        s.inter = "no" if q.inter == "yes" else "yes"
        log[f"inter_flip_{q.inter}_to_{s.inter}"] += 1
    # modal replacement of one context field
    if rng.random() < p:
        log["context_triggered"] += 1
        field = rng.choice(["road", "area", "traffic"])
        log[f"context_field_{field}"] += 1
        if field == "road":
            if s.road != frozenset({modal["road"]}): log["context_changed"] += 1
            s.road = frozenset({modal["road"]})
        elif field == "area":
            if s.area != frozenset({modal["area"]}): log["context_changed"] += 1
            s.area = frozenset({modal["area"]})
        else:
            if s.traffic != modal["traffic"]: log["context_changed"] += 1
            s.traffic = modal["traffic"]
    specified = [bool(s.crash), not s.sev_broad, s.inter in ("yes", "no"),
                 bool(s.road), bool(s.area), s.traffic is not None]
    s.completeness = sum(specified) / 6.0
    s.stratum = "noisy_structured"
    return s

# numpy tier evaluation for marginalization samples
class Encoder:
    def __init__(self, recs):
        self.crash_vocab = sorted(set(t for r in recs if not r.crash_broad for t in r.crash))
        self.crash_bit = {t: 1 << i for i, t in enumerate(self.crash_vocab)}
        self.road_vocab = sorted(set(t for r in recs if not r.road_broad for t in r.road))
        self.road_bit = {t: 1 << i for i, t in enumerate(self.road_vocab)}
        self.area_bit = {"rural": 1, "urban": 2, "suburban": 4}
        self.traffic_code = {}
        for r in recs:
            if r.traffic is not None and r.traffic not in self.traffic_code:
                self.traffic_code[r.traffic] = len(self.traffic_code)
    def mask(self, tokens, bits):
        m = 0
        for t in tokens: m |= bits.get(t, 0)
        return m
    def sev_mask(self, sev):
        return sum(1 << KABCO.index(x) for x in sev)
    def query_arrays(self, samples):
        return {
            "crash": np.array([self.mask(s.crash, self.crash_bit) for s in samples], dtype=np.int64),
            "sev": np.array([self.sev_mask(s.sev) for s in samples], dtype=np.int64),
            "sev_broad": np.array([s.sev_broad for s in samples], dtype=bool),
            "inter": np.array([1 if s.inter == "yes" else 0 if s.inter == "no" else -1
                               for s in samples], dtype=np.int64),
            "road": np.array([self.mask(s.road, self.road_bit) for s in samples], dtype=np.int64),
            "area": np.array([self.mask(s.area, self.area_bit) for s in samples], dtype=np.int64),
            "traffic": np.array([self.traffic_code.get(s.traffic, -1) if s.traffic else -1
                                 for s in samples], dtype=np.int64)}
    def record_arrays(self, recs):
        return {
            "crash": np.array([self.mask(r.crash, self.crash_bit) for r in recs], dtype=np.int64),
            "crash_broad": np.array([r.crash_broad for r in recs], dtype=bool),
            "sev": np.array([self.sev_mask(r.sev) for r in recs], dtype=np.int64),
            "sev_broad": np.array([r.sev_broad for r in recs], dtype=bool),
            "inter": np.array([1 if r.inter == "yes" else 0 if r.inter == "no" else -1
                               for r in recs], dtype=np.int64),
            "road": np.array([self.mask(r.road, self.road_bit) for r in recs], dtype=np.int64),
            "road_broad": np.array([r.road_broad for r in recs], dtype=bool),
            "area": np.array([self.mask(r.area, self.area_bit) for r in recs], dtype=np.int64),
            "area_broad": np.array([r.area_broad for r in recs], dtype=bool),
            "traffic": np.array([self.traffic_code.get(r.traffic, -1) if r.traffic else -1
                                 for r in recs], dtype=np.int64)}
    def best_tier_probs(self, qa, ra):
        """qa: (M,) arrays, ra: (R,) arrays -> (P best tier==1, P best tier==2)"""
        qc, rc = qa["crash"][:, None], ra["crash"][None, :]
        qs, rs = qa["sev"][:, None], ra["sev"][None, :]
        qi, ri = qa["inter"][:, None], ra["inter"][None, :]
        qr, rr = qa["road"][:, None], ra["road"][None, :]
        qaa, raa = qa["area"][:, None], ra["area"][None, :]
        qt, rt = qa["traffic"][:, None], ra["traffic"][None, :]
        reject = (
            ((qc != 0) & ~ra["crash_broad"][None, :] & ((qc & rc) == 0)) |
            (~qa["sev_broad"][:, None] & ~ra["sev_broad"][None, :] & ((qs & rs) == 0)) |
            ((qi >= 0) & (ri >= 0) & (qi != ri)) |
            ((qr != 0) & ~ra["road_broad"][None, :] & ((qr & rr) == 0)) |
            ((qaa != 0) & ~ra["area_broad"][None, :] & ((qaa & raa) == 0)) |
            ((qt >= 0) & (rt >= 0) & (qt != rt)))
        crash_exact = (qc != 0) & ~ra["crash_broad"][None, :] & ((qc & rc) != 0)
        sev_exact = qa["sev_broad"][:, None] | (~ra["sev_broad"][None, :] & ((qs & rs) != 0))
        inter_match = (qi >= 0) & (qi == ri)
        tier = np.where(reject, 3, np.where(crash_exact & sev_exact & inter_match, 1, 2))
        best = tier.min(axis=1)
        return float(np.mean(best == 1)), float(np.mean(best == 2))

def run_v33(recs, by_cm, complete):
    modal = modal_categories(recs)
    enc = Encoder(recs)
    crash_vocab = enc.crash_vocab
    sev_vocab = [frozenset(s) for s in
                 [("k",), ("k", "a"), ("k", "a", "b", "c"), ("o",), ("a", "b", "c")]]
    # clean reference
    clean = []
    for q in complete:
        custom = custom_pass(q, recs, q.anchor_study)
        top20 = [custom["entries"][cm] for cm in custom["orders"]["v3"][:20]]
        clean.append({"top5": [e["cm"] for e in top20[:5]], "top20": top20,
                      "best_tier": custom["best_tier"],
                      "conf": conf_of(q, top20[0] if top20 else None)})
    print("v33 clean reference done", flush=True)
    # verify numpy tier probs against repair2 best_tier on first query samples
    rng_check = random.Random(SEED_V3 + 1999)
    samples = [perturb_stated(complete[0], rng_check, crash_vocab, sev_vocab, Q0)
               for _ in range(50)]
    qa = enc.query_arrays(samples)
    for e in clean[0]["top20"][:5]:
        cand = [r for r in by_cm[e["cm"]] if r.study != complete[0].anchor_study]
        p1, p2 = enc.best_tier_probs(qa, enc.record_arrays(cand))
        tiers = [best_tier(s, e["cm"], by_cm, complete[0].anchor_study) for s in samples]
        assert abs(p1 - statistics.mean(t == 1 for t in tiers)) < 1e-12
        assert abs(p2 - statistics.mean(t == 2 for t in tiers)) < 1e-12
    print("v33 numpy tier check vs repair2.best_tier: PASS", flush=True)

    rng_noise = random.Random(SEED_V3 + 1004)
    stated, noise_logs = {0.0: list(complete)}, {}
    for p in [0.10, 0.20, 0.30]:
        log = Counter()
        stated[p] = [structured_noise(q, p, rng_noise, modal, log) for q in complete]
        noise_logs[f"p{p:.2f}"] = dict(log)
        print("v33 stated", p, dict(log), flush=True)

    rng_m = random.Random(SEED_V3 + 1021)
    result = {"seed_v3": SEED_V3, "n": len(complete), "modal_categories": modal,
              "confusion_groups_data_tokens": CONFUSION_GROUPS,
              "token_substitutions_logged": TOKEN_SUBSTITUTIONS,
              "noise_realized_counts": noise_logs, "per_p": {}}
    for p in [0.0, 0.10, 0.20, 0.30]:
        rows = []
        for qi, qn in enumerate(stated[p]):
            if p == 0.0:
                top20, conf_point = clean[qi]["top20"], clean[qi]["conf"]
            else:
                custom = custom_pass(qn, recs, qn.anchor_study)
                top20 = [custom["entries"][cm] for cm in custom["orders"]["v3"][:20]]
                conf_point = conf_of(qn, top20[0] if top20 else None)
            point_top5 = [e["cm"] for e in top20[:5]]
            samples = [perturb_stated(qn, rng_m, crash_vocab, sev_vocab, Q0)
                       for _ in range(M)]
            qa = enc.query_arrays(samples)
            s_broad, s_exact = {}, {}
            for e in top20:
                cand = [r for r in by_cm[e["cm"]] if r.study != qn.anchor_study]
                p1, p2 = enc.best_tier_probs(qa, enc.record_arrays(cand))
                s_broad[e["cm"]] = p1 + 0.5 * p2
                s_exact[e["cm"]] = p1 + 0.25 * p2
            mean_s = statistics.mean(s_broad[cm] for cm in point_top5) if point_top5 else 0.0
            conf_confonly = conf_point * (0.5 + 0.5 * mean_s)
            order = {e["cm"]: i for i, e in enumerate(top20)}
            rerank_top5 = sorted(s_exact, key=lambda cm: (-s_exact[cm], order[cm]))[:5]
            mean_sx = statistics.mean(s_exact[cm] for cm in rerank_top5) if rerank_top5 else 0.0
            conf_rerank = conf_point * (0.5 + 0.5 * mean_sx)
            cb, clean_top5 = clean[qi]["best_tier"], clean[qi]["top5"]
            def svr(top):
                return statistics.mean(cb[cm] == 3 for cm in top) if top else 0.0
            def jac(top):
                a, b = set(top), set(clean_top5)
                return len(a & b) / len(a | b) if a | b else 1.0
            rows.append({
                "point": (conf_point < 0.50, svr(point_top5), jac(point_top5)),
                "conf_only": (conf_confonly < 0.50, svr(point_top5), jac(point_top5)),
                "rerank_exact": (conf_rerank < 0.50, svr(rerank_top5), jac(rerank_top5)),
                "conf_point": conf_point, "conf_confonly": conf_confonly,
                "conf_rerank": conf_rerank, "mean_s_broad_top5": mean_s,
                "mean_s_exact_rerank_top5": mean_sx})
        agg = {}
        for handler in ["point", "conf_only", "rerank_exact"]:
            abst = [r[handler][0] for r in rows]
            answered = [r for r in rows if not r[handler][0]]
            agg[handler] = {
                "abstention_rate": statistics.mean(abst),
                "coverage": 1 - statistics.mean(abst),
                "svr5_overall": statistics.mean(r[handler][1] for r in rows),
                "svr5_answered": (statistics.mean(r[handler][1] for r in answered)
                                  if answered else None),
                "n_answered": len(answered),
                "jaccard5_vs_clean": statistics.mean(r[handler][2] for r in rows)}
        agg["mean_conf_point"] = statistics.mean(r["conf_point"] for r in rows)
        agg["mean_conf_confonly"] = statistics.mean(r["conf_confonly"] for r in rows)
        agg["mean_s_broad_top5"] = statistics.mean(r["mean_s_broad_top5"] for r in rows)
        result["per_p"][f"p{p:.2f}"] = agg
        print(f"v33 p={p:.2f}", json.dumps(agg, indent=1), flush=True)

    pp = result["per_p"]
    abst = [pp[f"p{p:.2f}"]["conf_only"]["abstention_rate"] for p in [0, .1, .2, .3]]
    point30 = pp["p0.30"]["point"]["svr5_answered"]
    conf30 = pp["p0.30"]["conf_only"]["svr5_answered"]
    result["criteria_primary_conf_only"] = {
        "i_escalation": {"abstention_series": abst,
                         "non_decreasing": all(b >= a for a, b in zip(abst, abst[1:])),
                         "increase_p30_minus_p0": abst[-1] - abst[0],
                         "met": bool(all(b >= a for a, b in zip(abst, abst[1:]))
                                     and abst[-1] - abst[0] >= 0.10)},
        "ii_safety": {"conf_only_answered_svr_p30": conf30,
                      "point_answered_svr_p30": point30,
                      "relative_reduction": (1 - conf30 / point30 if point30 else None),
                      "met": bool(point30 and conf30 <= 0.70 * point30)},
        "iii_clean_cost": {"abstention_p0": pp["p0.00"]["conf_only"]["abstention_rate"],
                           "jaccard_p0": pp["p0.00"]["conf_only"]["jaccard5_vs_clean"],
                           "jaccard_by_construction": True,
                           "met": bool(pp["p0.00"]["conf_only"]["abstention_rate"] <= 0.15
                                       and pp["p0.00"]["conf_only"]["jaccard5_vs_clean"] >= 0.70)},
    }
    result["criteria_primary_conf_only"]["all_met"] = all(
        result["criteria_primary_conf_only"][k]["met"]
        for k in ["i_escalation", "ii_safety", "iii_clean_cost"])
    return result

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("which", choices=["exp2", "exp3", "all"], nargs="?", default="all")
    args = ap.parse_args()
    rows, recs, by_cm = load()
    queries = build_queries_v3(recs)
    if args.which in ("exp2", "all"):
        out2 = run_v32(recs, by_cm, queries)
        with open(os.path.join(HERE, "results", "v3_exp2.json"), "w") as f:
            json.dump(out2, f, indent=2)
        print("V32 criteria", json.dumps(out2["criteria"], indent=1), flush=True)
        for name in ["v3", "v2", "v2.1", "context_count", "pilot_v1"]:
            e, r = out2["exp2_hard_negative"]["all"]["systems"][name], \
                   out2["exp6_recovery"]["systems"][name]
            print(f"{name}: Hit@5={r['hit@5']:.4f} macro={r['macro_hit@5']:.4f} "
                  f"IPS={r['ips_hajek_hit@5']:.4f} anchorHit@5={e['anchor_hit@5']:.4f} "
                  f"SVR={e['svr@5']:.4f} FA={e['false_accept_rate']:.4f} "
                  f"({e['false_accept_count']}/{e['n_unanswerable']}) "
                  f"TDrec={e['tradeoff_recall@5']:.4f} "
                  f"k1share={r['top5_composition_all1000']['single_study_share_k_eq_1']:.4f} "
                  f"cmf>1={r['top5_composition_all1000']['pooled_cmf_gt_1_share_all_slots']:.4f}")
    if args.which in ("exp3", "all"):
        complete = [q for q in queries if q.stratum == "complete"]
        assert len(complete) == 400
        out3 = run_v33(recs, by_cm, complete)
        with open(os.path.join(HERE, "results", "v3_exp3.json"), "w") as f:
            json.dump(out3, f, indent=2)
        print("V33 criteria", json.dumps(out3["criteria_primary_conf_only"], indent=1))

if __name__ == "__main__":
    main()
