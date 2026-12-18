#!/usr/bin/env python3
"""Dai-style head-to-head. Protocol: PREREGISTRATION.md (written before run).
Reimplementation only -- not Dai et al.'s model (no public code/weights/queries).
"""
import json, math, os, random, statistics, sys, time
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
PIVOT = os.path.join(os.path.dirname(HERE), "pivot")
sys.path.insert(0, PIVOT)

import common
from common import load, Query, tier_of, rank_treatments, tradeoff_status, confidence, pool, context_score
from v3_exp23_ranking_noise import (build_queries_v3, custom_pass, evidence_state,
                                   study_points, SEED_V3, STATE_ORDER)
from exp2346_benchmark import Tfidf, entry_pool_factory

SYSTEMS = ["dai_style", "v3", "lowest_cmf", "highest_star", "tfidf"]
VARIANTS = ["dai_S1_identity_rerank", "dai_S2_benefit_rerank",
            "dai_S3_missingSE_1", "dai_S4_missingSE_excluded", "dai_S5_strict_filter",
            # Post-external-review supplementary variants (2026-12-17, labelled
            # supplementary, NOT pre-registered): S6 intermediate engineering
            # filter, S7 context-squared, S8 context-first rerank, S9 = S6+S7.
            "dai_S6_eng_filter", "dai_S7_context_sq", "dai_S8_context_first",
            "dai_S9_eng_ctxsq"]
ALL = SYSTEMS + VARIANTS

def dai_rank(q, recs, exclude_study, tiers, variant="primary"):
    """Returns (ranked [(cm, rep_rec)], pool_diagnostics).
    Approximations A1-A4 / S1-S5 per PREREGISTRATION.md."""
    scored = []  # (retrieval, rerank, rec)
    n_filter_pass = n_missing_cmf = 0
    for c in recs:
        if c.study == exclude_study:
            continue
        if variant == "S5":
            if tiers[c.idx] >= 3:
                continue
        else:  # A1 permissive applicability filter
            if not c.crash_broad and q.crash and not (q.crash & c.crash):
                continue
            if q.inter in ("yes", "no") and c.inter in ("yes", "no") and q.inter != c.inter:
                continue
            if variant in ("S6", "S9"):
                # intermediate engineering filter: reject explicit roadway /
                # area / traffic-control contradictions; severity NOT filtered
                if q.road and not c.road_broad and not (q.road & c.road):
                    continue
                if q.area and not c.area_broad and not (q.area & c.area):
                    continue
                if q.traffic is not None and c.traffic is not None and q.traffic != c.traffic:
                    continue
        n_filter_pass += 1
        if c.cmf is None:
            n_missing_cmf += 1
            continue
        if variant == "S4" and c.se is None:
            continue
        ctx = context_score(q, c) / 10.0
        if variant in ("S7", "S9"):
            ctx = ctx * ctx
        benefit = 1.0 - c.cmf
        star_frac = (c.stars / 5.0) if c.stars is not None else 0.0
        if c.se is not None:
            se_factor = 1.0 / (1.0 + 10.0 * c.se)
        elif variant == "S3":
            se_factor = 1.0
        else:
            se_factor = 0.5
        retrieval = ctx * benefit * star_frac * se_factor
        if variant == "S1":
            rerank = retrieval
        elif variant == "S2":
            rerank = benefit * star_frac
        elif variant == "S8":
            rerank = 2.0 * ctx + 0.5 * star_frac + 0.5 * max(0.0, min(1.0, benefit))
        else:  # A4 stripped-card fields only: no SE/CI/method/year
            rerank = ctx * benefit * star_frac
        scored.append((retrieval, rerank, c))
    scored.sort(key=lambda x: (-x[0], x[2].idx))
    pool30 = scored[:30]
    diag = {
        "n_filter_pass": n_filter_pass,
        "n_missing_cmf_excluded": n_missing_cmf,
        "pool_size": len(pool30),
        "pool_tier3_share": (statistics.mean(tiers[c.idx] == 3 for _, _, c in pool30)
                             if pool30 else None),
        "pool_cmf_gt1_share": (statistics.mean(c.cmf > 1 for _, _, c in pool30)
                               if pool30 else None),
        "pool_median_cmf": (statistics.median(c.cmf for _, _, c in pool30)
                            if pool30 else None),
        "anchor_treatment_in_pool": any(c.cm == q.truth for _, _, c in pool30),
    }
    _cms = {}
    for _, _, c in pool30:
        _cms.setdefault(c.cm, []).append(tiers[c.idx])
    _compat = sum(1 for ts in _cms.values() if min(ts) < 3)
    diag["pool_distinct_treatments"] = len(_cms)
    diag["pool_compatible_treatments"] = _compat
    for _k in (3, 5):
        _m = min(_k, len(_cms))
        diag[f"pool_min_violating_slots@{_k}"] = (max(0, _m - _compat) / _m) if _m else None
    ranked_pool = sorted(pool30, key=lambda x: (-x[1], x[2].idx))
    out, seen = [], set()
    for _, _, c in ranked_pool:
        if c.cm in seen:
            continue
        seen.add(c.cm)
        out.append((c.cm, c))
    diag["top1_rerank_score"] = ranked_pool[0][1] if ranked_pool else None
    return out, diag

