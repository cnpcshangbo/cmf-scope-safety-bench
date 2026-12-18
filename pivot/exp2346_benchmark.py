#!/usr/bin/env python3
"""Experiments 2,3,4,6. Definitions: PREREGISTRATION-A.md."""
import csv, json, math, os, random, re, statistics
from collections import defaultdict, Counter
import common
from common import (load, Query, tier_of, rank_treatments, tradeoff_status,
                    confidence, pool, SEED, HERE)
from exp1_temporal import scope_key

SYSTEMS2 = ["v2","pilot_v1","lowest_cmf","highest_star","tfidf","numetric"]

# ---------- TF-IDF ----------
STOP = set("the a an and or of to in for on with from by at is are be".split())
def tok_text(s):
    return [t for t in re.findall(r"[a-z0-9]+", s.lower()) if t not in STOP and len(t) > 1]
SEV_WORDS = {"k":"fatal","a":"serious injury","b":"minor injury",
             "c":"possible injury","o":"property damage only"}
class Tfidf:
    """Exact TF-IDF refit per query excluding the anchor study from IDF
    fitting and scoring (review H2)."""
    def __init__(self, recs):
        self.df = Counter(); self.doc_tf = []
        self.index = defaultdict(list)
        for r in recs:
            tf = Counter(tok_text(r.text)); self.doc_tf.append(tf)
            self.df.update(tf.keys())
            for t in tf: self.index[t].append(r.idx)
        self.n = len(recs)
        self.study_docs = defaultdict(list)
        for r in recs: self.study_docs[r.study].append(r.idx)
    def rank(self, q, recs, exclude_study, info, systems_entry_pool):
        excl = self.study_docs.get(exclude_study, [])
        df = dict(self.df)
        for idx in excl:
            for t in self.doc_tf[idx]: df[t] -= 1
        n = self.n - len(excl)
        def idf(t):
            return math.log((n+1)/(df.get(t,0)+1))+1
        qtext = " ".join(list(q.crash)
                         + [SEV_WORDS[s] for s in q.sev]
                         + list(q.road) + list(q.area)
                         + ([q.traffic] if q.traffic else [])
                         + (["intersection"] if q.inter == "yes" else ["segment"]))
        qtf = Counter(tok_text(qtext))
        qvec = {t: (1+math.log(c))*idf(t) for t, c in qtf.items()}
        qnorm = math.sqrt(sum(v*v for v in qvec.values())) or 1.0
        cand = set()
        for t in qvec:
            for idx in self.index.get(t, []):
                if recs[idx].study != exclude_study: cand.add(idx)
        best = {}
        for idx in cand:
            tf = self.doc_tf[idx]
            dot = 0.0; norm2 = 0.0
            for t, c in tf.items():
                w = (1+math.log(c))*idf(t); norm2 += w*w
                if t in qvec: dot += (qvec[t]/qnorm)*w
            score = dot/(math.sqrt(norm2) or 1.0)
            cm = recs[idx].cm
            if cm not in best or score > best[cm][0]: best[cm] = (score, recs[idx])
        order = sorted(best, key=lambda cm: (-best[cm][0], cm))[:10]
        out = []
        for cm in order:
            rep = best[cm][1]
            out.append({"cm": cm, "tier_best": info["best_tier"][cm],
                        "tier_rep": info["tiers"][rep.idx],
                        "k_exact_studies": 0, "pool": systems_entry_pool(cm)})
        return out

def entry_pool_factory(q, recs, exclude_study, info):
    """Pool over best-tier records of a treatment (for TF-IDF entries)."""
    cache = {}
    def get(cm):
        if cm not in cache:
            t = info["best_tier"][cm]
            rs = [r for r in recs if r.cm == cm and r.study != exclude_study
                  and info["tiers"][r.idx] == t]
            cache[cm] = pool(rs)
        return cache[cm]
    return get

# ---------- query construction (Exp2) ----------
def build_queries(recs):
    rng = random.Random(SEED+2)
    elig = [r for r in recs if not r.crash_broad and "other" not in r.crash
            and r.inter in ("yes","no")]
    order = elig[:]; rng.shuffle(order)
    queries = []; used = set()
    for stratum, n_want in [("complete",400),("incomplete",200)]:
        got = 0
        for a in order:
            if got >= n_want: break
            if a.idx in used: continue
            used.add(a.idx); got += 1
            if stratum == "complete": queries.append(Query(a, "complete"))
            else: queries.append(Query(a, "incomplete", blank=("sev","traffic","road")))
    # sparse: severity -> single K/A, accept iff Tier-1 treatments <= 2
    got = 0; tried = 0
    for a in order:
        if got >= 200: break
        if a.idx in used: continue
        tried += 1
        sev = (a.sev if len(a.sev) == 1 and a.sev <= {"k","a"}
               else frozenset({rng.choice(["k","a"])}))
        q = Query(a, "sparse", sev_override=sev)
        tier1 = set()
        for c in recs:
            if c.study == a.study: continue
            if tier_of(q, c) == 1:
                tier1.add(c.cm)
                if len(tier1) > 2: break
        if len(tier1) <= 2:
            used.add(a.idx); got += 1; queries.append(q)
    print(f"queries={len(queries)} sparse_tried={tried}")
    return queries

