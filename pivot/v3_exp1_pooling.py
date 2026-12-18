#!/usr/bin/env python3
"""V3-1 hierarchical partial pooling intervals. PREREGISTRATION-V3.md (binding).

Conventions frozen per parent/spec-child clarification 2026-12-17 (after an
initial V3-1 run under a different reading; that run is superseded, saved as
results/v3_exp1_initial_superseded.json, and logged in EXPERIMENTS-V3.md):
- Hyperparameter population: all units at the tier scope in the training era
  bank <=2014 with poolable k>=2 (not conditioned on a calibration-era test
  study), frozen. tau2 prior median (zeros included) / positive-tau2 25th
  percentile across those units' bank DL tau2; sigma2_typ = median
  study-aggregated within-study sampling variance over study points in
  those banks. Percentile = linear interpolation.
- Interval centre is the unchanged DL pooled mu; SE(mu) is RECOMPUTED under
  tau2_used: sqrt(1/sum_s 1/(v_s+tau2_used)) over study-aggregated points.
  Half-width 1.96*sqrt(tau2_used + SE_used^2 + sigma2_typ).
- Bias = mu - y_test (log scale). Bootstrap seed SEED_V3+1011 (auxiliary
  offset >=+1000; SEED_V3 itself reserved for query sampling).
"""
import json, math, os, random, statistics
from collections import defaultdict
from common import load, pool, HERE
from repair1_pi_calibration import scope_key, conformal_lambda, interval_score

SEED_V3 = 20261218
K0 = 2.0

def percentile(vals, q):
    s = sorted(vals); n = len(s)
    if n == 1: return s[0]
    pos = q * (n - 1); lo = int(math.floor(pos)); hi = min(lo + 1, n - 1)
    return s[lo] + (pos - lo) * (s[hi] - s[lo])

def banks_and_pairs(recs, bank_max, test_min, test_max, tier, min_k=2):
    bank_by, test_by = defaultdict(list), defaultdict(list)
    for r in recs:
        if r.year is None or r.cmf is None or not (0 < r.cmf <= 10):
            continue
        if r.year <= bank_max:
            bank_by[scope_key(r, tier)].append(r)
        elif test_min <= r.year <= test_max:
            test_by[scope_key(r, tier)].append(r)
    pairs, banks = [], {}
    for key, test_recs in test_by.items():
        bank = [r for r in bank_by.get(key, []) if r.y is not None]
        k = len(set(r.study for r in bank))
        if k < min_k or not bank:
            continue
        p = pool(bank)
        banks[key] = bank
        _bs = defaultdict(list)
        for r in bank: _bs[r.study].append(r)
        study_vars = [1.0 / sum(1.0 / r.v for r in rs) for rs in _bs.values()]
        hs = sorted(bank, key=lambda r: (-(r.stars or 0), r.cm, r.crfid))[0]
        by_study = defaultdict(list)
        for r in test_recs:
            by_study[r.study].append(math.log(r.cmf))
        for study, ys in by_study.items():
            pairs.append({
                "unit": "|".join(str(x) for x in key), "key": key,
                "test_study": study, "y": statistics.median(ys),
                "mu": p["mu"], "tau2": p["tau2"], "se_mu": p["se_mu"],
                "bank_k": k, "study_vars": study_vars,
                "half_uncal": 1.96 * math.sqrt(p["tau2"] + p["se_mu"] ** 2),
                "hs_lo": hs.cmf - 1.96 * hs.se, "hs_hi": hs.cmf + 1.96 * hs.se,
                "hs_mu_log": math.log(hs.cmf),
                "hs_width_log": (math.log((hs.cmf + 1.96 * hs.se) / (hs.cmf - 1.96 * hs.se))
                                 if hs.cmf - 1.96 * hs.se > 0 else None),
            })
    return pairs, banks

def all_training_banks(recs, tier, bank_max=2014, min_k=2):
    bank_by = defaultdict(list)
    for r in recs:
        if r.year is None or r.cmf is None or not (0 < r.cmf <= 10):
            continue
        if r.year <= bank_max:
            bank_by[scope_key(r, tier)].append(r)
    out = {}
    for key, rs in bank_by.items():
        bank = [r for r in rs if r.y is not None]
        if len(set(r.study for r in bank)) >= min_k:
            out[key] = bank
    return out