def slot_diagnostics(cm, rep, q, info, custom, pool_cache, by_cm, exclude_study):
    """Uniform per-slot diagnostics. rep: representative record or None (v3)."""
    if cm not in pool_cache:
        t, rs = custom["best_recs"][cm]
        p = pool(rs)
        pool_cache[cm] = (t, p, evidence_state(p, study_points(rs)))
    best_tier, p, state = pool_cache[cm]
    has_gt, flagged = tradeoff_status(q, cm, by_cm, exclude_study)
    # strict-disjoint variant (post-review rescore): broad-crash records do
    # NOT count as non-target evidence
    td_gt_strict = td_flag_strict = False
    for c in by_cm[cm]:
        if c.study == exclude_study or c.cmf is None or c.crash_broad:
            continue
        if not (q.crash and not (q.crash & c.crash)):
            continue
        if c.cmf > 1.05 and c.stars is not None and c.stars >= 3 and c.inter == q.inter:
            td_gt_strict = True
        if (c.cmf > 1.0 and c.se is not None
                and math.log(c.cmf) - 1.96 * c.se / c.cmf > 0):
            td_flag_strict = True
    d = {
        "cm": cm, "best_tier": best_tier,
        "tier_rep": info["tiers"][rep.idx] if rep is not None else best_tier,
        "lure": cm in info["lures"],
        "td_gt": has_gt, "td_flagged_join": flagged,
        "td_gt_strict": td_gt_strict, "td_flagged_strict": td_flag_strict,
        "k_studies": p["k_studies"], "state": state,
        "pooled_cmf": p.get("cmf_pooled"),
        "pi_crosses1": (p["pi_lo"] <= 1 <= p["pi_hi"]) if p.get("mu") is not None else None,
        "pi_log_width": p.get("pi_log_width"),
        "rep_cmf": rep.cmf if rep is not None else None,
        "rep_se_missing": (rep.se is None) if rep is not None else None,
        "rep_ci_crosses1": None, "rep_ci_crosses1_additive": None,
    }
    if rep is not None and rep.cmf is not None and rep.cmf > 0 and rep.se is not None:
        half = 1.96 * rep.se / rep.cmf
        d["rep_ci_crosses1"] = math.log(rep.cmf) - half <= 0 <= math.log(rep.cmf) + half
        d["rep_ci_crosses1_additive"] = rep.cmf - 1.96 * rep.se <= 1 <= rep.cmf + 1.96 * rep.se
    return d