def evaluate_systems(queries, recs, by_cm, tfidf, system_names):
    per_query = []
    for qi, q in enumerate(queries):
        systems, info = rank_treatments(q, recs, q.anchor_study)
        if "tfidf" in system_names:
            systems["tfidf"] = tfidf.rank(q, recs, q.anchor_study, info,
                                          entry_pool_factory(q, recs, q.anchor_study, info))
        row = {"qi": qi, "stratum": q.stratum, "truth": q.truth,
               "answerable": info["answerable"],
               "n_applicable": len(info["applicable"]),
               "n_lures": len(info["lures"]),
               "n_tier1_records": info["n_tier1_records"],
               "n_broad_pass": info["n_broad_pass"],
               "completeness": q.completeness}
        for name in system_names:
            top = systems[name][:5]
            row[name+"_top5"] = [e["cm"] for e in top]
            row[name+"_svr5"] = (statistics.mean(e["tier_rep"] == 3 for e in top)
                                 if top else None)
            row[name+"_lure5"] = (statistics.mean(e["cm"] in info["lures"] for e in top)
                                  if top else None)
            row[name+"_exact_recall5"] = (
                len(set(e["cm"] for e in top) & info["applicable"])
                / min(5, len(info["applicable"]))) if info["applicable"] else None
            row[name+"_hit5"] = q.truth in [e["cm"] for e in top]
            # trade-off recall components
            denom = numer = 0
            for e in top:
                has_gt, flagged = tradeoff_status(q, e["cm"], by_cm, q.anchor_study)
                if has_gt:
                    denom += 1
                    if name == "v2" and flagged: numer += 1
            row[name+"_tradeoff_denom"] = denom
            row[name+"_tradeoff_numer"] = numer
            if name == "v2":
                top1 = top[0] if top else None
                conf_in = None
                if top1:
                    conf_in = {"tier": top1["tier_best"],
                               "k_exact_studies": top1["k_exact_studies"],
                               "pool": top1["pool"]}
                row["v2_confidence"] = confidence(q, conf_in)
                row["v2_top1_tier"] = top1["tier_best"] if top1 else None
                p = top1["pool"] if top1 else {}
                row["v2_risk_scope"] = bool((top1 is None or top1["tier_best"] == 3)
                                            or not info["answerable"])
                row["v2_risk_nonrep"] = bool(p.get("mu") is None
                                             or (p["cmf_pooled"] < 1 and p["pi_lo"] <= 1 <= p["pi_hi"]))
        per_query.append(row)
        if (qi+1) % 200 == 0: print(" evaluated", qi+1)
    return per_query

def agg_exp2(per_query):
    out = {}
    for stratum in ["all","complete","incomplete","sparse"]:
        rows = per_query if stratum == "all" else [r for r in per_query if r["stratum"] == stratum]
        out[stratum] = {"n": len(rows),
                        "answerable_frac": statistics.mean(r["answerable"] for r in rows),
                        "median_applicable": statistics.median(r["n_applicable"] for r in rows),
                        "systems": {}}
        for name in SYSTEMS2:
            unans = [r for r in rows if not r["answerable"]]
            if name == "v2":
                false_accept = (statistics.mean(r["v2_confidence"] >= 0.50 for r in unans)
                                if unans else None)
            else:
                false_accept = 1.0 if unans else None
            denom = sum(r[name+"_tradeoff_denom"] for r in rows)
            out[stratum]["systems"][name] = {
                "svr@5": statistics.mean(r[name+"_svr5"] for r in rows),
                "lure@5": statistics.mean(r[name+"_lure5"] for r in rows),
                "exact_recall@5": statistics.mean(
                    r[name+"_exact_recall5"] for r in rows if r[name+"_exact_recall5"] is not None),
                "anchor_hit@5": statistics.mean(r[name+"_hit5"] for r in rows),
                "false_accept_unanswerable": false_accept,
                "n_unanswerable": len(unans),
                "tradeoff_recall@5": (sum(r[name+"_tradeoff_numer"] for r in rows)/denom
                                      if denom else None),
                "tradeoff_denom_slots": denom}
    out["v2_abstention_rate_t0.50"] = statistics.mean(
        r["v2_confidence"] < 0.50 for r in per_query)
    return out

