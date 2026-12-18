#!/usr/bin/env python3
"""A2 denominator/false-exclusion audit + A3 v3 risk-coverage curve.
Regenerates v3 per-query outputs deterministically (SEED_V3=20261218,
build_queries_v3 + system_tops) since they were not stored; verifies against
results/v3_exp2.json. v2 denominators from stored results/exp2_per_query.csv."""
import csv, json, math, os, random, statistics, sys
from collections import Counter, defaultdict
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "pivot"))
import numpy as np
from scipy import stats
from common import load, tier_of, passes_pilot_filter
from exp2346_benchmark import build_queries
from v3_exp23_ranking_noise import (build_queries_v3, system_tops, conf_of,
                                    structured_noise, modal_categories, SEED_V3)

OUT = os.path.dirname(os.path.abspath(__file__))
PIVOT = os.path.join(OUT, "..", "pivot")

def cp(x, n, alpha=0.05):
    """Clopper-Pearson: one-sided upper + two-sided interval."""
    upper1 = 1.0 if x == n else float(stats.beta.ppf(1 - alpha, x + 1, n - x))
    lo2 = 0.0 if x == 0 else float(stats.beta.ppf(alpha / 2, x, n - x + 1))
    hi2 = 1.0 if x == n else float(stats.beta.ppf(1 - alpha / 2, x + 1, n - x))
    return {"x": x, "n": n, "rate": x / n if n else None,
            "cp95_one_sided_upper": upper1, "cp95_two_sided": [lo2, hi2]}

def wilson(x, n, z=1.959964):
    if n == 0:
        return None
    p = x / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return [max(0.0, c - h), min(1.0, c + h)]

def denom_table(rows, conf_key="confidence", ans_key="answerable", t=0.50):
    n = len(rows)
    ans = [r for r in rows if r[ans_key]]
    un = [r for r in rows if not r[ans_key]]
    answered = [r for r in rows if r[conf_key] >= t]
    fa = [r for r in un if r[conf_key] >= t]
    ans_answered = [r for r in ans if r[conf_key] >= t]
    return {
        "n": n, "n_answerable": len(ans), "n_unanswerable": len(un),
        "threshold": t, "n_answered": len(answered),
        "overall_coverage": len(answered) / n,
        "answerable_coverage": len(ans_answered) / len(ans) if ans else None,
        "fa_count": len(fa),
        "fa_given_unanswerable": cp(len(fa), len(un)) if un else None,
        "joint_fa": cp(len(fa), n),
        "selective_risk_scope": cp(len(fa), len(answered)) if answered else None,
        "abstention_rate": 1 - len(answered) / n,
        "answerable_abstained": len(ans) - len(ans_answered),
        "max_overall_coverage_zero_fa": len(ans) / n,
        "max_overall_coverage_fa_bar_2per120": (len(ans) + (2 / 120) * len(un)) / n,
    }

def rc_curve(rows, conf_key="confidence", loss_key="loss"):
    """Grouped-tie trapezoidal AURC (exp3 convention) + AUGRC.
    Points (coverage, selective risk); generalized risk = cum_loss/n."""
    srt = sorted(rows, key=lambda r: -r[conf_key])
    n = len(srt)
    pts = [(0.0, None, 0.0)]  # coverage, selective risk, generalized risk
    cum = i = 0
    while i < n:
        j = i
        while j < n and srt[j][conf_key] == srt[i][conf_key]:
            cum += srt[j][loss_key]
            j += 1
        pts.append((j / n, cum / j, cum / n))
        i = j
    aurc = pts[1][0] * pts[1][1] + sum(
        (pts[k][0] - pts[k - 1][0]) * (pts[k][1] + pts[k - 1][1]) / 2
        for k in range(2, len(pts)))
    augrc = sum((pts[k][0] - pts[k - 1][0]) * (pts[k][2] + pts[k - 1][2]) / 2
                for k in range(1, len(pts)))
    base = cum / n
    def risk_at(c):
        cand = [p for p in pts[1:] if p[0] >= c]
        return cand[0][1] if cand else None
    def cov_at_risk(r, monotone_prefix=False):
        ok = [p[0] for p in pts[1:] if p[1] <= r]
        if not monotone_prefix:
            return max(ok) if ok else 0.0
        cov = 0.0
        for p in pts[1:]:
            if p[1] <= r:
                cov = p[0]
            else:
                break
        return cov
    # max coverage with zero admitted loss; conf threshold achieving it
    zero_cov, zero_thr = 0.0, None
    cum = i = 0
    while i < n:
        j = i
        while j < n and srt[j][conf_key] == srt[i][conf_key]:
            cum += srt[j][loss_key]
            j += 1
        if cum == 0:
            zero_cov, zero_thr = j / n, srt[i][conf_key]
        i = j
    return {"n": n, "base_rate_loss": base, "aurc": aurc, "augrc": augrc,
            "oracle_aurc_continuous": base + (1 - base) * math.log(1 - base) if base < 1 else 1.0, "random_aurc": base,
            "oracle_augrc": base * base / 2, "random_augrc": base / 2,
            "risk_at_coverage": {str(c): risk_at(c) for c in [0.5, 0.8, 0.85, 0.88, 0.9, 1.0]},
            "coverage_at_selective_risk_le": {
                str(r): {"any_point_max": cov_at_risk(r),
                         "monotone_prefix": cov_at_risk(r, True)}
                for r in [0.0167, 0.025, 0.05]},
            "max_coverage_zero_loss": zero_cov,
            "threshold_at_zero_loss": zero_thr,
            "points": pts}