def hyperparameters(train_banks):
    tau2s, study_vars = [], []
    for key, bank in train_banks.items():
        tau2s.append(pool(bank)["tau2"])
        by_study = defaultdict(list)
        for r in bank:
            by_study[r.study].append(r)
        for rs in by_study.values():
            study_vars.append(1.0 / sum(1.0 / r.v for r in rs))
    pos = [t for t in tau2s if t > 0]
    return {
        "n_training_units": len(tau2s),
        "tau2_prior_median": statistics.median(tau2s),
        "tau2_floor_p25_positive": percentile(pos, 0.25) if pos else 0.0,
        "sigma2_typ_median_study_var": statistics.median(study_vars),
        "n_study_points": len(study_vars),
        "tau2_distribution": {
            "min": min(tau2s), "median": statistics.median(tau2s),
            "mean": statistics.mean(tau2s), "max": max(tau2s),
            "frac_zero": statistics.mean(t == 0 for t in tau2s),
            "n_positive": len(pos)},
        "study_var_distribution": {
            "median": statistics.median(study_vars),
            "mean": statistics.mean(study_vars),
            "p25": percentile(study_vars, 0.25),
            "p75": percentile(study_vars, 0.75)},
    }

def add_intervals(pairs, hp, lam):
    for p in pairs:
        w = p["bank_k"] / (p["bank_k"] + K0)
        tau_shrunk = w * p["tau2"] + (1 - w) * hp["tau2_prior_median"]
        tau_floor = max(p["tau2"], hp["tau2_floor_p25_positive"])
        sig = hp["sigma2_typ_median_study_var"]
        def se_used(tau_used):
            return math.sqrt(1.0 / sum(1.0 / (v + tau_used) for v in p["study_vars"]))
        p["se_mu_v31a"], p["se_mu_v31b"] = se_used(tau_shrunk), se_used(tau_floor)
        p["half_v31a"] = 1.96 * math.sqrt(tau_shrunk + p["se_mu_v31a"] ** 2 + sig)
        p["half_v31b"] = 1.96 * math.sqrt(tau_floor + p["se_mu_v31b"] ** 2 + sig)
        p["half_cal"] = lam * p["half_uncal"]
        p["tau2_shrunk"] = tau_shrunk
        p["tau2_floored"] = tau_floor
    return pairs

INTERVALS = ["v31a_eb_shrinkage", "v31b_variance_floor",
             "uncalibrated_pi", "calibrated_pi", "highest_star_wald"]
HALF = {"v31a_eb_shrinkage": "half_v31a", "v31b_variance_floor": "half_v31b",
        "uncalibrated_pi": "half_uncal", "calibrated_pi": "half_cal"}

def pair_metrics(p, name):
    """(cover, width_log or None, interval_score_log or None, bias_log)"""
    if name == "highest_star_wald":
        cover = p["hs_lo"] <= math.exp(p["y"]) <= p["hs_hi"]
        if p["hs_lo"] > 0:
            lo, hi = math.log(p["hs_lo"]), math.log(p["hs_hi"])
            return cover, hi - lo, interval_score(p["y"], lo, hi), p["hs_mu_log"] - p["y"]
        return cover, None, None, p["hs_mu_log"] - p["y"]
    half = p[HALF[name]]
    lo, hi = p["mu"] - half, p["mu"] + half
    return lo <= p["y"] <= hi, hi - lo, interval_score(p["y"], lo, hi), p["mu"] - p["y"]

def summarise(pairs):
    out = {}
    for name in INTERVALS:
        ms = [pair_metrics(p, name) for p in pairs]
        widths = [m[1] for m in ms if m[1] is not None]
        scores = [m[2] for m in ms if m[2] is not None]
        out[name] = {
            "n": len(pairs),
            "coverage": statistics.mean(m[0] for m in ms),
            "mean_log_width": statistics.mean(widths) if widths else None,
            "n_width_defined": len(widths),
            "interval_score_log": statistics.mean(scores) if scores else None,
            "n_is_defined": len(scores),
            "bias_log": statistics.mean(m[3] for m in ms),
            "mae_log": statistics.mean(abs(m[3]) for m in ms),
        }
    return out