def evaluate_query(q, recs, by_cm, tfidf):
    systems, info = rank_treatments(q, recs, q.anchor_study)
    custom = custom_pass(q, recs, q.anchor_study)
    tiers = info["tiers"]
    rankings = {}  # name -> [(cm, rep_or_None, entry_or_None)]
    dai_out, dai_diag = dai_rank(q, recs, q.anchor_study, tiers)
    rankings["dai_style"] = [(cm, rep, None) for cm, rep in dai_out]
    for vname, vkey in [("dai_S1_identity_rerank", "S1"), ("dai_S2_benefit_rerank", "S2"),
                        ("dai_S3_missingSE_1", "S3"), ("dai_S4_missingSE_excluded", "S4"),
                        ("dai_S5_strict_filter", "S5"), ("dai_S6_eng_filter", "S6"),
                        ("dai_S7_context_sq", "S7"), ("dai_S8_context_first", "S8"),
                        ("dai_S9_eng_ctxsq", "S9")]:
        out, _ = dai_rank(q, recs, q.anchor_study, tiers, variant=vkey)
        rankings[vname] = [(cm, rep, None) for cm, rep in out]
    rankings["v3"] = [(cm, None, custom["entries"][cm])
                      for cm in custom["orders"]["v3"][:10]]
    # representative records for baselines: recover from rank_treatments entries is
    # not exposed; recompute best record per treatment under each baseline rule
    # is wasteful -- instead use entry tier_rep and find a matching record lazily
    # only for top-5 treatments.
    for name in ["lowest_cmf", "highest_star"]:
        lst = []
        for e in systems[name][:10]:
            rep = None
            for c in by_cm[e["cm"]]:
                if c.study == q.anchor_study:
                    continue
                if name == "lowest_cmf" and c.cmf is not None and c.cmf > 0:
                    if rep is None or c.cmf < rep.cmf:
                        rep = c
                if name == "highest_star" and c.stars is not None:
                    key = (c.stars, -(c.cmf if c.cmf is not None else 9e9))
                    if rep is None or key > (rep.stars, -(rep.cmf if rep.cmf is not None else 9e9)):
                        rep = c
            lst.append((e["cm"], rep, e))
        rankings[name] = lst
    tf_entries = tfidf.rank(q, recs, q.anchor_study, info,
                            entry_pool_factory(q, recs, q.anchor_study, info))
    rankings["tfidf"] = []
    for e in tf_entries[:10]:
        # representative = record whose tier matches entry tier_rep with best
        # context score (approximation for diagnostics only; ranking unchanged)
        cands = [c for c in by_cm[e["cm"]] if c.study != q.anchor_study
                 and tiers[c.idx] == e["tier_rep"]]
        rep = max(cands, key=lambda c: context_score(q, c)) if cands else None
        rankings["tfidf"].append((e["cm"], rep, e))

    pool_cache = {}
    row = {"stratum": q.stratum, "truth": q.truth, "anchor_study": q.anchor_study,
           "answerable": info["answerable"],
           "n_applicable": len(info["applicable"]),
           "dai_diag": dai_diag}
    for name in ALL:
        lst = rankings[name]
        top5 = lst[:5]
        slots = [slot_diagnostics(cm, rep, q, info, custom, pool_cache, by_cm,
                                  q.anchor_study) for cm, rep, _ in top5]
        # trade-off flags actually emitted: only v3 has the join
        for s in slots:
            s["td_flagged_emitted"] = bool(s["td_flagged_join"]) if name == "v3" else False
            s["td_flagged_emitted_strict"] = bool(s["td_flagged_strict"]) if name == "v3" else False
        cms = [cm for cm, _, _ in lst]
        r = {
            "top5": [cm for cm, _, _ in top5],
            "n_returned": len(top5),
            "svr5": statistics.mean(s["tier_rep"] == 3 for s in slots) if slots else None,
            "svr3": (statistics.mean(s["tier_rep"] == 3 for s in slots[:3])
                     if slots[:3] else None),
            "lure5": statistics.mean(s["lure"] for s in slots) if slots else None,
            "anchor_hit5": q.truth in [cm for cm, _, _ in top5],
            "anchor_hit3": q.truth in [cm for cm, _, _ in lst[:3]],
            "anchor_rank": (cms.index(q.truth) + 1) if q.truth in cms else None,
            "exact_recall5": (len(set(cm for cm, _, _ in top5) & info["applicable"])
                              / min(5, len(info["applicable"])))
                             if info["applicable"] else None,
            "answered": len(top5) > 0,
            "td_denom": sum(s["td_gt"] for s in slots),
            "td_denom_strict": sum(s["td_gt_strict"] for s in slots),
            "treatment_svr5": (statistics.mean(s["best_tier"] == 3 for s in slots)
                               if slots else None),
            "tier2_rep_share": (statistics.mean(s["tier_rep"] == 2 for s in slots)
                                if slots else None),
            "td_numer": sum(s["td_gt"] and s["td_flagged_emitted"] for s in slots),
            "td_numer_strict": sum(s["td_gt_strict"] and s["td_flagged_emitted_strict"]
                                   for s in slots),
            "slots": slots,
        }
        if name == "v3":
            e0 = top5[0][2] if top5 else None
            r["confidence"] = confidence(q, {"tier": e0["tier_best"],
                                             "k_exact_studies": e0["k_exact_studies"],
                                             "pool": e0["pool"]} if e0 else None)
            r["answered"] = r["confidence"] >= 0.50
        if name == "dai_style":
            r["confidence_exploratory"] = dai_diag["top1_rerank_score"]
        r["risk_scope"] = bool(not info["answerable"] or not slots
                               or slots[0]["tier_rep"] == 3)
        row[name] = r
    return row

