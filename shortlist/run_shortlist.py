#!/usr/bin/env python3
"""Evidence-gated unranked shortlist experiment. Protocol: PREREGISTRATION.md.
Modes: --dev (dev split + invariants only), --confirm (single confirmatory look).
"""
import argparse, csv, hashlib, json, math, os, random, statistics, sys
from collections import defaultdict, Counter
import copy

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(BASE, "pivot"))
sys.path.insert(0, os.path.join(BASE, "head-to-head"))

import common
from common import load, Query, tier_of, pool, tradeoff_status, SEED
from v3_exp23_ranking_noise import (build_queries_v3, custom_pass, evidence_state,
                                   study_points, modal_categories, CONFUSION_GROUPS, KABCO)
from run_head_to_head import dai_rank

SEED_SS = 20261224

def sha(s): return hashlib.sha256(s.encode()).hexdigest()

def burned_ids(recs, by_cm):
    burned = set()
    for q in build_queries_v3(recs):
        burned.add(q.anchor_idx)
    studies_of = defaultdict(set)
    for r in recs: studies_of[r.cm].add(r.study)
    eligible = [r for r in recs if not r.crash_broad and r.crash_raw != "other"
                and len(studies_of[r.cm]) >= 2]
    rng = random.Random(SEED)
    for a in rng.sample(eligible, 1000):
        burned.add(a.idx)
    cal = os.path.join(BASE, "calibration")
    for f in ["e2_burned_queries.csv", "e2_cal_queries.csv", "e2_conf_queries.csv"]:
        p = os.path.join(cal, f)
        if os.path.exists(p):
            for row in csv.DictReader(open(p)):
                burned.add(int(row["anchor_idx"]))
    return burned

def scenario_sig(r):
    return (tuple(sorted(r.crash)), r.sev_broad, tuple(sorted(r.sev)), r.inter,
            tuple(sorted(r.road)), tuple(sorted(r.area)), r.traffic)

def select_anchors(recs, by_cm, burned):
    studies_of = defaultdict(set)
    for r in recs: studies_of[r.cm].add(r.study)
    elig = [r for r in recs if not r.crash_broad and "other" not in r.crash
            and r.inter in ("yes", "no") and len(studies_of[r.cm]) >= 2
            and r.idx not in burned]
    bystudy = defaultdict(list)
    for r in elig: bystudy[r.study].append(r)
    sel = []
    for st, rs in bystudy.items():
        rs = sorted(rs, key=lambda r: sha(f"shortlist-anchor-v1|{r.idx}"))
        seen, got = set(), []
        for r in rs:
            s = scenario_sig(r)
            if s in seen: continue
            seen.add(s); got.append(r)
            if len(got) >= 3: break
        sel += got
    confirm = [r for r in sel if int(sha(f"shortlist-split-v1|{r.study}"), 16) % 5 != 0]
    dev = [r for r in sel if r not in confirm]
    return confirm, dev, len(elig)

def query_from_fields(anchor, fields, stratum):
    q = Query(anchor, stratum)
    q.crash = frozenset(fields[0]); q.sev = frozenset(fields[1]); q.sev_broad = fields[2]
    q.inter = fields[3]; q.road = frozenset(fields[4]); q.area = frozenset(fields[5])
    q.traffic = fields[6]; q.itype = fields[7]
    specified = [bool(q.crash), not q.sev_broad, q.inter in ("yes", "no"),
                 bool(q.road), bool(q.area), q.traffic is not None]
    q.completeness = sum(specified) / 6.0
    return q

def load_qu(recs):
    out = []
    cal = os.path.join(BASE, "calibration")
    for f in ["e2_cal_queries.csv", "e2_conf_queries.csv"]:
        for row in csv.DictReader(open(os.path.join(cal, f))):
            if row["answerable"] != "0": continue
            fields = json.loads(row["fields_json"])
            fields = (tuple(fields[0]), tuple(fields[1]), fields[2], fields[3],
                      tuple(fields[4]), tuple(fields[5]), fields[6], fields[7])
            anchor = recs[int(row["anchor_idx"])]
            out.append(query_from_fields(anchor, fields, "qu_census"))
    return out

def severe_demote(q, cm, by_cm, exclude_study):
    for c in by_cm[cm]:
        if c.study == exclude_study or c.cmf is None: continue
        disjoint = c.crash_broad or (q.crash and not (q.crash & c.crash))
        if not disjoint: continue
        if c.sev_broad or not c.sev or not c.sev <= {"k", "a"}: continue
        if (c.cmf > 1.05 and c.stars is not None and c.stars >= 3 and c.se is not None
                and math.log(c.cmf) - 1.96 * c.se / c.cmf > 0):
            return True
    return False