# ---------- vectorized tier evaluation for false-exclusion ----------
class TierEngine:
    def __init__(self, recs):
        self.recs = recs
        self.cms = sorted(set(r.cm for r in recs))
        self.cm_idx = {c: i for i, c in enumerate(self.cms)}
        self.rec_cm = np.array([self.cm_idx[r.cm] for r in recs])
        crash_vocab = sorted(set(t for r in recs if not r.crash_broad for t in r.crash))
        self.crash_bit = {t: 1 << i for i, t in enumerate(crash_vocab)}
        road_vocab = sorted(set(t for r in recs if not r.road_broad for t in r.road))
        self.road_bit = {t: 1 << i for i, t in enumerate(road_vocab)}
        self.area_bit = {"rural": 1, "urban": 2, "suburban": 4}
        self.traffic_code = {}
        for r in recs:
            if r.traffic is not None and r.traffic not in self.traffic_code:
                self.traffic_code[r.traffic] = len(self.traffic_code)
        kabco = ["k", "a", "b", "c", "o"]
        self.kabco = kabco
        def mask(tokens, bits):
            m = 0
            for t in tokens:
                m |= bits.get(t, 0)
            return m
        self.mask = mask
        self.r_crash = np.array([mask(r.crash, self.crash_bit) for r in recs], dtype=np.int64)
        self.r_crash_broad = np.array([r.crash_broad for r in recs])
        self.r_sev = np.array([sum(1 << kabco.index(x) for x in r.sev) for r in recs], dtype=np.int64)
        self.r_sev_broad = np.array([r.sev_broad for r in recs])
        self.r_inter = np.array([1 if r.inter == "yes" else 0 if r.inter == "no" else -1 for r in recs])
        self.r_road = np.array([mask(r.road, self.road_bit) for r in recs], dtype=np.int64)
        self.r_road_broad = np.array([r.road_broad for r in recs])
        self.r_area = np.array([mask(r.area, self.area_bit) for r in recs], dtype=np.int64)
        self.r_area_broad = np.array([r.area_broad for r in recs])
        self.r_traffic = np.array([self.traffic_code.get(r.traffic, -1) if r.traffic else -1 for r in recs])
        self.study = [r.study for r in recs]

    def tiers(self, q, exclude_study):
        qc = self.mask(q.crash, self.crash_bit)
        qs = sum(1 << self.kabco.index(x) for x in q.sev)
        qi = 1 if q.inter == "yes" else 0 if q.inter == "no" else -1
        qr = self.mask(q.road, self.road_bit)
        qa = self.mask(q.area, self.area_bit)
        qt = self.traffic_code.get(q.traffic, -1) if q.traffic else -1
        reject = (
            ((qc != 0) & ~self.r_crash_broad & ((qc & self.r_crash) == 0)) |
            ((not q.sev_broad) & ~self.r_sev_broad & ((qs & self.r_sev) == 0)) |
            ((qi >= 0) & (self.r_inter >= 0) & (qi != self.r_inter)) |
            ((qr != 0) & ~self.r_road_broad & ((qr & self.r_road) == 0)) |
            ((qa != 0) & ~self.r_area_broad & ((qa & self.r_area) == 0)) |
            ((qt >= 0) & (self.r_traffic >= 0) & (qt != self.r_traffic)))
        crash_exact = (qc != 0) & ~self.r_crash_broad & ((qc & self.r_crash) != 0)
        sev_exact = q.sev_broad or (~self.r_sev_broad & ((qs & self.r_sev) != 0))
        inter_match = (qi >= 0) & (self.r_inter == qi)
        tier = np.where(reject, 3, np.where(crash_exact & sev_exact & inter_match, 1, 2))
        excl = np.array([s == exclude_study for s in self.study])
        return tier, excl

    def best_tier_by_cm(self, q, exclude_study):
        tier, excl = self.tiers(q, exclude_study)
        best = np.full(len(self.cms), 99, dtype=np.int64)
        keep = ~excl
        np.minimum.at(best, self.rec_cm[keep], tier[keep])
        return best, tier, excl

