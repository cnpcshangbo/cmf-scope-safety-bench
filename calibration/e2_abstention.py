#!/usr/bin/env python3
"""E2 learned abstention head. Protocol: PREREGISTRATION-E2.md v2 (frozen).
Stages: enumerate -> fitcal -> confirm. Confirmation composition/scores are
not printed before the confirm stage."""
import argparse, csv, hashlib, json, math, os, random, statistics, sys
from collections import Counter, defaultdict
from multiprocessing import Pool

import numpy as np
from scipy.optimize import minimize
from scipy.stats import beta as beta_dist

HERE = os.path.dirname(os.path.abspath(__file__))
PIVOT = os.path.join(HERE, "..", "pivot")
sys.path.insert(0, PIVOT)
from common import load, Query, tier_of, confidence  # noqa: E402
import v3_exp23_ranking_noise as v3  # noqa: E402
from v3_exp23_ranking_noise import custom_pass, conf_of, Encoder, structured_noise, modal_categories  # noqa: E402
from repair2_noise_marginalization import perturb_stated  # noqa: E402
from exp2346_benchmark import build_queries  # noqa: E402

BASE_SEED = 20261221
ALPHA = 1.0 / 60.0
CONSTRUCTIONS = ["complete", "sev_k", "sev_a", "sev_b", "sev_c", "sev_o", "incomplete"]
SEV_VOCAB = [frozenset(s) for s in [("k",), ("k", "a"), ("k", "a", "b", "c"), ("o",), ("a", "b", "c")]]
FEATURES = ["stars1", "stability", "logk", "piw1", "missing", "margin"]

def sha(s): return hashlib.sha256(s.encode()).hexdigest()
def sig_of(q):
    return (q.anchor_study, tuple(sorted(q.crash)), tuple(sorted(q.sev)), q.sev_broad,
            q.inter, tuple(sorted(q.road)), tuple(sorted(q.area)), q.traffic, q.itype)
def fields_of(q):
    return (tuple(sorted(q.crash)), tuple(sorted(q.sev)), q.sev_broad, q.inter,
            tuple(sorted(q.road)), tuple(sorted(q.area)), q.traffic, q.itype)
def missing_of(q):
    specified = [bool(q.crash), not q.sev_broad, q.inter in ("yes", "no"),
                 bool(q.road), bool(q.area), q.traffic is not None]
    return 6 - sum(specified)

def make_query(anchor, construction):
    if construction == "complete":
        return Query(anchor, construction)
    if construction == "incomplete":
        return Query(anchor, construction, blank=("sev", "traffic", "road"))
    letter = construction.split("_")[1]
    return Query(anchor, construction, sev_override=frozenset({letter}))

def query_from_fields(anchor, fields, stratum):
    q = Query(anchor, stratum)
    q.crash = frozenset(fields[0]); q.sev = frozenset(fields[1]); q.sev_broad = fields[2]
    q.inter = fields[3]; q.road = frozenset(fields[4]); q.area = frozenset(fields[5])
    q.traffic = fields[6]; q.itype = fields[7]
    q.completeness = 1.0 - missing_of(q) / 6.0
    return q

# ---------- numpy tier matrix (enumeration labels) ----------
def tier_matrix(enc, queries, ra):
    qa = enc.query_arrays(queries)
    qc, rc = qa["crash"][:, None], ra["crash"][None, :]
    qs, rs = qa["sev"][:, None], ra["sev"][None, :]
    qi, ri = qa["inter"][:, None], ra["inter"][None, :]
    qr, rr = qa["road"][:, None], ra["road"][None, :]
    qaa, raa = qa["area"][:, None], ra["area"][None, :]
    qt, rt = qa["traffic"][:, None], ra["traffic"][None, :]
    reject = (((qc != 0) & ~ra["crash_broad"][None, :] & ((qc & rc) == 0)) |
              (~qa["sev_broad"][:, None] & ~ra["sev_broad"][None, :] & ((qs & rs) == 0)) |
              ((qi >= 0) & (ri >= 0) & (qi != ri)) |
              ((qr != 0) & ~ra["road_broad"][None, :] & ((qr & rr) == 0)) |
              ((qaa != 0) & ~ra["area_broad"][None, :] & ((qaa & raa) == 0)) |
              ((qt >= 0) & (rt >= 0) & (qt != rt)))
    crash_exact = (qc != 0) & ~ra["crash_broad"][None, :] & ((qc & rc) != 0)
    sev_exact = qa["sev_broad"][:, None] | (~ra["sev_broad"][None, :] & ((qs & rs) != 0))
    inter_match = (qi >= 0) & (qi == ri)
    return np.where(reject, 3, np.where(crash_exact & sev_exact & inter_match, 1, 2))