def phi(x):
    return 0.5 * (1 + math.erf(x / math.sqrt(2)))

def evaluate(q, recs, by_cm):
    """All arms for one query. Returns dict."""
    exclude = q.anchor_study
    tiers = [tier_of(q, c) if c.study != exclude else 0 for c in recs]
    custom = custom_pass(q, recs, exclude)
    entries = custom["entries"]
    tier1 = {cm for cm, e in entries.items() if e["tier_best"] == 1}
    answerable = len(tier1) >= 1

    # S0 eligible
    eligible, demoted = [], []
    for cm in tier1:
        e = entries[cm]
        if e["state"] == "benefit":
            if severe_demote(q, cm, by_cm, exclude):
                demoted.append(cm)
            else:
                eligible.append(cm)
    def cut_key(cm):
        p = entries[cm]["pool"]
        return (-p["k_studies"], p["pi_log_width"], cm)
    eligible_sorted = sorted(eligible, key=cut_key)
    s0_cap8 = eligible_sorted[:8]
    s0_set5 = eligible_sorted[:5]
    if not answerable:
        s0_status = "ABSTAIN-SCOPE"
    elif not eligible:
        s0_status = "ABSTAIN-EVIDENCE"
    else:
        s0_status = "ANSWERED"

    # S0-PI controls
    def p_harm(cm):
        p = entries[cm]["pool"]
        sd = math.sqrt(p["se_mu"] ** 2 + p["tau2"])
        return phi(p["mu"] / sd) if sd > 0 else (1.0 if p["mu"] > 0 else 0.0)
    s0pi = [cm for cm in eligible_sorted if p_harm(cm) <= 0.20][:8]
    s0pi_hi = [cm for cm in eligible_sorted
               if entries[cm]["pool"]["pi_hi"] < 1][:8]

    # gate+v3
    v3_order = custom["orders"]["v3"]
    gate_v3_5 = v3_order[:5] if answerable else []
    gate_v3_8 = v3_order[:8] if answerable else []

    # S6 steelman Dai-style
    s6_out, s6_diag = dai_rank(q, recs, exclude, tiers, variant="S6")
    s6_cms = [cm for cm, rep in s6_out]
    s9_out, _ = dai_rank(q, recs, exclude, tiers, variant="S9")
    s9_cms = [cm for cm, rep in s9_out]
    s6_rep = {cm: rep for cm, rep in s6_out}

    # Tier2-mixed ablation: pool Tier<=2 records per treatment
    mixed_recs = defaultdict(list)
    for c in recs:
        if c.study == exclude: continue
        if tiers[c.idx] in (1, 2):
            mixed_recs[c.cm].append(c)
    tier2_eligible = []
    for cm, rs in mixed_recs.items():
        p = pool(rs)
        if p.get("mu") is not None and p["k_studies"] >= 2 and p["ci_hi"] < 1:
            tier2_eligible.append(cm)
    tier2_eligible.sort()

    # random thinning matched to S0 Set@5 size, from gate+v3 top5
    rng = random.Random(SEED_SS + 2 + q.anchor_idx)
    m = len(s0_set5)
    thin_draws = []
    for _ in range(20):
        if m == 0 or not gate_v3_5:
            thin_draws.append([])
        else:
            thin_draws.append(rng.sample(gate_v3_5, min(m, len(gate_v3_5))))

    arms = {
        "s0_cap8": s0_cap8, "s0_set5": s0_set5,
        "gate_v3_5": gate_v3_5, "gate_v3_8": gate_v3_8,
        "s6_5": s6_cms[:5], "s6_8": s6_cms[:8], "s9_5": s9_cms[:5], "s9_3": s9_cms[:3], "s0_set3": eligible_sorted[:3], "gate_v3_3": (v3_order[:3] if answerable else []),
        "s0pi_cap8": s0pi, "s0pi_hi_cap8": s0pi_hi,
        "tier2_mixed": tier2_eligible[:8],
    }
    # slot diagnostics
    slot = {}
    all_cms = set()
    for v in arms.values(): all_cms.update(v)
    all_cms.update(demoted)
    for cm in all_cms:
        e = entries.get(cm)
        if e is not None:
            bt, state, k = e["tier_best"], e["state"], e["pool"]["k_studies"]
            mu, se_mu = e["pool"].get("mu"), e["pool"].get("se_mu")
        else:
            bt = custom["best_tier"].get(cm, 3); state = None; k = 0; mu = se_mu = None
        gt, flagged = tradeoff_status(q, cm, by_cm, exclude)
        gt_strict = flag_strict = False
        for c in by_cm[cm]:
            if c.study == exclude or c.cmf is None or c.crash_broad: continue
            if not (q.crash and not (q.crash & c.crash)): continue
            if c.cmf > 1.05 and c.stars is not None and c.stars >= 3 and c.inter == q.inter:
                gt_strict = True
            if (c.cmf > 1.0 and c.se is not None
                    and math.log(c.cmf) - 1.96 * c.se / c.cmf > 0):
                flag_strict = True
        slot[cm] = {"best_tier": bt, "state": state, "k": k, "mu": mu,
                    "se_mu": se_mu, "td_gt": gt, "td_flag": flagged, "td_gt_strict": gt_strict, "td_flag_strict": flag_strict,
                    "studies": sorted(set(r.study for r in custom["best_recs"][cm][1]
                                          if r.y is not None)) if cm in custom["best_recs"] else []}
    return {"answerable": answerable, "s0_status": s0_status,
            "eligible_n": len(eligible), "demoted_n": len(demoted), "demoted": demoted,
            "overflow_n": max(0, len(eligible) - 8),
            "arms": arms, "thin_draws": thin_draws, "slot": slot,
            "s6_diag": s6_diag, "tier1_n": len(tier1)}