# ---------- Exp3 ----------
def exp3(per_query, recs):
    rows = sorted(per_query, key=lambda r: -r["v2_confidence"])
    n = len(rows); curves = {}
    for risk in ["v2_risk_scope","v2_risk_nonrep"]:
        # grouped by distinct confidence threshold (ties admitted together)
        pts = [(0.0, None)]; cum = 0; i = 0
        while i < n:
            j = i
            while j < n and rows[j]["v2_confidence"] == rows[i]["v2_confidence"]:
                cum += rows[j][risk]; j += 1
            pts.append((j/n, cum/j)); i = j
        aurc = sum((pts[i][0]-pts[i-1][0])*(pts[i][1]+pts[i-1][1])/2
                   for i in range(2, len(pts))) + pts[1][0]*pts[1][1]
        curves[risk] = {"aurc": aurc,
                        "risk_at_coverage_0.5": min((y for x,y in pts[1:] if x >= 0.5), default=None),
                        "risk_at_coverage_0.8": min((y for x,y in pts[1:] if x >= 0.8), default=None),
                        "risk_full_coverage": pts[-1][1],
                        "curve_sampled": pts}
    # uncalibrated rules as single points
    rules = {}
    for name, abstain in [("broad_pass_lt5", lambda r: r["n_broad_pass"] < 5),
                          ("tier1_records_lt5", lambda r: r["n_tier1_records"] < 5)]:
        acc = [r for r in per_query if not abstain(r)]
        rules[name] = {"coverage": len(acc)/n,
                       "risk_scope": statistics.mean(r["v2_risk_scope"] for r in acc) if acc else None,
                       "risk_nonrep": statistics.mean(r["v2_risk_nonrep"] for r in acc) if acc else None}
    # coverage at risk_scope <= 0.05
    cov_at = 0.0; cum = 0; i = 0
    while i < n:
        j = i
        while j < n and rows[j]["v2_confidence"] == rows[i]["v2_confidence"]:
            cum += rows[j]["v2_risk_scope"]; j += 1
        if cum/j <= 0.05: cov_at = j/n
        i = j
    # epistemic vs null, temporal
    def classify(p):
        k = p["k_studies"]
        if k <= 2 or p.get("mu") is None: return "thin"
        if k >= 4 and p["ci_lo"] <= 1 <= p["ci_hi"] and p["ci_log_width"] < 0.40: return "null"
        if k >= 4 and p["ci_hi"] < 1: return "benefit"
        if k >= 4 and p["ci_lo"] > 1: return "harm"
        return "indeterminate"
    bank_by, test_by = defaultdict(list), defaultdict(list)
    for r in recs:
        if r.cmf is None or not (0 < r.cmf <= 10): continue
        (bank_by if r.year <= 2019 else test_by)[scope_key(r)].append(r)
    confusion = Counter(); pairs = []
    for key, test_recs in test_by.items():
        bank = [r for r in bank_by.get(key, []) if r.y is not None]
        test = [r for r in test_recs if r.y is not None]
        if len(set(r.study for r in bank)) < 2 or len(set(r.study for r in test)) < 2: continue
        bl, tl = classify(pool(bank)), classify(pool(test))
        confusion[(bl, tl)] += 1; pairs.append((bl, tl))
    subset = [(b,t) for b,t in pairs if b in ("thin","null") and t in ("thin","null")]
    epistemic = {"n_units": len(pairs),
                 "confusion_bank_to_test": {f"{b}->{t}": c for (b,t),c in sorted(confusion.items())},
                 "thin_vs_null_n": len(subset),
                 "thin_vs_null_accuracy": (statistics.mean(b == t for b,t in subset)
                                           if subset else None)}
    return {"curves": curves, "uncalibrated_rules": rules,
            "coverage_at_risk_scope_le_0.05": cov_at, "epistemic_vs_null": epistemic}

# ---------- Exp4 ----------
def rbo(a, b, p=0.9):
    # finite-list RBO (Webber et al.), extrapolated residual
    total, overlap = 0.0, 0
    depth = max(len(a), len(b))
    for d in range(1, depth+1):
        overlap = len(set(a[:d]) & set(b[:d]))
        total += (p**(d-1)) * (overlap/d)
    return (1-p)*total + (p**depth)*(overlap/depth if depth else 1.0)