def burned_queries(recs):
    out = []
    for src, qs in [("exp2", build_queries(recs)), ("v3", v3.build_queries_v3(recs))]:
        for i, q in enumerate(qs):
            out.append({"anchor_idx": q.anchor_idx, "construction": f"{src}:{q.stratum}:{i}",
                        "fields": fields_of(q), "sig": sig_of(q)})
    seen, dedup = set(), []
    for r in out:
        if r["sig"] in seen: continue
        seen.add(r["sig"]); dedup.append(r)
    return dedup, seen, len(out)

def stage_enumerate():
    rows, recs, by_cm = load()
    enc = Encoder(recs); ra = enc.record_arrays(recs)
    # verify numpy tier vs tier_of on a deterministic sample
    rng = random.Random(12345)
    elig = [r for r in recs if not r.crash_broad and "other" not in r.crash
            and r.crash and r.inter in ("yes", "no")]
    for a in rng.sample(elig, 30):
        q = make_query(a, rng.choice(CONSTRUCTIONS))
        tm = tier_matrix(enc, [q], ra)[0]
        for c in rng.sample(recs, 50):
            assert tm[c.idx] == tier_of(q, c), "numpy tier mismatch"
    print("numpy tier verification: PASS")
    burned, burned_sigs, n_burned_raw = burned_queries(recs)
    print(f"burned raw={n_burned_raw} dedup={len(burned)}")
    study_pool = {}
    for a in elig:
        if a.study not in study_pool:
            study_pool[a.study] = int(sha(f"E2-20261217:{a.study}")[:8], 16) % 2
    pools = {0: [], 1: []}
    specs = []
    for a in elig:
        for cons in CONSTRUCTIONS:
            q = make_query(a, cons)
            specs.append((a, cons, q))
    # labels in batches
    study_of_rec = np.array([r.study for r in recs])
    labels = []
    B = 400
    for i in range(0, len(specs), B):
        batch = specs[i:i + B]
        tm = tier_matrix(enc, [s[2] for s in batch], ra)
        for j, (a, cons, q) in enumerate(batch):
            mask = study_of_rec != a.study
            labels.append(bool(np.any(tm[j][mask] == 1)))
    stats = {}
    for pool_id, pool_name in [(0, "cal"), (1, "conf")]:
        cand = []
        for (a, cons, q), lab in zip(specs, labels):
            if study_pool[a.study] != pool_id: continue
            cand.append({"anchor_idx": a.idx, "construction": cons, "answerable": lab,
                         "study": a.study, "sig": sig_of(q), "fields": fields_of(q),
                         "hash": sha(f"E2sel-20261217:{pool_name}:{a.idx}:{cons}")})
        n_raw = len(cand)
        seen, dedup = set(), []
        for r in sorted(cand, key=lambda r: r["hash"]):
            if r["sig"] in seen or r["sig"] in burned_sigs: continue
            seen.add(r["sig"]); dedup.append(r)
        selected, per_study = [], Counter()
        n_unans = n_ans = 0
        for r in dedup:  # hash order
            if per_study[r["study"]] >= 20: continue
            if not r["answerable"] and n_unans >= 600: continue
            if r["answerable"] and n_ans >= 1000: continue
            selected.append(r); per_study[r["study"]] += 1
            if r["answerable"]: n_ans += 1
            else: n_unans += 1
        path = os.path.join(HERE, f"e2_{pool_name}_queries.csv")
        with open(path, "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["anchor_idx", "construction", "answerable", "study", "fields_json"])
            for r in selected:
                w.writerow([r["anchor_idx"], r["construction"], int(r["answerable"]),
                            r["study"], json.dumps(r["fields"])])
        stats[pool_name] = {"enumerated": n_raw, "after_dedup": len(dedup),
                            "selected": len(selected), "n_unans": n_unans, "n_ans": n_ans,
                            "studies": len(per_study),
                            "unans_studies": len(set(r["study"] for r in selected if not r["answerable"])),
                            "by_construction": {f"{c}|ans={int(a)}": n for (c, a), n in
                                                Counter((r["construction"], r["answerable"]) for r in selected).items()}}
        if pool_name == "cal":
            print("CAL", json.dumps(stats[pool_name], indent=1, default=str))
        else:
            print("CONF written (sealed until confirm stage)")
    with open(os.path.join(HERE, "e2_enumerate_stats.json"), "w") as f:
        json.dump({"burned_raw": n_burned_raw, "burned_dedup": len(burned),
                   "elig_records": len(elig), "elig_studies": len(study_pool),
                   "pools": stats}, f, indent=1, default=str)
    # burned query list for fit stage
    with open(os.path.join(HERE, "e2_burned_queries.csv"), "w", newline="") as f:
        w = csv.writer(f); w.writerow(["anchor_idx", "construction", "fields_json"])
        for r in burned:
            w.writerow([r["anchor_idx"], r["construction"], json.dumps(r["fields"])])

# ---------- feature computation (parallel workers) ----------
_G = {}
def _init():
    rows, recs, by_cm = load()
    _G["recs"] = recs; _G["by_cm"] = by_cm; _G["enc"] = Encoder(recs)
    _G["crash_vocab"] = _G["enc"].crash_vocab

def piw_of(entry):
    if entry is None: return 3.0
    p = entry["pool"]
    if p.get("mu") is None: return 3.0
    return min(3.0, max(0.0, p["pi_log_width"]))

def compute_features(spec):
    """spec: (anchor_idx, construction_key, fields) -> dict row"""
    anchor_idx, cons_key, fields = spec
    recs, by_cm, enc = _G["recs"], _G["by_cm"], _G["enc"]
    anchor = recs[anchor_idx]
    q = query_from_fields(anchor, fields, cons_key)
    custom = custom_pass(q, recs, q.anchor_study)
    order = custom["orders"]["v3"]
    top5 = [custom["entries"][cm] for cm in order[:5]]
    top1 = top5[0] if top5 else None
    answerable = any(v[0] == 1 for v in custom["best_recs"].values())
    conf = conf_of(q, top1)
    miss = missing_of(q)
    decoder = (conf + miss / 60.0 > 0.55)
    assert decoder == answerable, f"decoder assertion failed {cons_key} conf={conf} miss={miss} ans={answerable}"
    # identity-excluded stability
    seed = int(sha(f"E2pert-20261217:{anchor_idx}:{cons_key}")[:8], 16)
    rng = random.Random(seed)
    samples, draws = [], 0
    base = fields_of(q)
    while len(samples) < 100 and draws < 1000:
        draws += 1
        s = perturb_stated(q, rng, _G["crash_vocab"], SEV_VOCAB, 0.15)
        if fields_of(s)[:7] != base[:7]:
            samples.append(s)
    if top5 and samples:
        qa = enc.query_arrays(samples)
        svals = []
        for e in top5:
            cand = [r for r in by_cm[e["cm"]] if r.study != q.anchor_study]
            p1, p2 = enc.best_tier_probs(qa, enc.record_arrays(cand))
            svals.append(p1 + 0.25 * p2)
        stability = statistics.mean(svals)
    else:
        stability = 0.0
    p1pool = top1["pool"] if top1 else {}
    stars = p1pool.get("mean_stars")
    row = {
        "anchor_idx": anchor_idx, "construction": cons_key, "study": q.anchor_study,
        "truth": q.truth, "answerable": int(answerable),
        "conf": conf, "top1_tier": top1["tier_best"] if top1 else None,
        "top5": [e["cm"] for e in top5],
        "anchor_hit5": int(q.truth in [e["cm"] for e in top5]),
        "stars1": (min(5.0, max(0.0, stars)) / 5.0 if stars is not None else 0.0),
        "stability": stability,
        "logk": math.log1p(p1pool.get("k_studies", 0)) if top1 else 0.0,
        "piw1": piw_of(top1), "missing": float(miss),
        "margin": piw_of(top5[1] if len(top5) > 1 else None) - piw_of(top1),
        "best_tier": custom["best_tier"],
    }
    return row

def compute_all(specs):
    with Pool(4, initializer=_init) as pool:
        return pool.map(compute_features, specs, chunksize=8)

def read_specs(path, with_label=False):
    specs, meta = [], []
    for r in csv.DictReader(open(path)):
        fields = json.loads(r["fields_json"])
        fields = (tuple(fields[0]), tuple(fields[1]), fields[2], fields[3],
                  tuple(fields[4]), tuple(fields[5]), fields[6], fields[7])
        specs.append((int(r["anchor_idx"]), r["construction"], fields))
        meta.append(r)
    return specs, meta

# ---------- models ----------
def fit_logistic(X, y, sample_w, l2=0.5):
    """min sum w*logloss + l2*||beta||^2, intercept unpenalised."""
    n, d = X.shape
    def fg(theta):
        z = theta[0] + X @ theta[1:]
        ll = np.logaddexp(0, z) - y * z
        f = np.sum(sample_w * ll) + l2 * np.sum(theta[1:] ** 2)
        p = 1 / (1 + np.exp(-z))
        g = np.empty(d + 1)
        g[0] = np.sum(sample_w * (p - y))
        g[1:] = X.T @ (sample_w * (p - y)) + 2 * l2 * theta[1:]
        return f, g
    res = minimize(fg, np.zeros(d + 1), jac=True, method="L-BFGS-B",
                   options={"maxiter": 1000})
    assert res.success, res.message
    return res.x

def fit_beta(conf, y):
    s = np.clip(conf, 1e-6, 1 - 1e-6)
    X = np.column_stack([np.log(s), -np.log(1 - s)])
    def fg(theta):
        z = theta[0] + X @ theta[1:]
        ll = np.logaddexp(0, z) - y * z
        p = 1 / (1 + np.exp(-z))
        g = np.empty(3); g[0] = np.sum(p - y); g[1:] = X.T @ (p - y)
        return np.sum(ll), g
    res = minimize(fg, np.zeros(3), jac=True, method="L-BFGS-B",
                   bounds=[(None, None), (0, None), (0, None)],
                   options={"maxiter": 1000})
    assert res.success, res.message
    return res.x

def head_scores(rows, model, feats):
    X = np.array([[r[f] for f in feats] for r in rows], dtype=float)
    Xs = (X - model["mean"]) / model["sd"]
    z = model["theta"][0] + Xs @ model["theta"][1:]
    return 1 / (1 + np.exp(-z)), z

def beta_scores(rows, theta):
    conf = np.array([r["conf"] for r in rows])
    s = np.clip(conf, 1e-6, 1 - 1e-6)
    z = theta[0] + theta[1] * np.log(s) + theta[2] * (-np.log(1 - s))
    return 1 / (1 + np.exp(-z)), z

def cp_upper(k, n, level=0.95):
    if n == 0: return 1.0
    if k >= n: return 1.0
    return float(beta_dist.ppf(level, k + 1, n - k))

def cp_ci(k, n):
    if n == 0: return (None, None)
    lo = 0.0 if k == 0 else float(beta_dist.ppf(0.025, k, n - k + 1))
    hi = 1.0 if k == n else float(beta_dist.ppf(0.975, k + 1, n - k))
    return (lo, hi)

GRID = [0.001, 0.005] + [round(0.01 * i, 2) for i in range(1, 100)] + [0.995, 0.999]
def select_threshold(scores, answerable, nonempty):
    unans = ~answerable
    certified = []
    for t in sorted(GRID, reverse=True):  # strict -> permissive
        answered = (scores >= t) & nonempty
        k = int(np.sum(answered & unans)); n = int(np.sum(unans))
        up = cp_upper(k, n)
        if up <= ALPHA:
            certified.append((t, k, up))
        else:
            break
    if not certified:
        # empirical NP fallback (uncertified): most permissive t with cal FA point <= ALPHA
        fb = None
        for t in sorted(GRID):  # permissive -> strict, keep last satisfying? iterate all
            answered = (scores >= t) & nonempty
            k = int(np.sum(answered & unans)); n = int(np.sum(unans))
            if n and k / n <= ALPHA:
                fb = (t, k)
                break
        if fb is None:
            return {"t_star": 0.999, "certified": False, "fallback": "none",
                    "cal_fa_k": None, "cal_cp_upper": None}
        return {"t_star": fb[0], "certified": False, "fallback": "empirical_np",
                "cal_fa_k": fb[1], "cal_cp_upper": cp_upper(fb[1], int(np.sum(unans)))}
    t, k, up = certified[-1]
    return {"t_star": t, "certified": True, "cal_fa_k": k, "cal_cp_upper": up}

def write_per_query(path, rows, extra_cols):
    cols = ["anchor_idx", "construction", "study", "truth", "answerable", "conf",
            "top1_tier", "anchor_hit5"] + FEATURES + extra_cols + ["top5_json"]
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols); w.writeheader()
        for r in rows:
            out = {c: r.get(c) for c in cols}
            out["top5_json"] = json.dumps(r["top5"])
            w.writerow(out)