def paired_diffs(pairs):
    out = {}
    for var in ["v31a_eb_shrinkage", "v31b_variance_floor"]:
        out[var] = {}
        for base in ["uncalibrated_pi", "calibrated_pi", "highest_star_wald"]:
            dc, dw, di = [], [], []
            for p in pairs:
                a, b = pair_metrics(p, var), pair_metrics(p, base)
                dc.append(a[0] - b[0])
                if a[1] is not None and b[1] is not None: dw.append(a[1] - b[1])
                if a[2] is not None and b[2] is not None: di.append(a[2] - b[2])
            out[var][f"vs_{base}"] = {
                "coverage_diff": statistics.mean(dc),
                "mean_log_width_diff": statistics.mean(dw) if dw else None,
                "n_width_pairs": len(dw),
                "interval_score_diff": statistics.mean(di) if di else None,
                "n_is_pairs": len(di)}
    return out

def cluster_bootstrap(pairs, reps=2000):
    units = defaultdict(list)
    for p in pairs:
        units[p["unit"]].append(p)
    keys = list(units)
    rng = random.Random(SEED_V3 + 1011)
    stats = {name: {"coverage": [], "width": [], "is": []} for name in INTERVALS}
    diffs = {(v, b, m): [] for v in INTERVALS[:2]
             for b in INTERVALS[2:] for m in ["coverage", "width", "is"]}
    for _ in range(reps):
        flat = [p for k in (rng.choice(keys) for _ in keys) for p in units[k]]
        per = {name: [pair_metrics(p, name) for p in flat] for name in INTERVALS}
        for name in INTERVALS:
            ms = per[name]
            stats[name]["coverage"].append(statistics.mean(m[0] for m in ms))
            w = [m[1] for m in ms if m[1] is not None]
            s = [m[2] for m in ms if m[2] is not None]
            stats[name]["width"].append(statistics.mean(w) if w else float("nan"))
            stats[name]["is"].append(statistics.mean(s) if s else float("nan"))
        for v in INTERVALS[:2]:
            for b in INTERVALS[2:]:
                dc = [a[0] - bb[0] for a, bb in zip(per[v], per[b])]
                dw = [a[1] - bb[1] for a, bb in zip(per[v], per[b])
                      if a[1] is not None and bb[1] is not None]
                di = [a[2] - bb[2] for a, bb in zip(per[v], per[b])
                      if a[2] is not None and bb[2] is not None]
                diffs[(v, b, "coverage")].append(statistics.mean(dc))
                diffs[(v, b, "width")].append(statistics.mean(dw) if dw else float("nan"))
                diffs[(v, b, "is")].append(statistics.mean(di) if di else float("nan"))
    def ci(vals):
        vals = sorted(v for v in vals if v == v)
        if not vals: return None
        return [vals[int(0.025 * len(vals))], vals[min(len(vals) - 1, int(0.975 * len(vals)))]]
    out = {"reps": reps, "intervals": {}, "paired_diff_ci95": {}}
    for name in INTERVALS:
        out["intervals"][name] = {
            "coverage_ci95": ci(stats[name]["coverage"]),
            "mean_log_width_ci95": ci(stats[name]["width"]),
            "interval_score_ci95": ci(stats[name]["is"])}
    for v in INTERVALS[:2]:
        out["paired_diff_ci95"][v] = {}
        for b in INTERVALS[2:]:
            out["paired_diff_ci95"][v][f"vs_{b}"] = {
                "coverage_diff_ci95": ci(diffs[(v, b, "coverage")]),
                "mean_log_width_diff_ci95": ci(diffs[(v, b, "width")]),
                "interval_score_diff_ci95": ci(diffs[(v, b, "is")])}
    return out

