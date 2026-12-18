#!/usr/bin/env python3
"""Experiment 1: temporal out-of-sample interval calibration. See PREREGISTRATION-A.md."""
import json, math, os, random, statistics
from collections import defaultdict
import common
from common import load, pool, pool_records, SEED, HERE

def scope_key(r):
    crash = ("ALL",) if r.crash_broad else tuple(sorted(r.crash))
    sev = ("ALL",) if r.sev_broad else tuple(sorted(r.sev))
    return (r.cm, crash, sev, r.inter)

def intervals(bank):
    """bank: list of Rec with y not None. Returns dict name -> (lo,hi,mu_log,width_log)."""
    out = {}
    p = pool(bank)
    out["v2_pi"] = (p["pi_lo"], p["pi_hi"], p["mu"], p["pi_log_width"])
    pr = pool_records(bank)
    out["v2_pi_records"] = (pr["pi_lo"], pr["pi_hi"], pr["mu"], pr["pi_log_width"])
    out["v2_ci"] = (p["ci_lo"], p["ci_hi"], p["mu"], p["ci_log_width"])
    out["fixed_ci"] = (math.exp(p["mu_fe"]-1.96*p["se_fe"]),
                       math.exp(p["mu_fe"]+1.96*p["se_fe"]), p["mu_fe"],
                       2*1.96*p["se_fe"])
    # t_{k-2} PI sensitivity, k>=3 (scipy if available)
    if p["k_studies"] >= 3:
        from scipy import stats
        if True:
            tcrit = float(stats.t.ppf(0.975, p["k_studies"]-2))
            half = tcrit*math.sqrt(p["tau2"]+p["se_mu"]**2)
            out["v2_pi_t"] = (math.exp(p["mu"]-half), math.exp(p["mu"]+half),
                              p["mu"], 2*half)
    def single(rec, prefix):
        lo_w, hi_w = rec.cmf-1.96*rec.se, rec.cmf+1.96*rec.se
        out[prefix+"_wald"] = (lo_w, hi_w, math.log(rec.cmf),
                               math.log(hi_w/lo_w) if lo_w > 0 else None)
        half = 1.96*rec.se/rec.cmf
        out[prefix+"_log"] = (math.exp(math.log(rec.cmf)-half),
                              math.exp(math.log(rec.cmf)+half),
                              math.log(rec.cmf), 2*half)
    # registered tie-break: cmName alphabetical (same unit), then crfid (string)
    hs = sorted(bank, key=lambda r: (-(r.stars or 0), r.cm, r.crfid))[0]
    hs_num = sorted(bank, key=lambda r: (-(r.stars or 0), int(r.crfid)))[0]
    hs_se = sorted(bank, key=lambda r: (-(r.stars or 0), r.se, r.crfid))[0]
    lc = sorted(bank, key=lambda r: (r.cmf, r.crfid))[0]
    pv = sorted(bank, key=lambda r: (-r.evidence, r.crfid))[0]
    single(hs, "highest_star"); single(lc, "lowest_cmf"); single(pv, "pilot_v1_rec")
    single(hs_num, "highest_star_numeric"); single(hs_se, "highest_star_se_tiebreak")
    return out, p

def run_cutoff(recs, cutoff, min_k):
    bank_by, test_by = defaultdict(list), defaultdict(list)
    n_no_year = 0
    for r in recs:
        if r.year is None: n_no_year += 1; continue
        if r.cmf is None or not (0 < r.cmf <= 10): continue
        (bank_by if r.year <= cutoff else test_by)[scope_key(r)].append(r)
    pairs = []   # one per (unit, test study)
    for key, test_recs in test_by.items():
        bank_all = bank_by.get(key, [])
        bank = [r for r in bank_all if r.y is not None]
        k_studies = len(set(r.study for r in bank))
        if k_studies < min_k or not bank: continue
        ivs, p = intervals(bank)
        by_study = defaultdict(list)
        for r in test_recs: by_study[r.study].append(math.log(r.cmf))
        for study, ys in by_study.items():
            y_test = statistics.median(ys); cmf_test = math.exp(y_test)
            row = {"unit": key[0]+"|"+",".join(key[1])+"|"+",".join(key[2])+"|"+key[3],
                   "cm": key[0], "test_study": study, "y_test": y_test,
                   "bank_k_studies": k_studies, "bank_n": len(bank),
                   "bank_max_stars": p["max_stars"], "I2": p["I2"], "tau2": p["tau2"],
                   "se_all_adjusted": all(r.se_source == "adjusted" for r in bank)}
            for name, (lo, hi, mu, width) in ivs.items():
                row[name+"_cover"] = bool(lo <= cmf_test <= hi)
                row[name+"_width_log"] = width
                row[name+"_abserr"] = abs(mu-y_test)
                row[name+"_bias"] = mu-y_test
            pairs.append(row)
    return pairs, n_no_year