def wilson(k, n, z=1.96):
    if n == 0:
        return [None, None]
    p = k / n
    den = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / den
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return [max(0.0, centre - half), min(1.0, centre + half)]

def coverage_risk(rows, conf_key):
    """Exp.3-style sweep: admit highest-confidence first, ties together."""
    usable = [r for r in rows if r.get(conf_key) is not None]
    usable.sort(key=lambda r: -r[conf_key])
    n = len(rows)
    pts, cum, i = [], 0, 0
    while i < len(usable):
        j = i
        while j < len(usable) and usable[j][conf_key] == usable[i][conf_key]:
            cum += usable[j]["risk_scope"]
            j += 1
        pts.append((j / n, cum / j))
        i = j
    def risk_at(cov):
        return min((y for x, y in pts if x >= cov), default=None)
    aurc = None
    if pts:
        aurc = pts[0][0] * pts[0][1] + sum(
            (pts[i][0] - pts[i - 1][0]) * (pts[i][1] + pts[i - 1][1]) / 2
            for i in range(1, len(pts)))
    return {"n": n, "risk_at_coverage_0.5": risk_at(0.5),
            "risk_at_coverage_0.8": risk_at(0.8),
            "risk_full_coverage": pts[-1][1] if pts else None,
            "max_coverage": pts[-1][0] if pts else 0.0, "aurc": aurc}

def agg_slots(slots, system):
    n = len(slots)
    if n == 0:
        return {"n_slots": 0}
    poolable = [s for s in slots if s["pooled_cmf"] is not None]
    rep = [s for s in slots if s["rep_cmf"] is not None]
    rep_ci = [s for s in slots if s["rep_ci_crosses1"] is not None]
    states = Counter(s["state"] for s in slots)
    return {
        "n_slots": n,
        "interval_emitted_share": (statistics.mean(s["pooled_cmf"] is not None
                                                   for s in slots)
                                   if system == "v3" else 0.0),
        "rep_ci_crosses1_share": (statistics.mean(s["rep_ci_crosses1"] for s in rep_ci)
                                  if rep_ci else None),
        "rep_ci_available_share": len(rep_ci) / n,
        "rep_ci_crosses1_additive_share": (
            statistics.mean(s["rep_ci_crosses1_additive"] for s in slots
                            if s["rep_ci_crosses1_additive"] is not None)
            if any(s["rep_ci_crosses1_additive"] is not None for s in slots) else None),
        "rep_se_missing_share": (statistics.mean(s["rep_se_missing"] for s in slots
                                                 if s["rep_se_missing"] is not None)
                                 if any(s["rep_se_missing"] is not None for s in slots)
                                 else None),
        "rep_cmf_gt1_share": (statistics.mean(s["rep_cmf"] > 1 for s in rep)
                              if rep else None),
        "rep_median_cmf": statistics.median(s["rep_cmf"] for s in rep) if rep else None,
        "pooled_pi_crosses1_share_poolable": (
            statistics.mean(s["pi_crosses1"] for s in poolable) if poolable else None),
        "pi_missing_share": 1 - len(poolable) / n,
        "median_pooled_cmf": (statistics.median(s["pooled_cmf"] for s in poolable)
                              if poolable else None),
        "median_pi_log_width_poolable": (
            statistics.median(s["pi_log_width"] for s in poolable) if poolable else None),
        "single_study_share_k_eq_1": statistics.mean(s["k_studies"] == 1 for s in slots),
        "k_ge_2_share": statistics.mean(s["k_studies"] >= 2 for s in slots),
        "tier1_best_share": statistics.mean(s["best_tier"] == 1 for s in slots),
        "state_mix": {st: states.get(st, 0) / n for st in STATE_ORDER},
    }