def stage_fitcal():
    specs, _ = read_specs(os.path.join(HERE, "e2_burned_queries.csv"))
    burned = compute_all(specs)
    y = np.array([r["answerable"] for r in burned], dtype=float)
    print(f"burned dedup n={len(burned)} unans={int(np.sum(1-y))}")
    models = {}
    for name, feats in [("H", FEATURES), ("H_noF2", [f for f in FEATURES if f != "stability"])]:
        X = np.array([[r[f] for f in feats] for r in burned], dtype=float)
        mean, sd = X.mean(axis=0), np.maximum(X.std(axis=0), 1e-9)
        Xs = (X - mean) / sd
        w = np.where(y == 1, len(y) / (2 * np.sum(y)), len(y) / (2 * np.sum(1 - y)))
        theta = fit_logistic(Xs, y, w)
        models[name] = {"feats": feats, "mean": mean, "sd": sd, "theta": theta}
        print(name, "theta", np.round(theta, 4).tolist())
    beta_theta = fit_beta(np.array([r["conf"] for r in burned]), y)
    print("beta theta", np.round(beta_theta, 4).tolist())
    assert beta_theta[1] + beta_theta[2] > 0, "beta map constant"
    # calibration
    specs, meta = read_specs(os.path.join(HERE, "e2_cal_queries.csv"))
    cal = compute_all(specs)
    ans = np.array([r["answerable"] for r in cal], dtype=bool)
    nonempty = np.array([r["top1_tier"] is not None for r in cal])
    out = {"models": {}, "beta_theta": beta_theta.tolist(),
           "burned_n": len(burned), "burned_unans": int(np.sum(1 - y)),
           "cal_n": len(cal), "cal_unans": int(np.sum(~ans))}
    for name in ["H", "H_noF2"]:
        m = models[name]
        scores, z = head_scores(cal, m, m["feats"])
        for r, s, zz in zip(cal, scores, z): r[f"score_{name}"] = float(s); r[f"logit_{name}"] = float(zz)
        sel = select_threshold(scores, ans, nonempty)
        out["models"][name] = {"feats": m["feats"], "mean": m["mean"].tolist(),
                               "sd": m["sd"].tolist(), "theta": m["theta"].tolist(),
                               "threshold": sel}
        print(name, "cal threshold", sel)
    scores, z = beta_scores(cal, beta_theta)
    for r, s, zz in zip(cal, scores, z): r["score_B"] = float(s); r["logit_B"] = float(zz)
    sel = select_threshold(scores, ans, nonempty)
    out["beta_threshold"] = sel
    print("B cal threshold", sel)
    # burned scores for record
    for name in ["H", "H_noF2"]:
        m = models[name]; s, z = head_scores(burned, m, m["feats"])
        for r, ss, zz in zip(burned, s, z): r[f"score_{name}"] = float(ss); r[f"logit_{name}"] = float(zz)
    s, z = beta_scores(burned, beta_theta)
    for r, ss, zz in zip(burned, s, z): r["score_B"] = float(ss); r["logit_B"] = float(zz)
    write_per_query(os.path.join(HERE, "e2_burned_per_query.csv"), burned,
                    ["score_H", "logit_H", "score_H_noF2", "logit_H_noF2", "score_B", "logit_B"])
    write_per_query(os.path.join(HERE, "e2_cal_per_query.csv"), cal,
                    ["score_H", "logit_H", "score_H_noF2", "logit_H_noF2", "score_B", "logit_B"])
    with open(os.path.join(HERE, "e2_model.json"), "w") as f:
        json.dump(out, f, indent=1)
    print("fitcal done")