def summarise(pairs):
    names = ["v2_pi","v2_pi_records","v2_ci","fixed_ci","highest_star_wald","highest_star_log",
             "highest_star_numeric_wald","highest_star_se_tiebreak_wald",
             "lowest_cmf_wald","lowest_cmf_log","pilot_v1_rec_wald","pilot_v1_rec_log",
             "v2_pi_t"]
    out = {"n_pairs": len(pairs), "n_units": len(set(p["unit"] for p in pairs))}
    for name in names:
        rows = [p for p in pairs if name+"_cover" in p]
        if not rows: continue
        widths = [p[name+"_width_log"] for p in rows if p[name+"_width_log"] is not None]
        out[name] = {
            "n": len(rows),
            "coverage": statistics.mean(p[name+"_cover"] for p in rows),
            "mean_log_width": statistics.mean(widths) if widths else None,
            "frac_width_undefined_neg_lo": 1-len(widths)/len(rows),
            "mae_log": statistics.mean(p[name+"_abserr"] for p in rows),
            "bias_log": statistics.mean(p[name+"_bias"] for p in rows)}
    return out

def stratify(pairs):
    def bucket(p, dim):
        if dim == "star":
            s = p["bank_max_stars"]
            return "none" if s is None else ("<=3" if s <= 3 else ("4" if s == 4 else "5"))
        if dim == "se": return "all_adjusted" if p["se_all_adjusted"] else "any_unadjusted"
        if dim == "k": return "2" if p["bank_k_studies"] == 2 else ("3-4" if p["bank_k_studies"] <= 4 else ">=5")
        if dim == "I2": return "0" if p["I2"] == 0 else ("0-50" if p["I2"] <= 50 else ">50")
    out = {}
    for dim in ["star","se","k","I2"]:
        groups = defaultdict(list)
        for p in pairs: groups[bucket(p, dim)].append(p)
        out[dim] = {g: {"n": len(v),
                        "v2_pi_coverage": statistics.mean(x["v2_pi_cover"] for x in v),
                        "highest_star_wald_coverage": statistics.mean(x["highest_star_wald_cover"] for x in v),
                        "highest_star_log_coverage": statistics.mean(x["highest_star_log_cover"] for x in v),
                        "v2_pi_mean_log_width": statistics.mean(x["v2_pi_width_log"] for x in v)}
                    for g, v in sorted(groups.items())}
    return out

def cluster_bootstrap(pairs, reps=2000):
    units = defaultdict(list)
    for p in pairs: units[p["unit"]].append(p)
    keys = list(units); rng = random.Random(SEED+1); diffs = []
    for _ in range(reps):
        sample = [units[rng.choice(keys)] for _ in keys]
        flat = [p for grp in sample for p in grp]
        diffs.append(statistics.mean(p["v2_pi_cover"] for p in flat)
                     - statistics.mean(p["highest_star_wald_cover"] for p in flat))
    diffs.sort()
    return {"contrast": "v2_pi_coverage - highest_star_wald_coverage",
            "ci95": [diffs[int(0.025*reps)], diffs[int(0.975*reps)]],
            "reps": reps, "resample_unit": "treatment-scope unit"}

def main():
    rows, recs, by_cm = load()
    result = {"data": {"n_records": len(recs),
                       "n_studies": len(set(r.study for r in recs)),
                       "n_cmName": len(by_cm),
                       "n_no_usable_cmf": sum(1 for r in recs if r.cmf is None or not (0 < r.cmf <= 10)),
                       "n_cmf_gt10": sum(1 for r in recs if r.cmf is not None and r.cmf > 10),
                       "n_no_se": sum(1 for r in recs if r.se is None),
                       "n_se_unadjusted_fallback": sum(1 for r in recs if r.se_source == "unadjusted")}}
    for cutoff in [2019, 2016, 2021]:
        for min_k in ([2, 1, 3] if cutoff == 2019 else [2]):
            pairs, n_no_year = run_cutoff(recs, cutoff, min_k)
            tag = f"cutoff{cutoff}_k{min_k}"
            result[tag] = summarise(pairs)
            if cutoff == 2019 and min_k == 2:
                result[tag]["stratified"] = stratify(pairs)
                result[tag]["bootstrap"] = cluster_bootstrap(pairs)
                result["n_no_year"] = n_no_year
                import csv as _csv
                with open(os.path.join(HERE,"results","exp1_pairs.csv"),"w",newline="") as f:
                    w = _csv.DictWriter(f, fieldnames=list(pairs[0].keys()))
                    w.writeheader(); w.writerows(pairs)
            print(tag, json.dumps(result[tag], default=str)[:400])
    with open(os.path.join(HERE,"results","exp1.json"),"w") as f:
        json.dump(result, f, indent=2)
    print(json.dumps(result["data"], indent=2))

if __name__ == "__main__":
    main()