def main():
    rows, recs, by_cm = load()
    result = {"seed_v3": SEED_V3, "k0": K0, "tiers": {}}
    # replication check first (known Repair 1 numbers, exact tier)
    train_pairs, train_banks = banks_and_pairs(recs, 2014, 2015, 2019, "exact")
    lam, n_train = conformal_lambda(
        [{"ratio": abs(p["y"] - p["mu"]) / p["half_uncal"]} for p in train_pairs])
    test_pairs, _ = banks_and_pairs(recs, 2019, 2020, 9999, "exact")
    hp = hyperparameters(all_training_banks(recs, "exact"))
    add_intervals(test_pairs, hp, lam)
    s = summarise(test_pairs)
    result["replication_check_repair1_exact"] = {
        "n_pairs": len(test_pairs), "n_units": len(set(p["unit"] for p in test_pairs)),
        "lambda": lam,
        "calibrated_coverage": s["calibrated_pi"]["coverage"],
        "expected": 0.9411764705882353,
        "match": abs(s["calibrated_pi"]["coverage"] - 0.9411764705882353) < 1e-12
                 and len(test_pairs) == 51}
    print("REPLICATION", result["replication_check_repair1_exact"], flush=True)
    assert result["replication_check_repair1_exact"]["match"]

    for tier in ["exact", "crash_inter", "treatment"]:
        tr_pairs, tr_banks = banks_and_pairs(recs, 2014, 2015, 2019, tier)
        lam_t, _ = conformal_lambda(
            [{"ratio": abs(p["y"] - p["mu"]) / p["half_uncal"]} for p in tr_pairs])
        hp_t = hyperparameters(all_training_banks(recs, tier))
        te_pairs, _ = banks_and_pairs(recs, 2019, 2020, 9999, tier)
        add_intervals(te_pairs, hp_t, lam_t)
        summ = summarise(te_pairs)
        entry = {
            "training_era": {"bank": "<=2014", "calibration_test": "2015-2019",
                             "n_pairs": len(tr_pairs),
                             "n_units": len(set(p["unit"] for p in tr_pairs)),
                             "lambda_repair1": lam_t,
                             "hyperparameters_frozen": hp_t},
            "evaluation": {"bank": "<=2019", "test": ">2019",
                           "n_pairs": len(te_pairs),
                           "n_units": len(set(p["unit"] for p in te_pairs)),
                           "intervals": summ,
                           "paired_diffs": paired_diffs(te_pairs),
                           "cluster_bootstrap": cluster_bootstrap(te_pairs)},
        }
        # joint criterion (primary for exact; descriptive for secondary)
        crit = {}
        for var in INTERVALS[:2]:
            m = summ[var]
            joint = bool(m["coverage"] >= 0.85 and m["mean_log_width"] <= 4.0
                         and m["interval_score_log"] < 5.181)
            partial = bool(m["coverage"] >= 0.85 and m["mean_log_width"] <= 3.856
                           and m["interval_score_log"] >= 5.181)
            crit[var] = {"coverage_ge_0.85": m["coverage"] >= 0.85,
                         "width_le_4.0": m["mean_log_width"] <= 4.0,
                         "is_lt_5.181": m["interval_score_log"] < 5.181,
                         "joint_met": joint, "partial_as_defined": partial}
        entry["joint_criterion_cov0.85_width4.0_is5.181"] = crit
        result["tiers"][tier] = entry
        print(tier, "hp", {k: hp_t[k] for k in
              ["n_training_units", "tau2_prior_median", "tau2_floor_p25_positive",
               "sigma2_typ_median_study_var", "n_study_points"]})
        for name in INTERVALS:
            m = summ[name]
            print(f"  {name}: cov={m['coverage']:.4f} width={m['mean_log_width']:.4f} "
                  f"IS={m['interval_score_log']:.4f} bias={m['bias_log']:.4f}")
        print("  criterion", crit, flush=True)

    with open(os.path.join(HERE, "results", "v3_exp1.json"), "w") as f:
        json.dump(result, f, indent=2)
    print("wrote results/v3_exp1.json")

if __name__ == "__main__":
    main()