# ---------- metrics ----------
def aurc_augrc(scores, risk):
    order = np.argsort(-scores, kind="stable")
    s, r = scores[order], risk[order]
    n = len(s); pts = [(0.0, 0.0, 0.0)]  # cov, risk, gen-risk
    cum, i = 0.0, 0
    while i < n:
        j = i
        while j < n and s[j] == s[i]:
            cum += r[j]; j += 1
        pts.append((j / n, cum / j, cum / n)); i = j
    aurc = pts[1][0] * pts[1][1] + sum(
        (pts[k][0] - pts[k-1][0]) * (pts[k][1] + pts[k-1][1]) / 2
        for k in range(2, len(pts)))
    augrc = sum((pts[k][0] - pts[k-1][0]) * (pts[k][2] + pts[k-1][2]) / 2
                for k in range(1, len(pts)))
    return float(aurc), float(augrc), pts

def fa_at_matched_cov(scores, ans, nonempty, target=0.95):
    ans_scores = np.sort(scores[ans & nonempty])[::-1]
    if len(ans_scores) == 0: return None
    k = min(len(ans_scores), max(1, math.ceil(target * np.sum(ans))))
    t = ans_scores[k - 1]
    answered = (scores >= t) & nonempty
    fa = np.mean(answered[~ans]) if np.sum(~ans) else None
    cov = np.mean(answered[ans]) if np.sum(ans) else None
    return {"threshold": float(t), "fa": float(fa), "cov_ans_realised": float(cov)}