def exp4(queries, per_query, recs):
    rng = random.Random(SEED+4)
    complete = [(q, r) for q, r in zip(queries, per_query) if q.stratum == "complete"]
    crash_vocab = sorted(set(t for r in recs if not r.crash_broad for t in r.crash))
    sev_vocab = [frozenset(s) for s in
                 [("k",),("k","a"),("k","a","b","c"),("o",),("a","b","c")]]
    out = {}
    for p in [0.10, 0.20, 0.30]:
        jac, rbos, abst, svrs = [], [], [], []
        for q, clean in complete:
            _, clean_info = rank_treatments(q, recs, q.anchor_study)
            anchor = recs[q.anchor_idx]
            crash = q.crash; sev_ov = None; inter_ov = None; blank = []
            if rng.random() < p:
                crash = frozenset({rng.choice([c for c in crash_vocab if c not in q.crash])})
            if rng.random() < p:
                sev_ov = rng.choice([s for s in sev_vocab if s != q.sev])
            if rng.random() < p:
                inter_ov = "no" if q.inter == "yes" else "yes"
            if rng.random() < p:
                blank = [rng.choice(["road","area","traffic"])]
            qn = Query(anchor, "noisy", blank=tuple(blank),
                       sev_override=sev_ov, crash_override=crash,
                       inter_override=inter_ov)
            if sev_ov is None and not q.sev_broad:
                qn.sev, qn.sev_broad = q.sev, False
            systems, info = rank_treatments(qn, recs, qn.anchor_study)
            top = systems["v2"][:5]; top_cms = [e["cm"] for e in top]
            clean_top = clean["v2_top5"]
            jac.append(len(set(top_cms)&set(clean_top))/len(set(top_cms)|set(clean_top)))
            rbos.append(rbo(clean_top, top_cms))
            top1 = top[0] if top else None
            conf = confidence(qn, {"tier": top1["tier_best"],
                                   "k_exact_studies": top1["k_exact_studies"],
                                   "pool": top1["pool"]} if top1 else None)
            abst.append(conf < 0.50)
            # SVR judged against the CLEAN diagnosis scope (review H4)
            svrs.append(statistics.mean(clean_info["best_tier"][e["cm"]] == 3
                                        for e in top) if top else 0)
        out[f"p{p:.2f}"] = {"n": len(complete), "jaccard@5": statistics.mean(jac),
                            "rbo": statistics.mean(rbos),
                            "abstention_rate": statistics.mean(abst),
                            "svr@5": statistics.mean(svrs)}
        print("exp4", p, out[f"p{p:.2f}"])
    out["clean_abstention_rate"] = statistics.mean(
        r["v2_confidence"] < 0.50 for _, r in complete)
    out["clean_svr@5"] = statistics.mean(r["v2_svr5"] for _, r in complete)
    return out

