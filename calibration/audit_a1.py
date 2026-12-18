#!/usr/bin/env python3
"""A1 prediction-target audit: does PI variance include future sampling error?
Reconstructs temporal pairs exactly as repair1/v3 (bank<=2014 cal 2015-19;
bank<=2019 test >2019), adds s_new^2 variants, verifies against stored results.
Run from pivot/ so common/repair1/v3 imports resolve."""
import csv, json, math, os, statistics, sys
from collections import defaultdict, Counter
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "pivot"))
from common import load, pool, pool_records
from repair1_pi_calibration import scope_key, conformal_lambda, interval_score
from v3_exp1_pooling import hyperparameters, all_training_banks, percentile

OUT = os.path.dirname(os.path.abspath(__file__))

def detail_pairs(recs, bank_max, test_min, test_max, tier):
    bank_by, test_by = defaultdict(list), defaultdict(list)
    for r in recs:
        if r.year is None or r.cmf is None or not (0 < r.cmf <= 10):
            continue
        if r.year <= bank_max:
            bank_by[scope_key(r, tier)].append(r)
        elif test_min <= r.year <= test_max:
            test_by[scope_key(r, tier)].append(r)
    out = []
    for key, test_recs in test_by.items():
        bank = [r for r in bank_by.get(key, []) if r.y is not None]
        k = len(set(r.study for r in bank))
        if k < 2 or not bank:
            continue
        p, pr = pool(bank), pool_records(bank)
        by_study_bank = defaultdict(list)
        for r in bank:
            by_study_bank[r.study].append(r)
        study_vars = [1.0 / sum(1.0 / r.v for r in rs) for rs in by_study_bank.values()]
        by_study = defaultdict(list)
        for r in test_recs:
            by_study[r.study].append(r)
        for study, rs in by_study.items():
            ys = sorted(((math.log(r.cmf), i, r) for i, r in enumerate(rs)),
                        key=lambda t: (t[0], t[1]))
            y = statistics.median([a for a, _, _ in ys])
            n = len(ys)
            med = [ys[n // 2][2]] if n % 2 else [ys[n // 2 - 1][2], ys[n // 2][2]]
            # s2_med: variance of the median estimator as scored; even n: mean of
            # two middle log-CMFs, var=(va+vb)/4 under independence (same-study
            # records may correlate -> lower bound). Missing if median rec(s) lack SE.
            if all(r.v is not None for r in med):
                s2_med = med[0].v if n % 2 else (med[0].v + med[1].v) / 4.0
            else:
                s2_med = None
            poolable = [r for r in rs if r.v is not None]
            if poolable:  # FE study point (bank convention) + its variance
                w = [1.0 / r.v for r in poolable]
                y_fe = sum(wi * r.y for wi, r in zip(w, poolable)) / sum(w)
                s2_fe = 1.0 / sum(w)
            else:
                y_fe, s2_fe = None, None
            out.append({
                "tier": tier, "unit": "|".join(str(x) for x in key),
                "test_study": study, "y": y, "y_fe": y_fe,
                "mu": p["mu"], "tau2": p["tau2"], "se_mu": p["se_mu"], "k": k,
                "mu_rec": pr["mu"], "tau2_rec": pr["tau2"], "se_mu_rec": pr["se_mu"],
                "study_vars": study_vars, "n_test_recs": n,
                "n_test_se": len(poolable), "s2_med": s2_med, "s2_fe": s2_fe,
            })
    return out

def metrics(pairs, half_fn, y_key="y", mu_key="mu"):
    rows = []
    for p in pairs:
        half = half_fn(p)
        if half is None or p[y_key] is None:
            continue
        lo, hi = p[mu_key] - half, p[mu_key] + half
        rows.append((lo <= p[y_key] <= hi, hi - lo, interval_score(p[y_key], lo, hi)))
    if not rows:
        return None
    return {"n": len(rows), "hits": sum(r[0] for r in rows),
            "coverage": statistics.mean(r[0] for r in rows),
            "mean_log_width": statistics.mean(r[1] for r in rows),
            "median_log_width": statistics.median(r[1] for r in rows),
            "interval_score": statistics.mean(r[2] for r in rows)}

def main():
    rows, recs, by_cm = load()
    result = {"tiers": {}}
    pair_rows = []
    for tier in ["exact", "crash_inter", "treatment"]:
        hp = hyperparameters(all_training_banks(recs, tier))
        sig = hp["sigma2_typ_median_study_var"]
        train = detail_pairs(recs, 2014, 2015, 2019, tier)
        test = detail_pairs(recs, 2019, 2020, 9999, tier)
        for p in train + test:
            p["s2_med_fb"] = p["s2_med"] if p["s2_med"] is not None else sig
            p["s2_fe_fb"] = p["s2_fe"] if p["s2_fe"] is not None else sig
            w = p["k"] / (p["k"] + 2.0)
            p["tau_shrunk"] = w * p["tau2"] + (1 - w) * hp["tau2_prior_median"]
            p["tau_floor"] = max(p["tau2"], hp["tau2_floor_p25_positive"])
            for nm, tu in [("eb", p["tau_shrunk"]), ("floor", p["tau_floor"])]:
                p[f"se_used_{nm}"] = math.sqrt(
                    1.0 / sum(1.0 / (v + tu) for v in p["study_vars"]))
        lam, _ = conformal_lambda(
            [{"ratio": abs(p["y"] - p["mu"]) / (1.96 * math.sqrt(p["tau2"] + p["se_mu"]**2))}
             for p in train])
        lam_s, _ = conformal_lambda(
            [{"ratio": abs(p["y"] - p["mu"]) /
              (1.96 * math.sqrt(p["tau2"] + p["se_mu"]**2 + p["s2_med_fb"]))}
             for p in train])
        lam_typ, _ = conformal_lambda(
            [{"ratio": abs(p["y"] - p["mu"]) /
              (1.96 * math.sqrt(p["tau2"] + p["se_mu"]**2 + sig))}
             for p in train])
        from scipy import stats
        def half_dl(p, extra=0.0):
            return 1.96 * math.sqrt(p["tau2"] + p["se_mu"]**2 + extra)
        variants = {
            "dl_orig": lambda p: half_dl(p),
            "dl_plus_s2med_oracle_subset": lambda p: half_dl(p, p["s2_med"]) if p["s2_med"] is not None else None,
            "dl_plus_s2med_fallback_typ": lambda p: half_dl(p, p["s2_med_fb"]),
            "dl_plus_s2fe_oracle_subset": lambda p: half_dl(p, p["s2_fe"]) if p["s2_fe"] is not None else None,
            "dl_plus_s2fe_fallback_typ": lambda p: half_dl(p, p["s2_fe_fb"]),
            "dl_plus_sigma_typ": lambda p: half_dl(p, sig),
            "records_pi_orig": lambda p: 1.96 * math.sqrt(p["tau2_rec"] + p["se_mu_rec"]**2),
            "records_pi_plus_s2med_fb": lambda p: 1.96 * math.sqrt(p["tau2_rec"] + p["se_mu_rec"]**2 + p["s2_med_fb"]),
            "t_pi_orig_kge3": lambda p: (float(stats.t.ppf(0.975, p["k"] - 2)) *
                                         math.sqrt(p["tau2"] + p["se_mu"]**2)) if p["k"] >= 3 else None,
            "t_pi_plus_s2med_fb_kge3": lambda p: (float(stats.t.ppf(0.975, p["k"] - 2)) *
                                                  math.sqrt(p["tau2"] + p["se_mu"]**2 + p["s2_med_fb"])) if p["k"] >= 3 else None,
            "inflated_orig_lambda": lambda p: lam * half_dl(p),
            "inflated_naive_add_s2med_old_lambda": lambda p: lam * half_dl(p, p["s2_med_fb"]),
            "inflated_recal_lambda_s2med": lambda p: lam_s * half_dl(p, p["s2_med_fb"]),
            "inflated_recal_lambda_sigma_typ": lambda p: lam_typ * half_dl(p, sig),
            "eb_orig_sigma_typ": lambda p: 1.96 * math.sqrt(p["tau_shrunk"] + p["se_used_eb"]**2 + sig),
            "eb_replace_typ_with_s2med_fb": lambda p: 1.96 * math.sqrt(p["tau_shrunk"] + p["se_used_eb"]**2 + p["s2_med_fb"]),
            "eb_add_s2med_on_top_double": lambda p: 1.96 * math.sqrt(p["tau_shrunk"] + p["se_used_eb"]**2 + sig + p["s2_med_fb"]),
            "eb_no_future_var": lambda p: 1.96 * math.sqrt(p["tau_shrunk"] + p["se_used_eb"]**2),
            "floor_orig_sigma_typ": lambda p: 1.96 * math.sqrt(p["tau_floor"] + p["se_used_floor"]**2 + sig),
            "floor_replace_typ_with_s2med_fb": lambda p: 1.96 * math.sqrt(p["tau_floor"] + p["se_used_floor"]**2 + p["s2_med_fb"]),
            "floor_add_s2med_on_top_double": lambda p: 1.96 * math.sqrt(p["tau_floor"] + p["se_used_floor"]**2 + sig + p["s2_med_fb"]),
            "floor_no_future_var": lambda p: 1.96 * math.sqrt(p["tau_floor"] + p["se_used_floor"]**2),
        }
        entry = {
            "sigma2_typ": sig, "tau2_prior_median": hp["tau2_prior_median"],
            "tau2_floor_p25pos": hp["tau2_floor_p25_positive"],
            "lambda_orig": lam, "lambda_recal_s2med": lam_s,
            "lambda_recal_sigma_typ": lam_typ,
            "train": {"n": len(train), "n_units": len(set(p["unit"] for p in train)),
                      "dl_coverage": metrics(train, variants["dl_orig"])["coverage"],
                      "s2med_avail": sum(p["s2_med"] is not None for p in train)},
            "test": {"n": len(test), "n_units": len(set(p["unit"] for p in test)),
                     "k_dist": dict(sorted(Counter(p["k"] for p in test).items())),
                     "tau2_zero": sum(p["tau2"] == 0 for p in test),
                     "n_test_recs_dist": dict(sorted(Counter(p["n_test_recs"] for p in test).items())),
                     "s2med_avail": sum(p["s2_med"] is not None for p in test),
                     "s2fe_avail": sum(p["s2_fe"] is not None for p in test),
                     "all_test_recs_have_se": sum(p["n_test_se"] == p["n_test_recs"] for p in test)},
            "variance_components_test_mean": {
                "tau2": statistics.mean(p["tau2"] for p in test),
                "se_mu2": statistics.mean(p["se_mu"]**2 for p in test),
                "s2_med_avail_mean": statistics.mean(p["s2_med"] for p in test if p["s2_med"] is not None),
                "s2_med_avail_median": statistics.median(p["s2_med"] for p in test if p["s2_med"] is not None),
                "s2_fe_avail_mean": statistics.mean(p["s2_fe"] for p in test if p["s2_fe"] is not None),
                "s2_fe_avail_median": statistics.median(p["s2_fe"] for p in test if p["s2_fe"] is not None),
                "sigma2_typ": sig},
            "variants_test": {nm: metrics(test, fn, mu_key=("mu_rec" if nm.startswith("records_") else "mu")) for nm, fn in variants.items()},
            "dl_orig_on_s2med_subset": metrics(
                [p for p in test if p["s2_med"] is not None], variants["dl_orig"]),
            "dl_orig_on_s2fe_subset": metrics(
                [p for p in test if p["s2_fe"] is not None], variants["dl_orig"]),
            "single_record_test_subset": {
                "n": sum(p["n_test_recs"] == 1 for p in test),
                "s2_avail": sum(p["n_test_recs"] == 1 and p["s2_med"] is not None for p in test),
                "dl_orig": metrics([p for p in test if p["n_test_recs"] == 1 and p["s2_med"] is not None], variants["dl_orig"]),
                "dl_plus_s2_exact": metrics([p for p in test if p["n_test_recs"] == 1 and p["s2_med"] is not None], variants["dl_plus_s2med_oracle_subset"])},
            "fe_target_sensitivity": {
                "dl_orig_vs_yfe": metrics(test, variants["dl_orig"], "y_fe"),
                "dl_plus_s2fe_vs_yfe": metrics(test, variants["dl_plus_s2fe_oracle_subset"], "y_fe"),
                "median_abs_y_minus_yfe": statistics.median(
                    abs(p["y"] - p["y_fe"]) for p in test if p["y_fe"] is not None)},
        }
        result["tiers"][tier] = entry
        for era, pairs in [("train", train), ("test", test)]:
            for p in pairs:
                pair_rows.append({k: p[k] for k in
                                  ["tier", "unit", "test_study", "y", "y_fe", "mu",
                                   "tau2", "se_mu", "k", "n_test_recs", "n_test_se",
                                   "s2_med", "s2_fe"]} | {"era": era, "sigma2_typ": sig})
        print(tier, "lam", round(lam, 4), "lam_s", round(lam_s, 4), "lam_typ", round(lam_typ, 4))
        for nm, m in entry["variants_test"].items():
            print(f"  {nm}: n={m['n']} hits={m['hits']} cov={m['coverage']:.3f} "
                  f"width={m['mean_log_width']:.3f} IS={m['interval_score']:.3f}")

    # verify against stored exp1_pairs.csv (exact, bank<=2019)
    stored = list(csv.DictReader(open(os.path.join(
        OUT, "..", "pivot", "results", "exp1_pairs.csv"))))
    ex = result["tiers"]["exact"]["variants_test"]
    result["verification"] = {
        "stored_exp1_pairs_n": len(stored),
        "stored_dl_coverage": statistics.mean(r["v2_pi_cover"] == "True" for r in stored),
        "recomputed_dl_coverage": ex["dl_orig"]["coverage"],
        "stored_dl_mean_width": statistics.mean(float(r["v2_pi_width_log"]) for r in stored),
        "recomputed_dl_mean_width": ex["dl_orig"]["mean_log_width"],
        "stored_records_coverage": statistics.mean(r["v2_pi_records_cover"] == "True" for r in stored),
        "recomputed_records_coverage": ex["records_pi_orig"]["coverage"],
    }
    print("VERIFY", result["verification"])
    with open(os.path.join(OUT, "a1_pi_target_audit.json"), "w") as f:
        json.dump(result, f, indent=2)
    with open(os.path.join(OUT, "a1_pairs_with_snew.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(pair_rows[0].keys()))
        w.writeheader(); w.writerows(pair_rows)

if __name__ == "__main__":
    main()