def arm_metrics(rows, arm):
    slots = [r["slot"][cm] for r in rows for cm in r["arms"][arm]]
    n = len(slots)
    def mean(xs): return statistics.mean(xs) if xs else None
    return {
        "displayed_slots": n,
        "svr": mean([1.0 if s["best_tier"] == 3 else 0.0 for s in slots]),
        "thin_share": mean([1.0 if s["state"] == "thin" else 0.0 for s in slots]),
        "anchor_recovery": mean([1.0 if r["truth"] in r["arms"][arm] else 0.0 for r in rows]),
        "td_gt_slots": sum(1 for s in slots if s["td_gt"]),
        "td_flagged_gt": sum(1 for s in slots if s["td_gt"] and s["td_flag"]),
        "td_recall": (sum(1 for s in slots if s["td_gt"] and s["td_flag"]) /
                      sum(1 for s in slots if s["td_gt"])) if any(s["td_gt"] for s in slots) else None,
        "td_exposure_per_slot": mean([1.0 if s["td_gt"] else 0.0 for s in slots]),
        "nonempty_rate": mean([1.0 if r["arms"][arm] else 0.0 for r in rows]),
        "mean_size": mean([len(r["arms"][arm]) for r in rows]),
    }

def cluster_boot(rows, fn, cluster_key, reps=2000, seed=SEED_SS + 5):
    clusters = defaultdict(list)
    for r in rows: clusters[r[cluster_key]].append(r)
    keys = list(clusters); rng = random.Random(seed); vals = []
    for _ in range(reps):
        sample = [x for k in (rng.choice(keys) for _ in keys) for x in clusters[k]]
        v = fn(sample)
        if v is not None and math.isfinite(v): vals.append(v)
    if not vals: return None
    vals.sort()
    return [vals[int(0.025 * len(vals))], vals[min(len(vals) - 1, int(0.975 * len(vals)))]]

# ---------- H2 exact miscoding enumeration ----------
def noise_transitions(q, modal, p=0.20):
    """Yield (prob, stated_query) replicating structured_noise distribution."""
    crash_opts = [(1.0, q.crash)]
    if len(q.crash) == 1:
        tok = next(iter(q.crash))
        grp = next((g for g in CONFUSION_GROUPS if tok in g), None)
        if grp:
            repls = [t for t in grp if t != tok]
            crash_opts = [(1 - p, q.crash)] + [(p / len(repls), frozenset({t})) for t in repls]
    sev_opts = [(1.0, q.sev, q.sev_broad)]
    if not q.sev_broad and q.sev:
        letters = sorted(q.sev); opts = [(1 - p, q.sev, False)]
        for letter in letters:
            i = KABCO.index(letter)
            adj = [KABCO[j] for j in (i - 1, i + 1) if 0 <= j <= 4]
            for a in adj:
                opts.append((p / len(letters) / len(adj),
                             frozenset((set(q.sev) - {letter}) | {a}), False))
        # merge identical
        merged = {}
        for pr, sv, br in opts: merged[(sv, br)] = merged.get((sv, br), 0) + pr
        sev_opts = [(pr, sv, br) for (sv, br), pr in merged.items()]
    flip = min(1.0, 4 * p / 3) if q.inter == "yes" else 2 * p / 3
    other = "no" if q.inter == "yes" else "yes"
    inter_opts = [(1 - flip, q.inter), (flip, other)] if q.inter in ("yes", "no") else [(1.0, q.inter)]
    ctx_opts = [(1 - p, q.road, q.area, q.traffic),
                (p / 3, frozenset({modal["road"]}), q.area, q.traffic),
                (p / 3, q.road, frozenset({modal["area"]}), q.traffic),
                (p / 3, q.road, q.area, modal["traffic"])]
    for pc, crash in crash_opts:
        for ps, sev, sev_broad in sev_opts:
            for pi, inter in inter_opts:
                for px, road, area, traffic in ctx_opts:
                    s = copy.copy(q)
                    s.crash, s.sev, s.sev_broad = crash, sev, sev_broad
                    s.inter, s.road, s.area, s.traffic = inter, road, area, traffic
                    yield pc * ps * pi * px, s