def arm_metrics(answered, ans, risk_scope):
    n_unans, n_ans = int(np.sum(~ans)), int(np.sum(ans))
    k_fa = int(np.sum(answered & ~ans)); k_cov = int(np.sum(answered & ans))
    fa = k_fa / n_unans if n_unans else None
    cov = k_cov / n_ans if n_ans else None
    n_answ = int(np.sum(answered))
    sel_risk = float(np.mean(risk_scope[answered])) if n_answ else None
    return {"fa": fa, "fa_k": k_fa, "n_unans": n_unans, "fa_cp95_ci": cp_ci(k_fa, n_unans),
            "fa_cp95_upper_onesided": cp_upper(k_fa, n_unans),
            "cov_ans": cov, "cov_k": k_cov, "n_ans": n_ans,
            "cov_overall_std": (0.8575 * cov + 0.1425 * fa) if cov is not None and fa is not None else None,
            "n_answered": n_answ, "selective_scope_risk": sel_risk}

def cluster_bootstrap(rows, stat_fn, reps=2000, seed=BASE_SEED + 31):
    studies = sorted(set(r["study"] for r in rows))
    by_study = {s: [i for i, r in enumerate(rows) if r["study"] == s] for s in studies}
    rng = np.random.default_rng(seed)
    vals, skipped = [], 0
    for _ in range(reps):
        pick = rng.choice(studies, size=len(studies), replace=True)
        idx = np.concatenate([by_study[s] for s in pick])
        v = stat_fn(idx)
        if v is None or (isinstance(v, float) and not math.isfinite(v)):
            skipped += 1; continue
        vals.append(v)
    if not vals: return {"ci": None, "skipped": skipped}
    return {"ci": [float(np.percentile(vals, 2.5)), float(np.percentile(vals, 97.5))],
            "skipped": skipped, "reps_used": len(vals)}

