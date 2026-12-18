#!/usr/bin/env python3
"""Repair 2: diagnosis-uncertainty marginalization.
See PREREGISTRATION-REPAIRS.md (written before this ran)."""
import copy, json, math, os, random, statistics
from collections import defaultdict
import common
from common import load, Query, tier_of, rank_treatments, confidence, SEED, HERE
from exp2346_benchmark import build_queries

Q0 = 0.15
M = 200

def perturb_stated(q, rng, crash_vocab, sev_vocab, rate):
    """One sampled diagnosis: perturb stated fields at `rate` (Exp.4 model)."""
    s = copy.copy(q)
    if rng.random() < rate:
        s.crash = frozenset({rng.choice([c for c in crash_vocab if c not in q.crash])})
    if rng.random() < rate:
        s.sev = rng.choice([x for x in sev_vocab if x != q.sev])
        s.sev_broad = False
    if rng.random() < rate:
        s.inter = "no" if q.inter == "yes" else "yes"
    if rng.random() < rate:
        field = rng.choice(["road", "area", "traffic"])
        if field == "road":
            s.road = frozenset()
        elif field == "area":
            s.area = frozenset()
        else:
            s.traffic = None
    return s

def best_tier(q, cm, by_cm, exclude_study):
    best = 3
    for c in by_cm[cm]:
        if c.study == exclude_study:
            continue
        t = tier_of(q, c)
        if t < best:
            best = t
            if best == 1:
                break
    return best