def evaluate_light(q, recs, by_cm):
    exclude = q.anchor_study
    custom = custom_pass(q, recs, exclude)
    entries = custom["entries"]
    tier1 = {cm for cm, e in entries.items() if e["tier_best"] == 1}
    eligible = [cm for cm in tier1 if entries[cm]["state"] == "benefit"
                and not severe_demote(q, cm, by_cm, exclude)]
    return len(tier1) >= 1, len(eligible) > 0

def h2_exact(qu, recs, by_cm):
    modal = modal_categories(recs)
    cache = {}
    per = []
    for qi, q in enumerate(qu):
        fa_gate = fa_s0 = cov_gate = 0.0
        for prob, s in noise_transitions(q, modal):
            key = (tuple(sorted(s.crash)), tuple(sorted(s.sev)), s.sev_broad,
                   s.inter, tuple(sorted(s.road)), tuple(sorted(s.area)),
                   s.traffic, s.anchor_study)
            if key not in cache:
                cache[key] = evaluate_light(s, recs, by_cm)
            ans, s0_nonempty = cache[key]
            if ans: fa_gate += prob
            if s0_nonempty: fa_s0 += prob
        per.append({"qi": qi, "fa_gate": fa_gate, "fa_s0": fa_s0,
                    "delta": fa_gate - fa_s0, "study": q.anchor_study})
        if (qi + 1) % 50 == 0: print("H2", qi + 1, "cache", len(cache), flush=True)
    return per

# ---------- classifier diagnostic ----------
def scope_key(r):
    crash = ("ALL",) if r.crash_broad else tuple(sorted(r.crash))
    sev = ("ALL",) if r.sev_broad else tuple(sorted(r.sev))
    return (r.cm, crash, sev, r.inter)

def temporal_pairs(recs, bank_max, test_min):
    bank_by, test_by = defaultdict(list), defaultdict(list)
    for r in recs:
        if r.year is None or r.cmf is None or not (0 < r.cmf <= 10): continue
        if r.year <= bank_max: bank_by[scope_key(r)].append(r)
        elif r.year >= test_min: test_by[scope_key(r)].append(r)
    pairs = []
    for key, test_recs in test_by.items():
        bank_all = bank_by.get(key, [])
        bank = [r for r in bank_all if r.y is not None]
        if len(set(r.study for r in bank)) < 2 or not bank: continue
        p = pool(bank)
        by_study = defaultdict(list)
        for r in test_recs: by_study[r.study].append(math.log(r.cmf))
        stars = [r.stars for r in bank_all if r.stars is not None]
        years = [r.year for r in bank_all if r.year]
        feats = [
            statistics.mean(stars) if stars else 0.0,
            p["I2"] / 100.0,
            math.sqrt(p["tau2"]),
            statistics.mean([1.0 if r.se_source == "adjusted" else 0.0 for r in bank]),
            statistics.mean([1.0 if r.se is None else 0.0 for r in bank_all]),
            (max(years) - min(years)) if years else 0,
        ]
        sd = math.sqrt(p["se_mu"] ** 2 + p["tau2"])
        s0pi = phi(-p["mu"] / sd) if sd > 0 else (1.0 if p["mu"] < 0 else 0.0)
        for study, ys in by_study.items():
            y = statistics.median(ys)
            pairs.append({"unit": "|".join([key[0], ",".join(key[1]), ",".join(key[2]), key[3]]),
                          "test_study": study, "label": 1 if y < 0 else 0,
                          "feats": feats, "s0pi": min(0.999, max(0.001, s0pi))})
    return pairs