# ---------- Exp6 ----------
def exp6(recs, by_cm):
    studies_of = defaultdict(set)
    for r in recs: studies_of[r.cm].add(r.study)
    eligible = [r for r in recs if not r.crash_broad and r.crash_raw != "other"
                and len(studies_of[r.cm]) >= 2]
    rng = random.Random(SEED)
    anchors = rng.sample(eligible, 1000)
    elig_counts = Counter(r.cm for r in eligible)
    total_elig = len(eligible)
    counts_sorted = sorted(len(by_cm[cm]) for cm in elig_counts)
    quartiles = [counts_sorted[int(f*len(counts_sorted))] for f in (0.25,0.5,0.75)]
    def quartile(cm):
        c = len(by_cm[cm])
        return sum(c > q for q in quartiles)  # 0..3
    systems6 = ["v2","pilot_v1","context_count","context_only"]
    per = []
    for a in anchors:
        q = Query(a, "recovery")
        systems, info = rank_treatments(q, recs, a.study)
        row = {"truth": a.cm, "propensity": elig_counts[a.cm]/total_elig,
               "quartile": quartile(a.cm), "truth_record_count": len(by_cm[a.cm])}
        for name in systems6:
            top10 = systems[name][:10]; cms = [e["cm"] for e in top10]
            full = info["full_orders"][name]
            rank = full.index(a.cm)+1 if a.cm in full else None
            row[name+"_rank10"] = rank
            top5 = top10[:5]
            row[name+"_tier1_share5"] = statistics.mean(e["tier_best"] == 1 for e in top5)
            widths = [e["pool"]["pi_log_width"] for e in top5 if e["pool"].get("mu") is not None]
            row[name+"_pi_width5"] = statistics.mean(widths) if widths else None
            avail = [e for e in top5 if e["pool"].get("mu") is not None]
            row[name+"_pi_cross1_share5"] = (statistics.mean(
                1.0 if e["pool"]["pi_lo"] <= 1 <= e["pool"]["pi_hi"] else 0.0
                for e in avail) if avail else None)
            row[name+"_pi_missing_share5"] = 1 - len(avail)/len(top5) if top5 else None
            stars = [e["pool"]["max_stars"] for e in top5 if e["pool"]["max_stars"] is not None]
            row[name+"_max_stars5"] = statistics.mean(stars) if stars else None
            denom = numer = 0
            for e in top5:
                has_gt, flagged = tradeoff_status(q, e["cm"], by_cm, a.study)
                if has_gt:
                    denom += 1
                    if name == "v2" and flagged: numer += 1
            row[name+"_td_denom"] = denom; row[name+"_td_numer"] = numer
        per.append(row)
    out = {"n_queries": len(per), "n_eligible_records": total_elig,
           "quartile_cutpoints_record_count": quartiles, "systems": {}}
    for name in systems6:
        def hit(k, rows=per):
            return statistics.mean(r[name+"_rank10"] is not None and r[name+"_rank10"] <= k
                                   for r in rows)
        by_truth = defaultdict(list)
        for r in per: by_truth[r["truth"]].append(r)
        macro5 = statistics.mean(
            statistics.mean(x[name+"_rank10"] is not None and x[name+"_rank10"] <= 5 for x in v)
            for v in by_truth.values())
        num = sum((1.0/r["propensity"]) for r in per
                  if r[name+"_rank10"] is not None and r[name+"_rank10"] <= 5)
        den = sum(1.0/r["propensity"] for r in per)
        denom = sum(r[name+"_td_denom"] for r in per)
        out["systems"][name] = {
            "hit@1": hit(1), "hit@5": hit(5), "hit@10": hit(10),
            "mrr_full": statistics.mean(
                1.0/r[name+"_rank10"] if r[name+"_rank10"] else 0 for r in per),
            "macro_hit@5": macro5, "ips_hajek_hit@5": num/den,
            "hit@5_by_quartile": {str(qi): hit(5, [r for r in per if r["quartile"] == qi])
                                  for qi in range(4)},
            "n_by_quartile": {str(qi): sum(r["quartile"] == qi for r in per) for qi in range(4)},
            "axis2": {
                "tier1_share@5": statistics.mean(r[name+"_tier1_share5"] for r in per),
                "mean_pi_log_width@5": statistics.mean(
                    r[name+"_pi_width5"] for r in per if r[name+"_pi_width5"] is not None),
                "pi_cross1_share@5_among_available": statistics.mean(
                    r[name+"_pi_cross1_share5"] for r in per if r[name+"_pi_cross1_share5"] is not None),
                "pi_missing_share@5": statistics.mean(r[name+"_pi_missing_share5"] for r in per),
                "mean_max_stars@5": statistics.mean(
                    r[name+"_max_stars5"] for r in per if r[name+"_max_stars5"] is not None),
                "tradeoff_disclosure": (sum(r[name+"_td_numer"] for r in per)/denom
                                        if denom else None),
                "tradeoff_denom_slots": denom}}
    with open(os.path.join(HERE,"results","exp6_per_query.csv"),"w",newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(per[0].keys())); w.writeheader(); w.writerows(per)
    return out

def main():
    rows, recs, by_cm = load()
    tfidf = Tfidf(recs)
    queries = build_queries(recs)
    per_query = evaluate_systems(queries, recs, by_cm, tfidf, SYSTEMS2)
    with open(os.path.join(HERE,"results","exp2_per_query.csv"),"w",newline="") as f:
        flat = [{k: (json.dumps(v) if isinstance(v, list) else v) for k, v in r.items()}
                for r in per_query]
        w = csv.DictWriter(f, fieldnames=list(flat[0].keys())); w.writeheader(); w.writerows(flat)
    result = {"exp2": agg_exp2(per_query)}
    print(json.dumps(result["exp2"]["all"], indent=2))
    result["exp3"] = exp3(per_query, recs)
    print("exp3", json.dumps(result["exp3"], indent=2)[:2000])
    result["exp4"] = exp4(queries, per_query, recs)
    result["exp6"] = exp6(recs, by_cm)
    print("exp6", json.dumps(result["exp6"], indent=2))
    with open(os.path.join(HERE,"results","exp2346.json"),"w") as f:
        json.dump(result, f, indent=2)

if __name__ == "__main__":
    main()