def main():
    rows, recs, by_cm = load()
    queries = build_queries(recs)
    complete = [q for q in queries if q.stratum == "complete"]
    crash_vocab = sorted(set(t for r in recs if not r.crash_broad for t in r.crash))
    sev_vocab = [frozenset(s) for s in
                 [("k",), ("k", "a"), ("k", "a", "b", "c"), ("o",), ("a", "b", "c")]]

    # Clean-diagnosis reference (point top5 + clean best tiers), once per query.
    clean_top5, clean_best = [], []
    for q in complete:
        systems, info = rank_treatments(q, recs, q.anchor_study)
        clean_top5.append([e["cm"] for e in systems["v2"][:5]])
        clean_best.append(info["best_tier"])
    print("clean reference done", flush=True)

    # Stated (noisy) queries: replicate Exp.4 draw order exactly.
    rng = random.Random(SEED + 4)
    stated = {0.0: list(complete)}
    for p in [0.10, 0.20, 0.30]:
        lst = []
        for q in complete:
            anchor = recs[q.anchor_idx]
            crash = q.crash; sev_ov = None; inter_ov = None; blank = []
            if rng.random() < p:
                crash = frozenset({rng.choice([c for c in crash_vocab if c not in q.crash])})
            if rng.random() < p:
                sev_ov = rng.choice([s for s in sev_vocab if s != q.sev])
            if rng.random() < p:
                inter_ov = "no" if q.inter == "yes" else "yes"
            if rng.random() < p:
                blank = [rng.choice(["road", "area", "traffic"])]
            qn = Query(anchor, "noisy", blank=tuple(blank),
                       sev_override=sev_ov, crash_override=crash,
                       inter_override=inter_ov)
            if sev_ov is None and not q.sev_broad:
                qn.sev, qn.sev_broad = q.sev, False
            lst.append(qn)
        stated[p] = lst

    rng_m = random.Random(SEED + 21)
    result = {}
    for p in [0.0, 0.10, 0.20, 0.30]:
        rows_p = []
        for qi, qn in enumerate(stated[p]):
            systems, info = rank_treatments(qn, recs, qn.anchor_study)
            top20 = systems["v2"][:20]
            point_top5 = [e["cm"] for e in top20[:5]]
            top1 = top20[0] if top20 else None
            conf_point = confidence(qn, {"tier": top1["tier_best"],
                                         "k_exact_studies": top1["k_exact_studies"],
                                         "pool": top1["pool"]} if top1 else None)
            # Marginalize candidate applicability over sampled diagnoses.
            scores = {e["cm"]: 0.0 for e in top20}
            for _ in range(M):
                s = perturb_stated(qn, rng_m, crash_vocab, sev_vocab, Q0)
                for cm in scores:
                    t = best_tier(s, cm, by_cm, qn.anchor_study)
                    scores[cm] += (1.0 if t == 1 else 0.5 if t == 2 else 0.0) / M
            order = {e["cm"]: i for i, e in enumerate(top20)}
            marg_top5 = sorted(scores, key=lambda cm: (-scores[cm], order[cm]))[:5]
            mean_s = statistics.mean(scores[cm] for cm in marg_top5) if marg_top5 else 0.0
            conf_m = conf_point * (0.5 + 0.5 * mean_s)
            cb = clean_best[qi]
            def svr(top):
                return statistics.mean(cb[cm] == 3 for cm in top) if top else 0.0
            def jac(top):
                a, b = set(top), set(clean_top5[qi])
                return len(a & b) / len(a | b) if a | b else 1.0
            rows_p.append({
                "point_abstain": conf_point < 0.50, "marg_abstain": conf_m < 0.50,
                "point_svr": svr(point_top5), "marg_svr": svr(marg_top5),
                "point_jac": jac(point_top5), "marg_jac": jac(marg_top5),
                "mean_s": mean_s, "conf_point": conf_point, "conf_m": conf_m,
            })
        def agg(sysname):
            abst = [r[sysname + "_abstain"] for r in rows_p]
            answered = [r for r in rows_p if not r[sysname + "_abstain"]]
            return {
                "abstention_rate": statistics.mean(abst),
                "coverage": 1 - statistics.mean(abst),
                "svr5_overall": statistics.mean(r[sysname + "_svr"] for r in rows_p),
                "svr5_answered": (statistics.mean(r[sysname + "_svr"] for r in answered)
                                  if answered else None),
                "n_answered": len(answered),
                "jaccard5_vs_clean": statistics.mean(r[sysname + "_jac"] for r in rows_p),
            }
        result[f"p{p:.2f}"] = {"n": len(rows_p), "point": agg("point"),
                               "marginalized": agg("marg"),
                               "mean_applicability_score_top5":
                                   statistics.mean(r["mean_s"] for r in rows_p)}
        print(f"p={p:.2f}", json.dumps(result[f"p{p:.2f}"], indent=1), flush=True)

    m0, m3 = result["p0.00"]["marginalized"], result["p0.30"]["marginalized"]
    pt3 = result["p0.30"]["point"]
    abst_series = [result[f"p{p:.2f}"]["marginalized"]["abstention_rate"]
                   for p in [0.0, 0.10, 0.20, 0.30]]
    result["preregistered_success"] = {
        "i_escalation": {
            "abstention_series": abst_series,
            "non_decreasing": all(b >= a for a, b in zip(abst_series, abst_series[1:])),
            "increase_p30_minus_p0": abst_series[-1] - abst_series[0],
            "met": bool(all(b >= a for a, b in zip(abst_series, abst_series[1:]))
                        and abst_series[-1] - abst_series[0] >= 0.10)},
        "ii_safety": {
            "marg_answered_svr_p30": m3["svr5_answered"],
            "point_answered_svr_p30": pt3["svr5_answered"],
            "relative_reduction": (1 - m3["svr5_answered"] / pt3["svr5_answered"]
                                   if pt3["svr5_answered"] else None),
            "met": bool(pt3["svr5_answered"] and
                        m3["svr5_answered"] <= 0.70 * pt3["svr5_answered"])},
        "iii_clean_cost": {
            "abstention_p0": m0["abstention_rate"],
            "jaccard_p0": m0["jaccard5_vs_clean"],
            "met": bool(m0["abstention_rate"] <= 0.15 and m0["jaccard5_vs_clean"] >= 0.70)},
    }
    result["preregistered_success"]["all_met"] = all(
        result["preregistered_success"][k]["met"]
        for k in ["i_escalation", "ii_safety", "iii_clean_cost"])
    with open(os.path.join(HERE, "results", "repair2_noise.json"), "w") as f:
        json.dump(result, f, indent=2)
    print("SUCCESS", json.dumps(result["preregistered_success"], indent=1))

if __name__ == "__main__":
    main()