def ridge_logistic(X, y, offset, lam=1.0, iters=200):
    import numpy as np
    X = np.array(X, float); y = np.array(y, float); offset = np.array(offset, float)
    mu, sd = X.mean(0), X.std(0); sd[sd == 0] = 1.0
    Z = (X - mu) / sd
    Z = np.column_stack([np.ones(len(Z)), Z])
    beta = np.zeros(Z.shape[1])
    for _ in range(iters):
        eta = offset + Z @ beta
        pr = 1 / (1 + np.exp(-eta))
        W = pr * (1 - pr) + 1e-9
        grad = Z.T @ (y - pr) - lam * np.concatenate([[0], beta[1:]])
        H = Z.T @ (Z * W[:, None]) + lam * np.diag([0] + [1] * (Z.shape[1] - 1))
        step = np.linalg.solve(H, grad)
        beta += step
        if np.max(np.abs(step)) < 1e-8: break
    return beta, mu, sd

def predict_logistic(model, X, offset):
    import numpy as np
    beta, mu, sd = model
    Z = (np.array(X, float) - mu) / sd
    Z = np.column_stack([np.ones(len(Z)), Z])
    eta = np.array(offset, float) + Z @ beta
    return 1 / (1 + np.exp(-eta))

def platt_fit(scores, y):
    import numpy as np
    s = np.array(scores, float); y = np.array(y, float)
    logit = np.log(np.clip(s, 1e-6, 1 - 1e-6) / (1 - np.clip(s, 1e-6, 1 - 1e-6)))
    model = ridge_logistic([[v] for v in logit], y, [0.0] * len(y), lam=0.01)
    return model, logit