def false_exclusion(queries, recs, eng, label):
    """GT variants; tier filtering = candidate set best_tier<3."""
    agg = Counter()
    per_query_relaxed, per_query_crashinter = [], []
    anchor_by_stratum = defaultdict(Counter)
    for q in queries:
        best, tier, excl = eng.best_tier_by_cm(q, q.anchor_study)
        present = best < 99
        # circular GT: applicable := tier1
        agg["tier1_treatments"] += int(np.sum(best == 1))
        agg["tier1_excluded"] += int(np.sum((best == 1) & (best == 3)))
        # anchor truth GT
        ti = eng.cm_idx[q.truth]
        if not present[ti]:
            agg["anchor_no_remaining_record"] += 1
            anchor_by_stratum[q.stratum]["no_remaining"] += 1
        elif best[ti] == 3:
            agg["anchor_truth_excluded_tier3"] += 1
            anchor_by_stratum[q.stratum]["excluded"] += 1
        else:
            agg["anchor_truth_retained"] += 1
            anchor_by_stratum[q.stratum]["retained"] += 1
        anchor_by_stratum[q.stratum]["n"] += 1
        # relaxed GTs at treatment level (records excl. anchor study)
        rec_keep = ~excl
        # pilot-pass: (crash broad or overlap) and inter equal
        qc = eng.mask(q.crash, eng.crash_bit)
        pilot_rec = rec_keep & (eng.r_crash_broad | ((qc & eng.r_crash) != 0)) & \
            (eng.r_inter == (1 if q.inter == "yes" else 0))
        crashinter_rec = rec_keep & ~eng.r_crash_broad & ((qc & eng.r_crash) != 0) & \
            (eng.r_inter == (1 if q.inter == "yes" else 0))
        for name, recmask, perq in [("pilotpass", pilot_rec, per_query_relaxed),
                                    ("crashinter", crashinter_rec, per_query_crashinter)]:
            cms_with = np.zeros(len(eng.cms), dtype=bool)
            cms_with[eng.rec_cm[recmask]] = True
            denom = int(np.sum(cms_with))
            excl_n = int(np.sum(cms_with & (best == 3)))
            agg[f"{name}_treatments"] += denom
            agg[f"{name}_excluded"] += excl_n
            if denom:
                perq.append(excl_n / denom)
        agg[f"anchor_truth_best_tier_{best[ti] if present[ti] else 'absent'}"] += 1
        agg["n_queries"] += 1
    out = {"label": label, "counts": dict(agg), "anchor_by_stratum": {
        s: dict(c) for s, c in anchor_by_stratum.items()}}
    n = agg["n_queries"]
    out["anchor_truth_exclusion"] = {
        "tier3": cp(agg["anchor_truth_excluded_tier3"], n),
        "tier3_or_no_remaining_record": cp(
            agg["anchor_truth_excluded_tier3"] + agg["anchor_no_remaining_record"], n),
        "wilson_tier3": wilson(agg["anchor_truth_excluded_tier3"], n),
        "conditional_on_remaining_record": cp(
            agg["anchor_truth_excluded_tier3"],
            agg["anchor_truth_excluded_tier3"] + agg["anchor_truth_retained"])}
    for name, perq in [("pilotpass", per_query_relaxed),
                       ("crashinter", per_query_crashinter)]:
        x, d = agg[f"{name}_excluded"], agg[f"{name}_treatments"]
        out[f"{name}_treatment_exclusion"] = {
            "pooled": cp(x, d), "wilson_pooled": wilson(x, d),
            "per_query_mean_rate": statistics.mean(perq),
            "per_query_median_rate": statistics.median(perq),
            "note": "treatment-query slots repeat across queries; pooled CI is nominal, per-query mean is primary"}
    return out

