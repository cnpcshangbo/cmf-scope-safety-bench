#!/usr/bin/env python3
"""Repair 1: calibrated PI inflation, frozen out of sample.
See PREREGISTRATION-REPAIRS.md (written before this ran)."""
import json, math, os, random, statistics
from collections import defaultdict
import common
from common import load, pool, SEED, HERE

def scope_key(r, tier):
    crash = ("ALL",) if r.crash_broad else tuple(sorted(r.crash))
    sev = ("ALL",) if r.sev_broad else tuple(sorted(r.sev))
    if tier == "exact":
        return (r.cm, crash, sev, r.inter)
    if tier == "crash_inter":
        return (r.cm, crash, r.inter)
    return (r.cm,)

def pairs_for(recs, bank_max, test_min, test_max, tier, min_k=2):
    bank_by, test_by = defaultdict(list), defaultdict(list)
    for r in recs:
        if r.year is None or r.cmf is None or not (0 < r.cmf <= 10):
            continue
        if r.year <= bank_max:
            bank_by[scope_key(r, tier)].append(r)
        elif test_min <= r.year <= test_max:
            test_by[scope_key(r, tier)].append(r)
    pairs = []
    for key, test_recs in test_by.items():
        bank = [r for r in bank_by.get(key, []) if r.y is not None]
        k = len(set(r.study for r in bank))
        if k < min_k or not bank:
            continue
        p = pool(bank)
        half = 1.96 * math.sqrt(p["tau2"] + p["se_mu"] ** 2)
        hs = sorted(bank, key=lambda r: (-(r.stars or 0), r.cm, r.crfid))[0]
        by_study = defaultdict(list)
        for r in test_recs:
            by_study[r.study].append(math.log(r.cmf))
        for study, ys in by_study.items():
            y = statistics.median(ys)
            pairs.append({
                "unit": "|".join(str(x) for x in key), "test_study": study,
                "y": y, "mu": p["mu"], "half": half, "bank_k": k,
                "ratio": abs(y - p["mu"]) / half if half > 0 else float("inf"),
                "hs_lo": hs.cmf - 1.96 * hs.se, "hs_hi": hs.cmf + 1.96 * hs.se,
                "hs_width_log": (math.log((hs.cmf + 1.96 * hs.se) / (hs.cmf - 1.96 * hs.se))
                                 if hs.cmf - 1.96 * hs.se > 0 else None),
            })
    return pairs

def conformal_lambda(pairs, level=0.95):
    ratios = sorted(p["ratio"] for p in pairs)
    n = len(ratios)
    idx = min(n - 1, math.ceil((n + 1) * level) - 1)
    return ratios[idx], n

def interval_score(y, lo, hi, alpha=0.05):
    return (hi - lo) + (2 / alpha) * max(lo - y, 0) + (2 / alpha) * max(y - hi, 0)

def evaluate(pairs, lam):
    def cov_width_score(scale):
        cov, widths, scores = [], [], []
        for p in pairs:
            lo, hi = p["mu"] - scale * p["half"], p["mu"] + scale * p["half"]
            cov.append(lo <= p["y"] <= hi)
            widths.append(hi - lo)
            scores.append(interval_score(p["y"], lo, hi))
        return statistics.mean(cov), statistics.mean(widths), statistics.mean(scores)
    cal = cov_width_score(lam)
    unc = cov_width_score(1.0)
    hs_cov = statistics.mean(p["hs_lo"] <= math.exp(p["y"]) <= p["hs_hi"] for p in pairs)
    hs_w = [p["hs_width_log"] for p in pairs if p["hs_width_log"] is not None]
    return {
        "n_pairs": len(pairs), "n_units": len(set(p["unit"] for p in pairs)),
        "lambda_frozen": lam,
        "calibrated": {"coverage": cal[0], "mean_log_width": cal[1],
                       "interval_score_log": cal[2]},
        "uncalibrated_pi": {"coverage": unc[0], "mean_log_width": unc[1],
                            "interval_score_log": unc[2]},
        "highest_star_wald": {"coverage": hs_cov,
                              "mean_log_width_defined": statistics.mean(hs_w) if hs_w else None,
                              "frac_width_undefined": 1 - len(hs_w) / len(pairs)},
        "mae_log": statistics.mean(abs(p["mu"] - p["y"]) for p in pairs),
        "bias_log": statistics.mean(p["mu"] - p["y"] for p in pairs),
    }

def cluster_bootstrap(pairs, lam, reps=2000):
    units = defaultdict(list)
    for p in pairs:
        units[p["unit"]].append(p)
    keys = list(units)
    rng = random.Random(SEED + 11)
    covs, d_unc, d_hs = [], [], []
    for _ in range(reps):
        flat = [p for k in (rng.choice(keys) for _ in keys) for p in units[k]]
        c = statistics.mean(abs(p["y"] - p["mu"]) <= lam * p["half"] for p in flat)
        u = statistics.mean(abs(p["y"] - p["mu"]) <= p["half"] for p in flat)
        h = statistics.mean(p["hs_lo"] <= math.exp(p["y"]) <= p["hs_hi"] for p in flat)
        covs.append(c); d_unc.append(c - u); d_hs.append(c - h)
    def ci(v):
        v = sorted(v)
        return [v[int(0.025 * reps)], v[int(0.975 * reps)]]
    return {"coverage_ci95": ci(covs), "diff_vs_uncalibrated_ci95": ci(d_unc),
            "diff_vs_highest_star_wald_ci95": ci(d_hs), "reps": reps}

def main():
    rows, recs, by_cm = load()
    result = {}
    for tier in ["exact", "crash_inter", "treatment"]:
        train_pairs = pairs_for(recs, 2014, 2015, 2019, tier)
        lam, n_train = conformal_lambda(train_pairs)
        train_eval = evaluate(train_pairs, lam)
        test_pairs = pairs_for(recs, 2019, 2020, 9999, tier)
        test_eval = evaluate(test_pairs, lam)
        test_eval["bootstrap"] = cluster_bootstrap(test_pairs, lam)
        result[tier] = {
            "training_era": {"bank": "<=2014", "calibration_test": "2015-2019",
                             "n_pairs": n_train,
                             "n_units": len(set(p["unit"] for p in train_pairs)),
                             "lambda": lam,
                             "in_era_calibrated_coverage": train_eval["calibrated"]["coverage"],
                             "in_era_uncalibrated_coverage": train_eval["uncalibrated_pi"]["coverage"]},
            "evaluation": test_eval,
        }
        print(tier, json.dumps(result[tier], indent=1))
    prim = result["exact"]["evaluation"]
    result["preregistered_success_primary"] = {
        "criterion": "coverage >= 0.85 AND mean_log_width <= 4.0",
        "coverage": prim["calibrated"]["coverage"],
        "mean_log_width": prim["calibrated"]["mean_log_width"],
        "met": bool(prim["calibrated"]["coverage"] >= 0.85
                    and prim["calibrated"]["mean_log_width"] <= 4.0),
    }
    with open(os.path.join(HERE, "results", "repair1_pi.json"), "w") as f:
        json.dump(result, f, indent=2)
    print("SUCCESS", result["preregistered_success_primary"])

if __name__ == "__main__":
    main()