def classifier_run(recs):
    pairs = temporal_pairs(recs, 2014, 2015) + temporal_pairs(recs, 2019, 2020)
    # dedupe by unit+test_study (test era pairs may repeat train-era units; keep both eras distinct by bank)
    units = sorted(set(p["unit"] for p in pairs))
    rng = random.Random(SEED_SS + 7); rng.shuffle(units)
    folds = {u: i % 5 for i, u in enumerate(units)}
    for p in pairs:
        p["fold"] = folds[p["unit"]]
        p["offset"] = math.log(p["s0pi"] / (1 - p["s0pi"]))
    for p in pairs:
        p["pred_clf"] = p["pred_s0pi"] = None
    for f in range(5):
        tr = [p for p in pairs if p["fold"] != f]
        te = [p for p in pairs if p["fold"] == f]
        if not tr or not te: continue
        model = ridge_logistic([p["feats"] for p in tr], [p["label"] for p in tr],
                               [p["offset"] for p in tr])
        preds = predict_logistic(model, [p["feats"] for p in te], [p["offset"] for p in te])
        # S0-PI Platt recalibration on train
        pm, _ = platt_fit([p["s0pi"] for p in tr], [p["label"] for p in tr])
        te_logit = [[math.log(p["s0pi"] / (1 - p["s0pi"]))] for p in te]
        preds_s0 = predict_logistic(pm, te_logit, [0.0] * len(te))
        for p, a, b in zip(te, preds, preds_s0):
            p["pred_clf"], p["pred_s0pi"] = float(a), float(b)
    scored = [p for p in pairs if p["pred_clf"] is not None]
    def brier(rows, key): return statistics.mean((p[key] - p["label"]) ** 2 for p in rows)
    base_rate = statistics.mean(p["label"] for p in scored) if scored else None
    brier_clim = statistics.mean((base_rate - p["label"]) ** 2 for p in scored) if scored else None
    def skill(rows, key):
        br = statistics.mean(p["label"] for p in rows)
        bc = statistics.mean((br - p["label"]) ** 2 for p in rows)
        return 1 - brier(rows, key) / bc if bc else None
    delta = (skill(scored, "pred_clf") - skill(scored, "pred_s0pi")) if scored else None
    ci = cluster_boot(scored, lambda rows: skill(rows, "pred_clf") - skill(rows, "pred_s0pi"),
                      "unit", reps=2000, seed=SEED_SS + 8) if scored else None
    # calibration slope clf: logistic label ~ logit(pred)
    slope = None
    if scored:
        logits = [[math.log(min(0.999, max(0.001, p["pred_clf"])) /
                             (1 - min(0.999, max(0.001, p["pred_clf"]))))] for p in scored]
        m = ridge_logistic(logits, [p["label"] for p in scored], [0.0] * len(scored), lam=0.01)
        # beta[1] is on standardized logit; convert
        import numpy as np
        sd = float(np.std([x[0] for x in logits])) or 1.0
        slope = float(m[0][1] / sd)
    minority = min(sum(p["label"] for p in scored), len(scored) - sum(p["label"] for p in scored)) if scored else 0
    if len(units) < 30 or minority < 10:
        verdict = "INCONCLUSIVE-BY-DESIGN (support)"
    elif slope is not None and not (0.6 <= slope <= 1.5):
        verdict = "KILLED (calibration slope)"
    elif ci is not None and ci[1] < 0.02:
        verdict = "KILLED (delta skill UB < +0.02)"
    elif ci is not None and ci[0] > 0.02:
        verdict = "SIGNAL (exploratory diagnostic only; no augment/replace claim without engineer labels + prospective holdout)"
    else:
        verdict = "INCONCLUSIVE (CI spans kill/signal zone; S0 stands)"
    return {"n_pairs": len(scored), "n_units": len(units), "minority_events": minority,
            "base_rate": base_rate, "brier_clf": brier(scored, "pred_clf") if scored else None,
            "brier_s0pi_recal": brier(scored, "pred_s0pi") if scored else None,
            "skill_clf": skill(scored, "pred_clf") if scored else None,
            "skill_s0pi": skill(scored, "pred_s0pi") if scored else None,
            "delta_skill": delta, "delta_skill_ci95": ci,
            "calibration_slope_clf": slope, "verdict": verdict}

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=["dev", "confirm"], required=True)
    args = ap.parse_args()
    rows_csv, recs, by_cm = load()
    burned = burned_ids(recs, by_cm)
    confirm, dev, n_elig = select_anchors(recs, by_cm, burned)
    print(f"burned={len(burned)} eligible_fresh={n_elig} confirm={len(confirm)} dev={len(dev)}", flush=True)
    anchors = dev if args.mode == "dev" else confirm
    per = []
    for i, a in enumerate(anchors):
        q = Query(a, args.mode)
        ev = evaluate(q, recs, by_cm)
        # held-out Y
        ys = [r.cmf for r in by_cm[a.cm] if r.study == a.study and r.cmf is not None and r.cmf > 0
              and not r.crash_broad and (a.crash & r.crash)
              and (r.sev_broad or a.sev_broad or (a.sev & r.sev))
              and r.inter == a.inter]
        ev.update({"anchor_idx": a.idx, "study": a.study, "truth": a.cm,
                   "Y_median": statistics.median(ys) if ys else None})
        per.append(ev)
        if (i + 1) % 50 == 0: print(args.mode, i + 1, flush=True)

    ans = [r for r in per if r["answerable"]]
    arms = ["s0_cap8", "s0_set5", "s0_set3", "gate_v3_5", "gate_v3_8", "gate_v3_3", "s6_5", "s6_8", "s9_5", "s9_3",
            "s0pi_cap8", "s0pi_hi_cap8", "tier2_mixed"]
    out = {"mode": args.mode, "n_queries": len(per), "n_answerable": len(ans),
           "burned_n": len(burned),
           "burned_sha256": sha(",".join(map(str, sorted(burned)))),
           "arms_answerable": {a: arm_metrics(ans, a) for a in arms},
           "arms_all": {a: arm_metrics(per, a) for a in arms}}
    # random thinning
    def thin_metric(key_fn):
        vals = []
        for r in ans:
            vals.append(statistics.mean(key_fn(r, d) for d in r["thin_draws"]))
        return statistics.mean(vals) if vals else None
    out["random_thinning"] = {
        "anchor_recovery": thin_metric(lambda r, d: 1.0 if r["truth"] in d else 0.0),
        "thin_share": thin_metric(lambda r, d: statistics.mean(
            [1.0 if r["slot"][cm]["state"] == "thin" else 0.0 for cm in d]) if d else 0.0),
        "mean_size": thin_metric(lambda r, d: len(d)),
    }
    # invariants
    inv = {
        "I1_tier23_in_s0": sum(1 for r in per for cm in r["arms"]["s0_cap8"]
                               if r["slot"][cm]["best_tier"] != 1),
        "I2_nonbenefit_in_s0": sum(1 for r in per for cm in r["arms"]["s0_cap8"]
                                   if r["slot"][cm]["state"] != "benefit"),
    }
    out["invariants"] = inv
    out["s0_status_counts"] = dict(Counter(r["s0_status"] for r in per))
    # H4 NE
    ne = statistics.mean(1.0 if r["arms"]["s0_cap8"] else 0.0 for r in ans) if ans else None
    out["H4"] = {"NE": ne,
                 "NE_ci95": cluster_boot(ans, lambda rows: statistics.mean(
                     1.0 if r["arms"]["s0_cap8"] else 0.0 for r in rows), "study", reps=10000),
                 "choice_coverage_ge2": statistics.mean(
                     1.0 if len(r["arms"]["s0_cap8"]) >= 2 else 0.0 for r in ans) if ans else None,
                 "single_item_rate": statistics.mean(
                     1.0 if len(r["arms"]["s0_cap8"]) == 1 else 0.0 for r in ans) if ans else None,
                 "overflow_rate": statistics.mean(
                     1.0 if r["overflow_n"] > 0 else 0.0 for r in ans) if ans else None,
                 "size_dist": dict(Counter(len(r["arms"]["s0_cap8"]) for r in ans))}
    # H1 resolvability
    def r1(rows):
        tot = res = excl = 0
        for r in rows:
            cms = r["arms"]["s0_cap8"]
            for i in range(len(cms)):
                for j in range(i + 1, len(cms)):
                    a, b = r["slot"][cms[i]], r["slot"][cms[j]]
                    if set(a["studies"]) & set(b["studies"]):
                        excl += 1; continue
                    if a["mu"] is None or b["mu"] is None: continue
                    tot += 1
                    denom = math.sqrt(a["se_mu"] ** 2 + b["se_mu"] ** 2)
                    if denom > 0 and abs(a["mu"] - b["mu"]) / denom >= 1.96: res += 1
        return (res / tot if tot else None), tot, excl
    r1_val, r1_pairs, r1_excl = r1(ans)
    out["H1"] = {"R1": r1_val, "pairs": r1_pairs, "excluded_shared_study_pairs": r1_excl,
                 "R1_ci95": cluster_boot(ans, lambda rows: r1(rows)[0], "study")}
    # k>=3 stratum
    ans_k3 = [r for r in ans if r["arms"]["s0_cap8"] and
              all(r["slot"][cm]["k"] >= 3 for cm in r["arms"]["s0_cap8"])]
    macro_vals = []
    for r in ans:
        v, tot, _ = r1([r])
        if tot: macro_vals.append(v)
    for r in per: r["scenario"] = str(scenario_sig(recs[r["anchor_idx"]]))
    ans_s = [r for r in per if r["answerable"]]
    out["H1"].update({
        "R1_macro_query": statistics.mean(macro_vals) if macro_vals else None,
        "support": {"queries_with_pairs": len(macro_vals),
                    "studies": len(set(r["study"] for r in ans if len(r["arms"]["s0_cap8"]) >= 2))},
        "R1_ci95_scenario_cluster": cluster_boot(ans_s, lambda rows: r1(rows)[0], "scenario", reps=10000),
        "R1_ci95_study_cluster_B10000": cluster_boot(ans, lambda rows: r1(rows)[0], "study", reps=10000)})
    out["H1"]["k3_stratum"] = {"n_queries": len(ans_k3), "R1": r1(ans_k3)[0],
                               "pairs": r1(ans_k3)[1]}
    # H3
    s0m = out["arms_answerable"]["s0_cap8"]
    out["H3"] = {"TDR_S": s0m["td_recall"], "gt_slots": s0m["td_gt_slots"],
                 "flagged": s0m["td_flagged_gt"],
                 "TDR_ci95": cluster_boot(ans, lambda rows: arm_metrics(rows, "s0_cap8")["td_recall"], "study")}
    gt_s = [r["slot"][cm] for r in ans for cm in r["arms"]["s0_cap8"] if r["slot"][cm]["td_gt_strict"]]
    dem_gt = [r["slot"][cm] for r in ans for cm in r["demoted"] if r["slot"][cm]["td_gt"]]
    out["H3"].update({
        "TDR_strict": (statistics.mean(1.0 if x["td_flag_strict"] else 0.0 for x in gt_s) if gt_s else None),
        "gt_strict_slots": len(gt_s),
        "demoted_gt_slots": len(dem_gt),
        "demoted_flagged": sum(1 for x in dem_gt if x["td_flag"]),
        "label": "descriptive internal-linkage estimation; strict/loose side by side; no validated-detection claim"})
    # H5
    def fh(rows, arm):
        fav = [r for r in rows if r["Y_median"] is not None and r["Y_median"] < 1]
        adv = [r for r in rows if r["Y_median"] is not None and r["Y_median"] > 1.10]
        F = statistics.mean(1.0 if r["truth"] in r["arms"][arm] else 0.0 for r in fav) if fav else None
        H = statistics.mean(1.0 if r["truth"] in r["arms"][arm] else 0.0 for r in adv) if adv else None
        return F, H, len(fav), len(adv), \
            sum(1 for r in fav if r["truth"] in r["arms"][arm]), \
            sum(1 for r in adv if r["truth"] in r["arms"][arm])
    h5 = {}
    for arm in ["s0_set5", "gate_v3_5", "s6_5", "s9_5"]:
        F, H, nf, na, sf, sa = fh(ans, arm)
        h5[arm] = {"F": F, "H": H, "n_fav": nf, "n_adv": na,
                   "surfaced_fav": sf, "surfaced_adv": sa}
    h5["held_studies"] = len(set(r["study"] for r in ans if r["Y_median"] is not None))
    # temporal optimism surfaced anchor
    for arm in ["s0_set5", "gate_v3_5", "s6_5", "s9_5"]:
        biases = []
        for r in ans:
            if r["truth"] in r["arms"][arm] and r["Y_median"]:
                mu = r["slot"][r["truth"]]["mu"]
                if mu is not None: biases.append(mu - math.log(r["Y_median"]))
        h5[arm]["optimism_bias_surfaced"] = statistics.mean(biases) if biases else None
        h5[arm]["optimism_n"] = len(biases)
    out["H5"] = h5

    if args.mode == "confirm":
        qu = load_qu(recs)
        print("Q_U", len(qu), flush=True)
        qu_ev = [evaluate(q, recs, by_cm) for q in qu]
        out["qu_clean"] = {
            "n": len(qu),
            "s0_nonempty": sum(1 for e in qu_ev if e["arms"]["s0_cap8"]),
            "gate_answerable": sum(1 for e in qu_ev if e["answerable"]),
            "tier2_mixed_nonempty": sum(1 for e in qu_ev if e["arms"]["tier2_mixed"]),
            "s6_nonempty": sum(1 for e in qu_ev if e["arms"]["s6_5"]),
        }
        per_h2 = h2_exact(qu, recs, by_cm)
        out["H2"] = {
            "FA_noise_gate": statistics.mean(r["fa_gate"] for r in per_h2),
            "FA_noise_s0": statistics.mean(r["fa_s0"] for r in per_h2),
            "delta": statistics.mean(r["delta"] for r in per_h2),
            "delta_ci95": cluster_boot(per_h2, lambda rows: statistics.mean(
                r["delta"] for r in rows), "study", reps=10000),
            "n_scenarios": len(per_h2),
        }
        # H2 coverage cost: exact enumeration on confirm answerable anchors
        modal = modal_categories(recs)
        cache2 = {}
        cov_gate = cov_s0 = 0.0; n_cov = 0
        for a in confirm:
            q0 = Query(a, "confirm")
            # only clean-answerable
            key0 = (tuple(sorted(q0.crash)), tuple(sorted(q0.sev)), q0.sev_broad,
                    q0.inter, tuple(sorted(q0.road)), tuple(sorted(q0.area)),
                    q0.traffic, q0.anchor_study)
            if key0 not in cache2: cache2[key0] = evaluate_light(q0, recs, by_cm)
            if not cache2[key0][0]: continue
            n_cov += 1
            for prob, s_ in noise_transitions(q0, modal):
                key = (tuple(sorted(s_.crash)), tuple(sorted(s_.sev)), s_.sev_broad,
                       s_.inter, tuple(sorted(s_.road)), tuple(sorted(s_.area)),
                       s_.traffic, s_.anchor_study)
                if key not in cache2: cache2[key] = evaluate_light(s_, recs, by_cm)
                ans_, s0n = cache2[key]
                if ans_: cov_gate += prob
                if s0n: cov_s0 += prob
        if n_cov:
            out["H2"].update({
                "coverage_cost_corrupted_answerable": {
                    "n": n_cov, "gate_coverage": cov_gate / n_cov,
                    "s0_coverage": cov_s0 / n_cov,
                    "cost": (cov_gate - cov_s0) / n_cov},
                "matched_random_abstention_FA": out["H2"]["FA_noise_gate"] * (
                    (cov_s0 / n_cov) / (cov_gate / n_cov)) if cov_gate else None,
                "note": "Delta is nested operating-point/base-rate quantity; matched-random FA at S0 noisy coverage shown for selectivity context"})
        out["classifier"] = classifier_run(recs)

    suffix = "dev" if args.mode == "dev" else "confirm"
    with open(os.path.join(HERE, f"results-{suffix}.json"), "w") as f:
        json.dump(out, f, indent=1, default=str)
    with open(os.path.join(HERE, f"per_query-{suffix}.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["anchor_idx", "study", "truth", "answerable", "s0_status",
                    "eligible_n", "overflow_n", "Y_median"] +
                   [f"{a}_n" for a in arms] + [f"{a}_anchor" for a in arms])
        for r in per:
            w.writerow([r["anchor_idx"], r["study"], r["truth"], int(r["answerable"]),
                        r["s0_status"], r["eligible_n"], r["overflow_n"], r["Y_median"]] +
                       [len(r["arms"][a]) for a in arms] +
                       [int(r["truth"] in r["arms"][a]) for a in arms])
    print(json.dumps(out, indent=1, default=str)[:6000])

if __name__ == "__main__":
    main()