def stage_confirm():
    model = json.load(open(os.path.join(HERE, "e2_model.json")))
    specs, meta = read_specs(os.path.join(HERE, "e2_conf_queries.csv"))
    conf_rows = compute_all(specs)
    ans = np.array([r["answerable"] for r in conf_rows], dtype=bool)
    nonempty = np.array([r["top1_tier"] is not None for r in conf_rows])
    risk_scope = np.array([(not r["answerable"]) or r["top1_tier"] is None or r["top1_tier"] == 3
                           for r in conf_rows], dtype=float)
    scores = {}
    for name in ["H", "H_noF2"]:
        m = model["models"][name]
        mm = {"mean": np.array(m["mean"]), "sd": np.array(m["sd"]), "theta": np.array(m["theta"])}
        s, z = head_scores(conf_rows, mm, m["feats"])
        scores[name] = s
        for r, ss, zz in zip(conf_rows, s, z): r[f"score_{name}"] = float(ss); r[f"logit_{name}"] = float(zz)
    s, z = beta_scores(conf_rows, np.array(model["beta_theta"]))
    scores["B"] = s
    for r, ss, zz in zip(conf_rows, s, z): r["score_B"] = float(ss); r["logit_B"] = float(zz)
    conf_arr = np.array([r["conf"] for r in conf_rows])
    thresholds = {"H": model["models"]["H"]["threshold"]["t_star"],
                  "H_noF2": model["models"]["H_noF2"]["threshold"]["t_star"],
                  "B": model["beta_threshold"]["t_star"]}
    answered = {
        "H": (scores["H"] >= thresholds["H"]) & nonempty,
        "H_noF2": (scores["H_noF2"] >= thresholds["H_noF2"]) & nonempty,
        "B": (scores["B"] >= thresholds["B"]) & nonempty,
        "G": np.array([r["top1_tier"] == 1 for r in conf_rows]),
        "R": (conf_arr >= 0.545) & nonempty,
        "V3": (conf_arr >= 0.50) & nonempty,
    }
    results = {"n_conf": len(conf_rows), "n_unans": int(np.sum(~ans)), "n_ans": int(np.sum(ans)),
               "thresholds": thresholds, "arms": {}, "constructions": {}}
    for arm, answ in answered.items():
        results["arms"][arm] = arm_metrics(answ, ans, risk_scope)
        # study-level CP + error concentration
        unans_studies = sorted(set(r["study"] for r, a in zip(conf_rows, ans) if not a))
        fa_studies = sorted(set(r["study"] for r, a, w in zip(conf_rows, ans, answ) if not a and w))
        results["arms"][arm]["unans_studies"] = len(unans_studies)
        results["arms"][arm]["fa_studies"] = len(fa_studies)
        results["arms"][arm]["study_level_cp95_upper"] = cp_upper(len(fa_studies), len(unans_studies))
        fa_by_study = Counter(r["study"] for r, a, w in zip(conf_rows, ans, answ) if not a and w)
        results["arms"][arm]["max_fa_per_study"] = max(fa_by_study.values()) if fa_by_study else 0
        # answered anchor hit
        hit = [r["anchor_hit5"] for r, w in zip(conf_rows, answ) if w]
        results["arms"][arm]["answered_anchor_hit5"] = float(np.mean(hit)) if hit else None
    for arm in ["H", "H_noF2", "B"]:
        logit = np.array([r[f"logit_{arm}"] for r in conf_rows])
        aurc, augrc, _ = aurc_augrc(logit, risk_scope)
        results["arms"][arm]["aurc"] = aurc; results["arms"][arm]["augrc"] = augrc
        results["arms"][arm]["fa_at_cov95"] = fa_at_matched_cov(scores[arm], ans, nonempty, 0.95)
        results["arms"][arm]["fa_at_cov90"] = fa_at_matched_cov(scores[arm], ans, nonempty, 0.90)
        results["arms"][arm]["fa_at_cov98"] = fa_at_matched_cov(scores[arm], ans, nonempty, 0.98)
    # per-construction
    for cons in CONSTRUCTIONS:
        idx = np.array([r["construction"] == cons for r in conf_rows])
        if not np.any(idx): continue
        results["constructions"][cons] = {
            arm: arm_metrics(answered[arm][idx], ans[idx], risk_scope[idx]) for arm in answered}
    # study-balanced sensitivity for H
    counts = Counter(r["study"] for r in conf_rows)
    wts = np.array([1.0 / counts[r["study"]] for r in conf_rows])
    for arm in ["H", "B", "G"]:
        answ = answered[arm]
        fa_w = np.sum(wts[~ans & answ]) / np.sum(wts[~ans])
        cov_w = np.sum(wts[ans & answ]) / np.sum(wts[ans])
        results["arms"][arm]["study_balanced"] = {"fa": float(fa_w), "cov_ans": float(cov_w)}
    # burned-absent-study sensitivity
    burned_studies = set()
    for r in csv.DictReader(open(os.path.join(HERE, "e2_burned_per_query.csv"))):
        burned_studies.add(r["study"])
    keep = np.array([r["study"] not in burned_studies for r in conf_rows])
    results["burned_absent_subset"] = {"n": int(np.sum(keep)), "n_unans": int(np.sum(keep & ~ans)),
        "arms": {arm: arm_metrics(answered[arm][keep], ans[keep], risk_scope[keep]) for arm in answered}}
    results["conf_studies"] = len(set(r["study"] for r in conf_rows))
    results["conf_studies_in_burned"] = len(set(r["study"] for r in conf_rows) & burned_studies)
    # cluster bootstrap: FA_H, cov_H, FA diff matched cov95, AURC/AUGRC diffs
    logitH = np.array([r["logit_H"] for r in conf_rows]); logitB = np.array([r["logit_B"] for r in conf_rows])
    def stat_fa_h(idx):
        a, w = ans[idx], answered["H"][idx]
        return float(np.mean(w[~a])) if np.sum(~a) else None
    def stat_cov_h(idx):
        a, w = ans[idx], answered["H"][idx]
        return float(np.mean(w[a])) if np.sum(a) else None
    def stat_fa_diff95(idx):
        a, ne = ans[idx], nonempty[idx]
        fh = fa_at_matched_cov(scores["H"][idx], a, ne, 0.95)
        fb = fa_at_matched_cov(scores["B"][idx], a, ne, 0.95)
        if fh is None or fb is None: return None
        return fh["fa"] - fb["fa"]
    def stat_aurc_diff(idx):
        return aurc_augrc(logitH[idx], risk_scope[idx])[0] - aurc_augrc(logitB[idx], risk_scope[idx])[0]
    def stat_augrc_diff(idx):
        return aurc_augrc(logitH[idx], risk_scope[idx])[1] - aurc_augrc(logitB[idx], risk_scope[idx])[1]
    results["bootstrap"] = {
        "fa_H": cluster_bootstrap(conf_rows, stat_fa_h),
        "cov_ans_H": cluster_bootstrap(conf_rows, stat_cov_h),
        "fa_diff_matched_cov95_H_minus_B": cluster_bootstrap(conf_rows, stat_fa_diff95),
        "aurc_diff_H_minus_B": cluster_bootstrap(conf_rows, stat_aurc_diff),
        "augrc_diff_H_minus_B": cluster_bootstrap(conf_rows, stat_augrc_diff),
    }
    write_per_query(os.path.join(HERE, "e2_conf_per_query.csv"), conf_rows,
                    ["score_H", "logit_H", "score_H_noF2", "logit_H_noF2", "score_B", "logit_B"])
    # ---- noise secondary ----
    rows_all, recs, by_cm = load()
    modal = modal_categories(recs)
    rng_noise = random.Random(BASE_SEED + 77)
    noise_specs, transitions = [], Counter()
    clean_best = [r["best_tier"] for r in conf_rows]
    for (anchor_idx, cons, fields), r in zip(specs, conf_rows):
        q = query_from_fields(recs[anchor_idx], fields, cons)
        log = Counter()
        qn = structured_noise(q, 0.20, rng_noise, modal, log)
        noise_specs.append((anchor_idx, cons, fields_of(qn)))
        transitions["field_changes"] += sum(v for k, v in log.items() if k.endswith("_changed") or k.startswith("inter_flip"))
        transitions["unchanged"] += int(fields_of(qn)[:7] == fields[:7])
    noise_rows = compute_all(noise_specs)
    # stated answerability + transitions
    for r_clean, r_noise in zip(conf_rows, noise_rows):
        transitions[f"clean{int(r_clean['answerable'])}_stated{int(r_noise['answerable'])}"] += 1
    nscores = {}
    for name in ["H", "H_noF2"]:
        m = model["models"][name]
        mm = {"mean": np.array(m["mean"]), "sd": np.array(m["sd"]), "theta": np.array(m["theta"])}
        s, z = head_scores(noise_rows, mm, m["feats"]); nscores[name] = s
        for r, ss, zz in zip(noise_rows, s, z): r[f"score_{name}"] = float(ss); r[f"logit_{name}"] = float(zz)
    s, z = beta_scores(noise_rows, np.array(model["beta_theta"])); nscores["B"] = s
    for r, ss, zz in zip(noise_rows, s, z): r["score_B"] = float(ss); r["logit_B"] = float(zz)
    n_nonempty = np.array([r["top1_tier"] is not None for r in noise_rows])
    n_conf = np.array([r["conf"] for r in noise_rows])
    n_answered = {
        "H": (nscores["H"] >= thresholds["H"]) & n_nonempty,
        "H_noF2": (nscores["H_noF2"] >= thresholds["H_noF2"]) & n_nonempty,
        "B": (nscores["B"] >= thresholds["B"]) & n_nonempty,
        "G": np.array([r["top1_tier"] == 1 for r in noise_rows]),
        "R": (n_conf >= 0.545) & n_nonempty,
        "V3": (n_conf >= 0.50) & n_nonempty,
    }
    # clean-tier of noisy top1 / top5
    clean_top1_tier, svr_vals = [], []
    for r_noise, cb in zip(noise_rows, clean_best):
        top5 = r_noise["top5"]
        clean_top1_tier.append(cb[top5[0]] if top5 else None)
        svr_vals.append(statistics.mean(cb[cm] == 3 for cm in top5) if top5 else None)
    clean_top1_tier = np.array([t if t is not None else -1 for t in clean_top1_tier])
    noise_risk = np.array([(not a) or t == 3 or t == -1 for a, t in zip(ans, clean_top1_tier)], dtype=float)
    noise_res = {"transitions": dict(transitions), "arms": {}}
    for arm, answ in n_answered.items():
        m = arm_metrics(answ, ans, noise_risk)
        m["safe_coverage"] = float(np.mean(answ[ans] & (clean_top1_tier[ans] == 1)))
        answ_idx = np.where(answ)[0]
        m["answered_top1_clean_tier1_rate"] = float(np.mean(clean_top1_tier[answ_idx] == 1)) if len(answ_idx) else None
        sv = [svr_vals[i] for i in answ_idx if svr_vals[i] is not None]
        m["answered_svr5"] = float(np.mean(sv)) if sv else None
        m["answered_empty_top5"] = int(sum(1 for i in answ_idx if svr_vals[i] is None))
        noise_res["arms"][arm] = m
    for arm in ["H", "H_noF2", "B"]:
        logit = np.array([r[f"logit_{arm}"] for r in noise_rows])
        aurc, augrc, _ = aurc_augrc(logit, noise_risk)
        noise_res["arms"][arm]["aurc_noise"] = aurc
        noise_res["arms"][arm]["augrc_noise"] = augrc
        noise_res["arms"][arm]["fa_at_cov95_noise"] = fa_at_matched_cov(nscores[arm], ans, n_nonempty, 0.95)
        noise_res["arms"][arm]["fa_at_cov90_noise"] = fa_at_matched_cov(nscores[arm], ans, n_nonempty, 0.90)
    # unchanged subset
    unchanged = np.array([fields_of(query_from_fields(recs[s[0]], s[2], s[1]))[:7] ==
                          tuple(specs[i][2][:7]) for i, s in enumerate(noise_specs)])
    noise_res["unchanged_subset"] = {"n": int(np.sum(unchanged)),
        "arms": {arm: arm_metrics(n_answered[arm][unchanged], ans[unchanged], noise_risk[unchanged])
                 for arm in n_answered}}
    results["noise"] = noise_res
    for r, ct, sv in zip(noise_rows, clean_top1_tier, svr_vals):
        r["clean_top1_tier"] = int(ct); r["svr5_clean"] = sv
    write_per_query(os.path.join(HERE, "e2_conf_noise_per_query.csv"), noise_rows,
                    ["score_H", "logit_H", "score_H_noF2", "logit_H_noF2", "score_B", "logit_B",
                     "clean_top1_tier", "svr5_clean"])
    with open(os.path.join(HERE, "e2_results.json"), "w") as f:
        json.dump(results, f, indent=1, default=str)
    # figure
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, axes = plt.subplots(1, 2, figsize=(10, 4), sharey=True)
    for ax, (lgH, lgB, risk, title) in zip(axes, [
            (logitH, logitB, risk_scope, "Clean confirmation"),
            (np.array([r["logit_H"] for r in noise_rows]),
             np.array([r["logit_B"] for r in noise_rows]), noise_risk, "Structured noise p=0.20")]):
        for logit, label in [(lgH, "H learned head"), (lgB, "B beta recalibration")]:
            _, _, pts = aurc_augrc(logit, risk)
            ax.plot([p[0] for p in pts[1:]], [p[1] for p in pts[1:]], label=label)
        ax.set_xlabel("coverage (answered fraction)"); ax.set_title(title)
        ax.set_ylim(0, 0.45); ax.grid(alpha=0.3); ax.legend()
    axes[0].set_ylabel("selective scope risk")
    fig.tight_layout()
    fig.savefig(os.path.join(HERE, "e2_risk_coverage.png"), dpi=200)
    fig.savefig(os.path.join(HERE, "e2_risk_coverage.pdf"))
    print(json.dumps({k: results[k] for k in ["n_conf", "n_unans", "n_ans", "thresholds"]}, indent=1))
    for arm in answered:
        a = results["arms"][arm]
        print(arm, "FA", a["fa_k"], "/", a["n_unans"], "=", round(a["fa"], 4),
              "cov_ans", round(a["cov_ans"], 4))
    print("noise FA:", {arm: (noise_res["arms"][arm]["fa_k"], round(noise_res["arms"][arm]["fa"], 4))
                        for arm in n_answered})
    print("confirm done")

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("stage", choices=["enumerate", "fitcal", "confirm"])
    args = ap.parse_args()
    {"enumerate": stage_enumerate, "fitcal": stage_fitcal, "confirm": stage_confirm}[args.stage]()