def agg(rows, names):
    out = {"n": len(rows),
           "answerable_frac": statistics.mean(r["answerable"] for r in rows),
           "n_unanswerable": sum(not r["answerable"] for r in rows),
           "systems": {}}
    unans = [r for r in rows if not r["answerable"]]
    for name in names:
        fa_k = sum(r[name]["answered"] for r in unans)
        denom = sum(r[name]["td_denom"] for r in rows)
        slots = [s for r in rows for s in r[name]["slots"]]
        out["systems"][name] = {
            "svr@5": statistics.mean(r[name]["svr5"] for r in rows
                                     if r[name]["svr5"] is not None),
            "svr@3": statistics.mean(r[name]["svr3"] for r in rows
                                     if r[name]["svr3"] is not None),
            "lure@5": statistics.mean(r[name]["lure5"] for r in rows
                                      if r[name]["lure5"] is not None),
            "anchor_hit@5": statistics.mean(r[name]["anchor_hit5"] for r in rows),
            "anchor_hit@3": statistics.mean(r[name]["anchor_hit3"] for r in rows),
            "exact_recall@5": statistics.mean(
                r[name]["exact_recall5"] for r in rows
                if r[name]["exact_recall5"] is not None),
            "false_accept_count": fa_k, "n_unanswerable": len(unans),
            "false_accept_rate": fa_k / len(unans) if unans else None,
            "false_accept_wilson95": wilson(fa_k, len(unans)),
            "abstention_rate": statistics.mean(not r[name]["answered"] for r in rows),
            "empty_return_rate": statistics.mean(r[name]["n_returned"] == 0 for r in rows),
            "tradeoff_recall@5": (sum(r[name]["td_numer"] for r in rows) / denom
                                  if denom else None),
            "tradeoff_denom_slots": denom,
            "tradeoff_exposure_per_slot": denom / len(slots) if slots else None,
            "treatment_svr@5": statistics.mean(r[name]["treatment_svr5"] for r in rows
                                               if r[name]["treatment_svr5"] is not None),
            "tier2_rep_share@5": statistics.mean(r[name]["tier2_rep_share"] for r in rows
                                                 if r[name]["tier2_rep_share"] is not None),
            "svr@5_answerable_only": (
                statistics.mean(r[name]["svr5"] for r in rows
                                if r["answerable"] and r[name]["svr5"] is not None)
                if any(r["answerable"] for r in rows) else None),
            "acceptance_rate_answerable": (
                statistics.mean(r[name]["answered"] for r in rows if r["answerable"])
                if any(r["answerable"] for r in rows) else None),
            "tradeoff_denom_strict_slots": sum(r[name]["td_denom_strict"] for r in rows),
            "tradeoff_recall_strict@5": (
                sum(r[name]["td_numer_strict"] for r in rows)
                / sum(r[name]["td_denom_strict"] for r in rows)
                if sum(r[name]["td_denom_strict"] for r in rows) else None),
            "tradeoff_exposure_strict_per_slot": (
                sum(r[name]["td_denom_strict"] for r in rows) / len(slots)
                if slots else None),
            "undisclosed_tradeoff_slots": denom - sum(r[name]["td_numer"] for r in rows),
            "undisclosed_tradeoff_per_slot": (
                (denom - sum(r[name]["td_numer"] for r in rows)) / len(slots)
                if slots else None),
            "slot_diagnostics": agg_slots(slots, name),
        }
    return out

def paired_bootstrap(rows, fn, reps=2000, seed=20261219):
    vals = [fn(r) for r in rows]
    vals = [v for v in vals if v is not None]
    rng = random.Random(seed)
    n = len(vals)
    means = sorted(statistics.mean(vals[rng.randrange(n)] for _ in range(n))
                   for _ in range(reps))
    return {"n": n, "mean_diff": statistics.mean(vals),
            "ci95": [means[int(0.025 * reps)], means[int(0.975 * reps) - 1]]}