def main():
    rows, recs, by_cm = load()
    result = {}

    # --- v2 original denominators from stored per-query ---
    stored = list(csv.DictReader(open(os.path.join(PIVOT, "results", "exp2_per_query.csv"))))
    v2_rows = [{"answerable": r["answerable"] == "True",
                "confidence": float(r["v2_confidence"]),
                "loss": int(r["v2_risk_scope"] == "True"),
                "stratum": r["stratum"]} for r in stored]
    result["v2_original"] = denom_table(v2_rows)
    result["v2_original_by_stratum"] = {
        s: denom_table([r for r in v2_rows if r["stratum"] == s])
        for s in ["complete", "incomplete", "sparse"]}
    rc_v2 = rc_curve(v2_rows)
    result["v2_original_rc"] = {k: v for k, v in rc_v2.items() if k != "points"}
    # what 0.88 means: admitted composition at coverage 0.88 (grouped points)
    pts = rc_v2["points"]
    at88 = min((p for p in pts[1:] if p[0] >= 0.88), key=lambda p: p[0])
    result["v2_at_coverage_0.88"] = {
        "coverage": at88[0], "selective_risk": at88[1],
        "admitted_n": round(at88[0] * 800),
        "admitted_unanswerable": round(at88[2] * 800),
        "admitted_answerable": round(at88[0] * 800) - round(at88[2] * 800)}

    # --- regenerate v3 per-query ---
    queries_v3 = build_queries_v3(recs)
    per = []
    for qi, q in enumerate(queries_v3):
        tops, full, info, custom = system_tops(q, recs, by_cm)
        row = {"qi": qi, "stratum": q.stratum, "truth": q.truth,
               "answerable": info["answerable"],
               "n_applicable": len(info["applicable"]),
               "completeness": q.completeness}
        for name in ["v3", "v2", "v21"]:
            top5 = tops[name][:5]
            top1 = top5[0] if top5 else None
            row[f"{name}_confidence"] = conf_of(q, top1)
            row[f"{name}_top1_tier"] = top1["tier_best"] if top1 else None
            row[f"{name}_top1_cm"] = top1["cm"] if top1 else None
            row[f"{name}_svr5"] = statistics.mean(e["tier_rep"] == 3 for e in top5) if top5 else None
            row[f"{name}_anchor_hit5"] = q.truth in [e["cm"] for e in top5]
            p = top1["pool"] if top1 else {}
            row[f"{name}_top1_k_exact"] = top1["k_exact_studies"] if top1 else None
            row[f"{name}_top1_pi_width"] = p.get("pi_log_width")
            row[f"{name}_top1_I2"] = p.get("I2")
            row[f"{name}_loss_scope"] = int(
                (top1 is None or top1["tier_best"] == 3) or not info["answerable"])
        per.append(row)
        if (qi + 1) % 200 == 0:
            print("v3 regen", qi + 1, flush=True)
    with open(os.path.join(OUT, "a3_v3_per_query.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(per[0].keys()))
        w.writeheader(); w.writerows(per)

    stored_v3 = json.load(open(os.path.join(PIVOT, "results", "v3_exp2.json")))
    result["v3_regen_verification"] = {}
    for name, label in [("v3", "v3"), ("v2", "v2"), ("v21", "v2.1")]:
        un = [r for r in per if not r["answerable"]]
        fa = sum(r[f"{name}_confidence"] >= 0.50 for r in un)
        abst = statistics.mean(r[f"{name}_confidence"] < 0.50 for r in per)
        svr = statistics.mean(r[f"{name}_svr5"] for r in per)
        hit = statistics.mean(r[f"{name}_anchor_hit5"] for r in per)
        s = stored_v3["exp2_hard_negative"]["all"]["systems"][label]
        result["v3_regen_verification"][label] = {
            "fa_count": fa, "stored_fa_count": s["false_accept_count"],
            "abstention": abst, "stored_abstention": s["abstention_rate_t0.50"],
            "svr5": svr, "stored_svr5": s["svr@5"],
            "anchor_hit5": hit, "stored_anchor_hit5": s["anchor_hit@5"],
            "match": bool(fa == s["false_accept_count"]
                          and abs(abst - s["abstention_rate_t0.50"]) < 1e-12
                          and abs(svr - s["svr@5"]) < 1e-12)}
    print("VERIFY v3", json.dumps(result["v3_regen_verification"], indent=1))

    result["denominators_on_v3_queries"] = {}
    curves = {}
    for name in ["v3", "v2", "v21"]:
        rows_n = [{"answerable": r["answerable"],
                   "confidence": r[f"{name}_confidence"],
                   "loss": r[f"{name}_loss_scope"]} for r in per]
        result["denominators_on_v3_queries"][name] = denom_table(rows_n)
        curves[name] = rc_curve(rows_n)
        result[f"rc_{name}_on_v3_queries"] = {
            k: v for k, v in curves[name].items() if k != "points"}
    result["denominators_v3_by_stratum"] = {
        s: denom_table([{"answerable": r["answerable"],
                         "confidence": r["v3_confidence"],
                         "loss": r["v3_loss_scope"]}
                        for r in per if r["stratum"] == s])
        for s in ["complete", "incomplete", "sparse"]}
    # confidence separation diagnosis: unanswerable top1 confidence dist
    result["confidence_diagnosis"] = {}
    for name in ["v3", "v2", "v21"]:
        for grp, sel in [("answerable", [r for r in per if r["answerable"]]),
                         ("unanswerable", [r for r in per if not r["answerable"]])]:
            cs = sorted(r[f"{name}_confidence"] for r in sel)
            result["confidence_diagnosis"][f"{name}_{grp}"] = {
                "n": len(cs), "min": cs[0], "p25": cs[len(cs) // 4],
                "median": statistics.median(cs), "p75": cs[3 * len(cs) // 4],
                "max": cs[-1], "frac_ge_0.50": statistics.mean(c >= 0.50 for c in cs),
                "top1_tier_counts": dict(Counter(r[f"{name}_top1_tier"] for r in sel))}
    result["fa_top1_diagnosis"] = {}
    for name in ["v3", "v2", "v21"]:
        un = [r for r in per if not r["answerable"]]
        fa = [r for r in un if r[f"{name}_confidence"] >= 0.50]
        result["fa_top1_diagnosis"][name] = {
            "n_unanswerable": len(un), "n_fa": len(fa),
            "unans_conf_values": dict(Counter(round(r[f"{name}_confidence"], 6) for r in un)),
            "fa_conf_range": [min((r[f"{name}_confidence"] for r in fa), default=None),
                              max((r[f"{name}_confidence"] for r in fa), default=None)],
            "fa_top1_pi_width_median": statistics.median(
                [r[f"{name}_top1_pi_width"] for r in fa if r[f"{name}_top1_pi_width"] is not None]) if fa else None,
            "fa_top1_I2_median": statistics.median(
                [r[f"{name}_top1_I2"] for r in fa if r[f"{name}_top1_I2"] is not None]) if fa else None}
    # tier-1-only gate baseline (answerable iff top1 tier1 by construction)
    result["tier1_gate_baseline"] = {
        "v2_original": {"overall_coverage": 680/800, "fa": "0/120", "answerable_coverage": 1.0},
        "v3_queries": {"overall_coverage": 686/800, "fa": "0/114", "answerable_coverage": 1.0}}
    # CP reference values
    result["cp_reference"] = {f"{x}/{n}": cp(x, n) for x, n in
                              [(0, 120), (0, 121), (0, 114), (0, 241), (18, 114),
                               (18, 800), (18, 695), (2, 120)]}
    # n needed for CP95 upper <= 0.0167 with x errors
    need = {}
    for x in range(5):
        n = x + 1
        while cp(x, n)["cp95_one_sided_upper"] > 0.0167:
            n += 1
        need[str(x)] = n
    result["cp_n_needed_upper_le_0.0167"] = need

    # --- false exclusion ---
    eng = TierEngine(recs)
    # verify vectorized tiers vs common.tier_of on first 5 v3 queries
    mism = 0
    for q in queries_v3[:5]:
        tier, excl = eng.tiers(q, q.anchor_study)
        for r in recs:
            if r.study != q.anchor_study and tier[r.idx] != tier_of(q, r):
                mism += 1
    result["tier_engine_mismatches_first5"] = mism
    print("tier engine mismatches", mism)
    queries_v2 = build_queries(recs)
    result["false_exclusion_v2_queries"] = false_exclusion(queries_v2, recs, eng, "v2 seed")
    result["false_exclusion_v3_queries"] = false_exclusion(queries_v3, recs, eng, "v3 seed")
    # noisy stated query: clean tier1 treatments excluded under structured noise
    complete = [q for q in queries_v3 if q.stratum == "complete"]
    modal = modal_categories(recs)
    rng_noise = random.Random(SEED_V3 + 1004)
    stated = {}
    for p in [0.10, 0.20, 0.30]:
        log = Counter()
        stated[p] = [structured_noise(q, p, rng_noise, modal, log) for q in complete]
    clean_best = [eng.best_tier_by_cm(q, q.anchor_study)[0] for q in complete]
    noisy_out = {}
    for p in [0.10, 0.20, 0.30]:
        tot = excl_n = 0
        perq = []
        anchor_excl = 0
        for q, qn, cb in zip(complete, stated[p], clean_best):
            nb = eng.best_tier_by_cm(qn, qn.anchor_study)[0]
            clean_t1 = cb == 1
            tot += int(np.sum(clean_t1))
            e = int(np.sum(clean_t1 & (nb == 3)))
            excl_n += e
            if np.sum(clean_t1):
                perq.append(e / np.sum(clean_t1))
            ti = eng.cm_idx[q.truth]
            if cb[ti] < 3 and nb[ti] == 3:
                anchor_excl += 1
        noisy_out[f"p{p:.2f}"] = {
            "clean_tier1_treatment_slots": tot, "excluded_under_noisy": excl_n,
            "pooled_rate": excl_n / tot, "per_query_mean_rate": statistics.mean(perq),
            "anchor_truth_newly_excluded": anchor_excl, "n_queries": len(complete)}
    result["false_exclusion_structured_noise"] = noisy_out

    # --- curve CSV + plot ---
    with open(os.path.join(OUT, "a3_risk_coverage_curves.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["system", "coverage", "selective_risk", "generalized_risk"])
        for name, pts in [("v3", curves["v3"]["points"]),
                          ("v2_on_v3_queries", curves["v2"]["points"]),
                          ("v21_on_v3_queries", curves["v21"]["points"]),
                          ("v2_original", rc_v2["points"])]:
            for cov, risk, grisk in pts:
                w.writerow([name, cov, "" if risk is None else risk, grisk])
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.2), sharex=True)
    for name, pts, style in [("v3", curves["v3"]["points"], "-"),
                             ("v2 (same queries)", curves["v2"]["points"], "-"),
                             ("v2.1 (same queries)", curves["v21"]["points"], "--"),
                             ("v2 (original seed)", rc_v2["points"], ":")]:
        xs = [p[0] for p in pts[1:]]
        axes[0].plot(xs, [p[1] for p in pts[1:]], style, label=name)
        axes[1].plot(xs, [p[2] for p in pts[1:]], style, label=name)
    for ax, title, ylab in [(axes[0], "Selective risk-coverage", "selective risk (scope loss)"),
                            (axes[1], "Generalized risk-coverage", "generalized risk")]:
        ax.set_xlabel("coverage (fraction answered)")
        ax.set_ylabel(ylab)
        ax.set_title(title)
        ax.grid(alpha=0.3)
        ax.legend(fontsize=8)
    axes[0].plot([0.86875], [18/695], "o", color="tab:blue", ms=7,
                 label="v3 @ t=0.50 (FA 18/114)")
    axes[0].plot([0.84625], [0.0], "s", color="tab:orange", ms=7,
                 label="v2 @ t=0.50 (FA 0/114)")
    axes[0].axhline(0.05, color="gray", lw=0.8, ls="--")
    axes[0].axvline(0.88, color="gray", lw=0.8, ls="--")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "a3_risk_coverage.png"), dpi=200)
    fig.savefig(os.path.join(OUT, "a3_risk_coverage.pdf"))

    with open(os.path.join(OUT, "a23_denominator_rc_audit.json"), "w") as f:
        json.dump(result, f, indent=2)
    print(json.dumps({k: result[k] for k in
                      ["v2_original", "v2_at_coverage_0.88",
                       "denominators_on_v3_queries", "rc_v3_on_v3_queries",
                       "rc_v2_on_v3_queries", "v2_original_rc"]}, indent=1)[:6000])

if __name__ == "__main__":
    main()