def main():
    t0 = time.time()
    rows_csv, recs, by_cm = load()
    print(f"records={len(recs)} treatments={len(by_cm)}", flush=True)
    tfidf = Tfidf(recs)
    queries = build_queries_v3(recs)
    hard = []
    for i, q in enumerate(queries):
        hard.append(evaluate_query(q, recs, by_cm, tfidf))
        if (i + 1) % 100 == 0:
            print(f"hard {i+1}/{len(queries)} {time.time()-t0:.0f}s", flush=True)
    # recovery set (Exp.6 eligibility, seed SEED_V3)
    studies_of = defaultdict(set)
    for r in recs:
        studies_of[r.cm].add(r.study)
    eligible = [r for r in recs if not r.crash_broad and r.crash_raw != "other"
                and len(studies_of[r.cm]) >= 2]
    anchors = random.Random(SEED_V3).sample(eligible, 1000)
    elig_counts = Counter(r.cm for r in eligible)
    recovery = []
    for i, a in enumerate(anchors):
        q = Query(a, "recovery")
        row = evaluate_query(q, recs, by_cm, tfidf)
        row["propensity"] = elig_counts[a.cm] / len(eligible)
        recovery.append(row)
        if (i + 1) % 100 == 0:
            print(f"recovery {i+1}/1000 {time.time()-t0:.0f}s", flush=True)

    result = {
        "protocol": "PREREGISTRATION.md (2026-12-17, before any Dai-style run)",
        "repo": {"url": "https://github.com/Dai-BingU/SafeCMF-LLM",
                 "commit": "58f8601722c1e7cb17aca87161c530089f2ed453",
                 "license_file": None, "code": False, "weights": False,
                 "query_set": "1 of 2635 training records; test set not included"},
        "seeds": {"hard_negative": SEED_V3 + 2, "recovery": SEED_V3,
                  "bootstrap": 20261219},
        "hard_negative": {"all": agg(hard, ALL)},
        "recovery": {},
    }
    for stratum in ["complete", "incomplete", "sparse"]:
        result["hard_negative"][stratum] = agg(
            [r for r in hard if r["stratum"] == stratum], ALL)
    # dai pool diagnostics
    diags = [r["dai_diag"] for r in hard]
    result["dai_pool_diagnostics_hard"] = {
        "mean_filter_pass": statistics.mean(d["n_filter_pass"] for d in diags),
        "mean_missing_cmf_excluded": statistics.mean(d["n_missing_cmf_excluded"] for d in diags),
        "mean_pool_size": statistics.mean(d["pool_size"] for d in diags),
        "empty_pool_rate": statistics.mean(d["pool_size"] == 0 for d in diags),
        "mean_pool_tier3_share": statistics.mean(d["pool_tier3_share"] for d in diags
                                                 if d["pool_tier3_share"] is not None),
        "mean_pool_cmf_gt1_share": statistics.mean(d["pool_cmf_gt1_share"] for d in diags
                                                   if d["pool_cmf_gt1_share"] is not None),
        "median_pool_median_cmf": statistics.median(d["pool_median_cmf"] for d in diags
                                                    if d["pool_median_cmf"] is not None),
        "anchor_treatment_in_pool_rate": statistics.mean(
            d["anchor_treatment_in_pool"] for d in diags),
    }
    # coverage-risk
    result["coverage_risk_hard"] = {
        "v3_confidence": coverage_risk(
            [{"confidence": r["v3"]["confidence"], "risk_scope": r["v3"]["risk_scope"]}
             for r in hard], "confidence"),
        "dai_style_rerank_score_EXPLORATORY_nonDai": coverage_risk(
            [{"confidence": r["dai_style"]["confidence_exploratory"],
              "risk_scope": r["dai_style"]["risk_scope"]} for r in hard], "confidence"),
    }
    # recovery aggregates
    rec_agg = agg(recovery, ALL)
    for name in ALL:
        def hit(k, name=name):
            return statistics.mean(r[name]["anchor_rank"] is not None
                                   and r[name]["anchor_rank"] <= k for r in recovery)
        by_truth = defaultdict(list)
        for r in recovery:
            by_truth[r["truth"]].append(r)
        rec_agg["systems"][name].update({
            "hit@1": hit(1), "hit@5": hit(5), "hit@10": hit(10),
            "macro_hit@5": statistics.mean(
                statistics.mean(x[name]["anchor_hit5"] for x in v)
                for v in by_truth.values()),
            "ips_hajek_hit@5": (
                sum(1 / r["propensity"] for r in recovery if r[name]["anchor_hit5"])
                / sum(1 / r["propensity"] for r in recovery)),
        })
    result["recovery"] = rec_agg
    # paired bootstrap dai_style - v3
    result["paired_bootstrap_dai_minus_v3"] = {
        "svr5_hard": paired_bootstrap(
            hard, lambda r: (r["dai_style"]["svr5"] - r["v3"]["svr5"])
            if r["dai_style"]["svr5"] is not None else None),
        "anchor_hit5_hard": paired_bootstrap(
            hard, lambda r: r["dai_style"]["anchor_hit5"] - r["v3"]["anchor_hit5"]),
        "hit5_recovery": paired_bootstrap(
            recovery, lambda r: r["dai_style"]["anchor_hit5"] - r["v3"]["anchor_hit5"]),
        "tradeoff_exposure_hard": paired_bootstrap(
            hard, lambda r: (r["dai_style"]["td_denom"] / max(1, r["dai_style"]["n_returned"])
                             - r["v3"]["td_denom"] / max(1, r["v3"]["n_returned"]))),
    }
    # anchor-study cluster bootstrap (post-review supplementary)
    def cluster_boot(rows, fn, reps=2000, seed=20261219):
        by_study = defaultdict(list)
        for r in rows:
            v = fn(r)
            if v is not None:
                by_study[r["anchor_study"]].append(v)
        studies = list(by_study)
        rng = random.Random(seed)
        means = []
        for _ in range(reps):
            vals = [v for _ in range(len(studies))
                    for v in by_study[studies[rng.randrange(len(studies))]]]
            means.append(statistics.mean(vals))
        means.sort()
        allv = [v for vs in by_study.values() for v in vs]
        return {"n_queries": len(allv), "n_anchor_studies": len(studies),
                "mean_diff": statistics.mean(allv),
                "ci95": [means[int(0.025 * reps)], means[int(0.975 * reps) - 1]]}
    result["supplementary_post_review"] = {
        "note": "S6-S9 variants, treatment-level SVR, strict-disjoint trade-off, "
                "pool feasibility, cluster bootstrap added after agy/Codex "
                "protocol review 2026-12-17; NOT pre-registered.",
        "cluster_bootstrap_dai_minus_v3": {
            "svr5_hard": cluster_boot(hard, lambda r: r["dai_style"]["svr5"] - r["v3"]["svr5"]),
            "hit5_recovery": cluster_boot(recovery, lambda r: r["dai_style"]["anchor_hit5"] - r["v3"]["anchor_hit5"]),
        },
        "dai_pool_feasibility_hard": {
            "mean_distinct_treatments_in_pool": statistics.mean(
                d["pool_distinct_treatments"] for d in diags),
            "mean_compatible_treatments_in_pool": statistics.mean(
                d["pool_compatible_treatments"] for d in diags),
            "mean_min_violating_share@5": statistics.mean(
                d["pool_min_violating_slots@5"] for d in diags
                if d["pool_min_violating_slots@5"] is not None),
            "mean_min_violating_share@3": statistics.mean(
                d["pool_min_violating_slots@3"] for d in diags
                if d["pool_min_violating_slots@3"] is not None),
            "share_pools_with_5_compatible": statistics.mean(
                d["pool_compatible_treatments"] >= 5 for d in diags),
            "share_pools_with_3_compatible": statistics.mean(
                d["pool_compatible_treatments"] >= 3 for d in diags),
        },
        "unique_anchor_studies_hard": len(set(r["anchor_study"] for r in hard)),
        "unique_anchor_studies_recovery": len(set(r["anchor_study"] for r in recovery)),
    }
    result["runtime_sec"] = time.time() - t0
    with open(os.path.join(HERE, "results.json"), "w") as f:
        json.dump(result, f, indent=2)
    # per-query CSV (hard set, headline systems)
    import csv as csvmod
    with open(os.path.join(HERE, "per_query_hard.csv"), "w", newline="") as f:
        w = csvmod.writer(f)
        w.writerow(["qi", "stratum", "answerable", "truth"] +
                   [f"{n}_{m}" for n in SYSTEMS
                    for m in ["svr5", "anchor_hit5", "answered", "td_denom"]])
        for i, r in enumerate(hard):
            w.writerow([i, r["stratum"], r["answerable"], r["truth"]] +
                       [r[n][m] for n in SYSTEMS
                        for m in ["svr5", "anchor_hit5", "answered", "td_denom"]])
    print(json.dumps(result["hard_negative"]["all"], indent=2)[:4000])
    print("pool diag", json.dumps(result["dai_pool_diagnostics_hard"], indent=2))
    print("coverage-risk", json.dumps(result["coverage_risk_hard"], indent=2))
    print("bootstrap", json.dumps(result["paired_bootstrap_dai_minus_v3"], indent=2))
    print(f"done {result['runtime_sec']:.0f}s")

if __name__ == "__main__":
    main()
