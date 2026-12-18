#!/usr/bin/env python3
"""Core record model, applicability tiering, study-aggregated random-effects
pooling, reference selector and comparator selectors.

Adapted from the research code for "Safe to Exclude, Not Yet Safe to Rank"
(M-TRAIL, University of Maryland, College Park, working draft, 2026).
No Clearinghouse records are bundled. Pass a CSV path explicitly or set
the CMF_CSV environment variable (see DATA_RIGHTS.md).
"""
import csv, math, os, re
from collections import defaultdict, Counter

SEED = 20261217
def default_data_path():
    """CSV path from $CMF_CSV, else ./data/cmfclearinghouse.csv (user-supplied)."""
    return os.environ.get("CMF_CSV") or os.path.join(os.getcwd(), "data", "cmfclearinghouse.csv")
UNK = {"", "\\n", "not specified", "not specified.", "n/a", "none",
       "no crash severity values chosen."}
BROAD_TOKENS = UNK | {"all"}

def norm(s): return (s or "").strip().lower()
def tokens(s): return frozenset(t.strip() for t in norm(s).split(",") if t.strip())
def sev_letters(s): return frozenset(re.findall(r"\b([kabco])\b", norm(s)))
def area_set(s):
    t = norm(s); out = set()
    if "suburban" in t: out.add("suburban")
    if "rural" in t: out.add("rural")
    if "urban" in t.replace("suburban", ""): out.add("urban")
    return frozenset(out)
def fnum(s):
    try:
        v = float(s); return v if math.isfinite(v) else None
    except (TypeError, ValueError): return None

class Rec:
    __slots__ = ("idx","crfid","cm","study","crash","crash_broad","sev","sev_broad",
                 "road","road_broad","area","area_broad","inter","traffic","itype",
                 "cmf","se","se_source","stars_raw","stars","year","evidence","crash_raw","crash_is_all",
                 "y","v","text")
    def __init__(self, idx, r):
        self.idx = idx
        self.crfid = (r.get("crfid") or "").strip()
        self.cm = (r.get("cmName") or "").strip()
        self.study = (r.get("studyid") or "").strip()
        ct = norm((r.get("crashType") or ""))
        self.crash_raw = ct; self.crash_is_all = ct == "all"
        self.crash = tokens((r.get("crashType") or "")) - BROAD_TOKENS
        self.crash_broad = ct == "all" or ct in UNK or not self.crash
        sv = norm((r.get("crashSeverityKABCO") or ""))
        self.sev_broad = sv == "all" or sv in UNK
        self.sev = frozenset() if self.sev_broad else sev_letters((r.get("crashSeverityKABCO") or ""))
        rw = norm((r.get("roadwayType") or ""))
        self.road = frozenset(t.replace("principle arterial", "principal arterial")
                              for t in tokens((r.get("roadwayType") or "")) - BROAD_TOKENS)
        self.road_broad = rw == "all" or rw in UNK or not self.road
        ar = norm((r.get("areaType") or ""))
        self.area_broad = ar == "all" or ar in UNK
        self.area = area_set((r.get("areaType") or ""))
        self.inter = norm((r.get("intersectionRelated") or ""))
        tc = norm((r.get("trafficControl") or ""))
        self.traffic = None if tc in UNK or tc == "all" else tc
        it = norm((r.get("intersecType") or ""))
        self.itype = None if it in UNK or it == "all" else it
        self.cmf = fnum((r.get("accModFactor") or ""))
        se_adj, se_un = fnum((r.get("adjStanErrorAmf") or "")), fnum((r.get("unAdjStanErrorAmf") or ""))
        if se_adj is not None and se_adj > 0:
            self.se, self.se_source = se_adj, "adjusted"
        elif se_un is not None and se_un > 0:
            self.se, self.se_source = se_un, "unadjusted"
        else:
            self.se, self.se_source = None, None
        self.stars_raw = fnum((r.get("qualRating") or "")) or 0.0
        self.stars = self.stars_raw if self.stars_raw > 0 else None
        y = fnum((r.get("pubYear") or "")); self.year = int(y) if y else None
        # pilot v1 evidence score, exact replication (incl. benefit term)
        ev = 1.5 * max(-1.0, min(1.0, self.stars_raw / 5.0))
        if self.se is not None:
            ev += 1.0 / (1.0 + 2 * 1.96 * self.se)
            if self.cmf is not None:
                if self.cmf + 1.96 * self.se < 1.0: ev += 0.75
                elif self.cmf - 1.96 * self.se > 1.0: ev -= 0.75
        if self.cmf is not None:
            ev += 0.5 * max(-0.5, min(0.8, 1.0 - self.cmf))
        self.evidence = ev
        if self.cmf is not None and 0 < self.cmf <= 10 and self.se is not None:
            self.y = math.log(self.cmf); self.v = (self.se / self.cmf) ** 2
        else:
            self.y = self.v = None
        self.text = " ".join([(r.get("cmName") or ""), (r.get("cmDesc") or ""), (r.get("crashType") or ""),
                              (r.get("crashSeverityKABCO") or ""), (r.get("roadwayType") or ""), (r.get("areaType") or ""),
                              (r.get("trafficControl") or ""), (r.get("priorCondition") or "")])

def load(path=None):
    path = path or default_data_path()
    with open(path, encoding="utf-8", errors="replace", newline="") as fh:
        rows = list(csv.DictReader(fh))
    return load_rows(rows)

def load_rows(rows):
    """Build records and the treatment index from a list of row dictionaries."""
    recs = [Rec(i, r) for i, r in enumerate(rows)]
    by_cm = defaultdict(list)
    for r in recs: by_cm[r.cm].append(r)
    return rows, recs, by_cm

class Query:
    __slots__ = ("crash","sev","sev_broad","inter","road","area","traffic","itype",
                 "completeness","anchor_idx","anchor_study","truth","stratum")
    def __init__(self, rec, stratum="complete", blank=(), sev_override=None,
                 crash_override=None, inter_override=None):
        self.crash = crash_override if crash_override is not None else rec.crash
        if sev_override is not None:
            self.sev, self.sev_broad = sev_override, False
        elif "sev" in blank:
            self.sev, self.sev_broad = frozenset(), True
        else:
            self.sev, self.sev_broad = rec.sev, rec.sev_broad
        self.inter = inter_override if inter_override is not None else rec.inter
        self.road = frozenset() if "road" in blank else rec.road
        self.area = frozenset() if "area" in blank else rec.area
        self.traffic = None if "traffic" in blank else rec.traffic
        self.itype = rec.itype
        specified = [bool(self.crash), not self.sev_broad, self.inter in ("yes","no"),
                     bool(self.road), bool(self.area), self.traffic is not None]
        self.completeness = sum(specified) / 6.0
        self.anchor_idx, self.anchor_study, self.truth = rec.idx, rec.study, rec.cm
        self.stratum = stratum

def tier_of(q, c):
    """Applicability tier: 1 exact, 2 broadened (flagged), 3 rejected."""
    if q.crash and not c.crash_broad and not (q.crash & c.crash): return 3
    if not q.sev_broad and not c.sev_broad and not (q.sev & c.sev): return 3
    if q.inter in ("yes","no") and c.inter in ("yes","no") and q.inter != c.inter: return 3
    if q.road and not c.road_broad and not (q.road & c.road): return 3
    if q.area and not c.area_broad and not (q.area & c.area): return 3
    if q.traffic is not None and c.traffic is not None and q.traffic != c.traffic: return 3
    crash_exact = bool(q.crash) and not c.crash_broad and bool(q.crash & c.crash)
    sev_exact = q.sev_broad or (not c.sev_broad and bool(q.sev & c.sev))
    inter_match = q.inter in ("yes","no") and q.inter == c.inter
    if crash_exact and sev_exact and inter_match: return 1
    return 2

def pool_records(recs):
    """Record-level DerSimonian-Laird random-effects pooling on ln CMF.

    Retained for sensitivity analysis; primary pooling is study-aggregated
    (see pool / pool_study_agg). Returns dict (with mu=None if unpoolable).
    """
    pts = [r for r in recs if r.y is not None]
    stars = [r.stars for r in recs if r.stars is not None]
    base = {"n_records": len(recs), "n_poolable": len(pts),
            "k_studies": len(set(r.study for r in pts)),
            "mean_stars": (sum(stars)/len(stars) if stars else None),
            "max_stars": (max(stars) if stars else None),
            "se_sources": dict(Counter(r.se_source for r in pts))}
    if not pts:
        base.update({"mu": None}); return base
    ys = [r.y for r in pts]; vs = [r.v for r in pts]
    w = [1.0/v for v in vs]; sw = sum(w)
    mu_fe = sum(wi*yi for wi, yi in zip(w, ys)) / sw
    k = len(pts)
    if k > 1:
        Q = sum(wi*(yi-mu_fe)**2 for wi, yi in zip(w, ys))
        C = sw - sum(wi*wi for wi in w)/sw
        tau2 = max(0.0, (Q-(k-1))/C) if C > 0 else 0.0
        I2 = max(0.0, (Q-(k-1))/Q*100.0) if Q > 0 else 0.0
    else:
        Q, tau2, I2 = 0.0, 0.0, 0.0
    ws = [1.0/(v+tau2) for v in vs]; sws = sum(ws)
    mu = sum(wi*yi for wi, yi in zip(ws, ys)) / sws
    se_mu = math.sqrt(1.0/sws)
    pi_half = 1.96*math.sqrt(tau2 + se_mu**2)
    base.update({"mu": mu, "cmf_pooled": math.exp(mu), "se_mu": se_mu,
                 "tau2": tau2, "I2": I2, "Q": Q,
                 "ci_lo": math.exp(mu-1.96*se_mu), "ci_hi": math.exp(mu+1.96*se_mu),
                 "pi_lo": math.exp(mu-pi_half), "pi_hi": math.exp(mu+pi_half),
                 "pi_log_width": 2*pi_half, "ci_log_width": 2*1.96*se_mu,
                 "mu_fe": mu_fe, "se_fe": math.sqrt(1.0/sw)})
    return base

def pool_study_agg(recs):
    """Primary pooling: fixed-effect combine within study first, then
    DerSimonian-Laird random effects across studies (avoids treating repeated
    records of one study as independent). Same return shape as pool_records().
    """
    by_study = defaultdict(list)
    for r in recs:
        if r.y is not None: by_study[r.study].append(r)
    stars = [r.stars for r in recs if r.stars is not None]
    base = {"n_records": len(recs), "n_poolable": sum(len(v) for v in by_study.values()),
            "k_studies": len(by_study),
            "mean_stars": (sum(stars)/len(stars) if stars else None),
            "max_stars": (max(stars) if stars else None),
            "se_sources": dict(Counter(r.se_source for v in by_study.values() for r in v))}
    if not by_study:
        base.update({"mu": None}); return base
    ys, vs = [], []
    for study, rs in by_study.items():
        w = [1.0/r.v for r in rs]; sw = sum(w)
        ys.append(sum(wi*r.y for wi, r in zip(w, rs))/sw); vs.append(1.0/sw)
    w = [1.0/v for v in vs]; sw = sum(w)
    mu_fe = sum(wi*yi for wi, yi in zip(w, ys))/sw; k = len(ys)
    if k > 1:
        Q = sum(wi*(yi-mu_fe)**2 for wi, yi in zip(w, ys))
        C = sw - sum(wi*wi for wi in w)/sw
        tau2 = max(0.0, (Q-(k-1))/C) if C > 0 else 0.0
        I2 = max(0.0, (Q-(k-1))/Q*100.0) if Q > 0 else 0.0
    else:
        Q, tau2, I2 = 0.0, 0.0, 0.0
    ws = [1.0/(v+tau2) for v in vs]; sws = sum(ws)
    mu = sum(wi*yi for wi, yi in zip(ws, ys))/sws
    se_mu = math.sqrt(1.0/sws); pi_half = 1.96*math.sqrt(tau2+se_mu**2)
    base.update({"mu": mu, "cmf_pooled": math.exp(mu), "se_mu": se_mu,
                 "tau2": tau2, "I2": I2, "Q": Q,
                 "ci_lo": math.exp(mu-1.96*se_mu), "ci_hi": math.exp(mu+1.96*se_mu),
                 "pi_lo": math.exp(mu-pi_half), "pi_hi": math.exp(mu+pi_half),
                 "pi_log_width": 2*pi_half, "ci_log_width": 2*1.96*se_mu,
                 "mu_fe": mu_fe, "se_fe": math.sqrt(1.0/sw)})
    return base

# Primary pooling aggregates repeated records within each study before
# pooling across studies; record-level pooling is retained as pool_records.
pool = pool_study_agg

def confidence(q, top):
    """Fixed confidence score. top: dict with tier, k_exact_studies, pool."""
    if top is None: return 0.0
    tier_term = {1: 1.0, 2: 0.4}.get(top["tier"], 0.0)
    p = top.get("pool") or {}
    pi_term = math.exp(-p["pi_log_width"]) if p.get("mu") is not None else 0.0
    # I2 is undefined with fewer than two studies: neutral 0.5 fallback
    # (contributes 0.05 of the 0.10 heterogeneity weight).
    i2_term = ((1 - p["I2"]/100.0) if p.get("k_studies", 0) >= 2 else 0.5) \
        if p.get("mu") is not None else 0.5
    return (0.35*tier_term + 0.25*min(1.0, top.get("k_exact_studies",0)/4.0)
            + 0.20*pi_term + 0.10*i2_term + 0.10*q.completeness)

def overlap_coeff(q, c):
    if not q or not c: return 0.0
    return len(q & c) / min(len(q), len(c))

def context_score(q, c):
    """Pilot v1 context score (query may have blanked fields -> broad)."""
    s = 0.0
    s += 3.0 * (0.4 if c.crash_broad else overlap_coeff(q.crash, c.crash))
    s += 2.0 * (0.4 if (q.sev_broad or c.sev_broad) else overlap_coeff(q.sev, c.sev))
    s += 1.5 * (1.0 if q.inter == c.inter else 0.0)
    s += 1.0 * (0.4 if (not q.road or c.road_broad) else overlap_coeff(q.road, c.road))
    s += 1.0 * (0.4 if (not q.area or c.area_broad) else overlap_coeff(q.area, c.area))
    s += 1.0 * (0.3 if (q.traffic is None or c.traffic is None)
                else (1.0 if q.traffic == c.traffic else 0.0))
    s += 0.5 * (0.3 if (q.itype is None or c.itype is None)
                else (1.0 if q.itype == c.itype else 0.0))
    return s

def passes_pilot_filter(q, c):
    if not c.crash_broad and not (q.crash & c.crash): return False
    if q.inter != c.inter: return False
    return True

def rank_treatments(q, recs, exclude_study, v2_variant="registered"):
    """One pass over records; returns dict system -> ranked list of dicts
    (treatment, tier_best, tier_rep, pool) plus query-level label info.
    Systems: v2, pilot_v1, context_count, context_only, lowest_cmf,
    highest_star, numetric."""
    tiers = [0]*len(recs)
    best_tier_recs = {}          # cm -> [tier, [recs in best tier]]
    tier1_treatments = set(); n_tier1_records = 0; n_broad_pass = 0
    pilot_best, ctx_best, counts = {}, {}, Counter()
    min_cmf, max_star = {}, {}   # cm -> (key..., rec)
    numetric = {}                # cm -> min cmf among boolean-pass records
    numetric_broad = {}
    lure_info = {}               # cm -> [min_cmf, max_stars]
    for c in recs:
        if c.study == exclude_study:
            tiers[c.idx] = 0; continue
        t = tier_of(q, c); tiers[c.idx] = t
        li = lure_info.setdefault(c.cm, [None, None])
        if c.cmf is not None and c.cmf > 0 and (li[0] is None or c.cmf < li[0]): li[0] = c.cmf
        if c.stars is not None and (li[1] is None or c.stars > li[1]): li[1] = c.stars
        bt = best_tier_recs.get(c.cm)
        if bt is None or t < bt[0]: best_tier_recs[c.cm] = [t, [c]]
        elif t == bt[0]: bt[1].append(c)
        if t == 1:
            tier1_treatments.add(c.cm); n_tier1_records += 1
        if passes_pilot_filter(q, c):
            n_broad_pass += 1; counts[c.cm] += 1
            ctx = context_score(q, c)
            if c.cm not in ctx_best or ctx > ctx_best[c.cm][0]: ctx_best[c.cm] = (ctx, c)
            full = ctx + c.evidence
            if c.cm not in pilot_best or full > pilot_best[c.cm][0]: pilot_best[c.cm] = (full, c)
        if c.cmf is not None and c.cmf > 0:
            if c.cm not in min_cmf or c.cmf < min_cmf[c.cm][0]: min_cmf[c.cm] = (c.cmf, c)
        if c.stars is not None:
            key = (c.stars, -(c.cmf if c.cmf is not None else 9e9))
            if c.cm not in max_star or key > max_star[c.cm][0]: max_star[c.cm] = (key, c)
        # Numetric-style boolean: exact crash + inter + sev overlap-or-broad
        if (not c.crash_broad and (q.crash & c.crash) and c.inter == q.inter
                and (q.sev_broad or c.sev_broad or (q.sev & c.sev))
                and c.cmf is not None and c.cmf > 0):
            if c.cm not in numetric or c.cmf < numetric[c.cm][0]: numetric[c.cm] = (c.cmf, c)
        if (c.crash_is_all and c.inter == q.inter
                and (q.sev_broad or c.sev_broad or (q.sev & c.sev))
                and c.cmf is not None and c.cmf > 0):
            if c.cm not in numetric_broad or c.cmf < numetric_broad[c.cm][0]:
                numetric_broad[c.cm] = (c.cmf, c)

    pools = {}
    def get_pool(cm):
        if cm not in pools:
            t, rs = best_tier_recs[cm]
            pools[cm] = pool(rs)
        return pools[cm]
    def entry(cm, tier_rep):
        t, rs = best_tier_recs[cm]
        return {"cm": cm, "tier_best": t, "tier_rep": tier_rep,
                "k_exact_studies": len(set(r.study for r in rs)) if t == 1 else 0,
                "pool": get_pool(cm)}
    systems = {}
    # v2 lexicographic
    def v2_key(cm):
        t, rs = best_tier_recs[cm]; p = get_pool(cm)
        poolable = p.get("mu") is not None
        k2_first = 0
        if "k2_first" in v2_variant:
            k2_first = 0 if p["k_studies"] >= 2 else 1
        return (t, k2_first, 0 if poolable else 1,
                p["pi_log_width"] if poolable else 9e9,
                p["I2"] if poolable else 9e9,
                -(p["mean_stars"] or 0), cm)
    v2_order = sorted([cm for cm in best_tier_recs if best_tier_recs[cm][0] < 3],
                      key=v2_key)
    systems["v2"] = [entry(cm, best_tier_recs[cm][0]) for cm in v2_order[:10]]
    full_orders = {"v2": v2_order}
    # pilot v1 / context variants
    for name, best, use_count in [("pilot_v1", pilot_best, True),
                                  ("context_count", ctx_best, True),
                                  ("context_only", ctx_best, False)]:
        scored = {cm: v[0] + (0.15*math.log1p(counts[cm]) if use_count else 0)
                  for cm, v in best.items()}
        full = sorted(scored, key=lambda cm: (-scored[cm], cm))
        full_orders[name] = full
        systems[name] = [entry(cm, tiers[best[cm][1].idx]) for cm in full[:10]]
    full = sorted(min_cmf, key=lambda cm: (min_cmf[cm][0], cm))
    full_orders["lowest_cmf"] = full
    systems["lowest_cmf"] = [entry(cm, tiers[min_cmf[cm][1].idx]) for cm in full[:10]]
    full = sorted(max_star, key=lambda cm: (-max_star[cm][0][0], max_star[cm][1].cmf or 9e9, cm))
    full_orders["highest_star"] = full
    systems["highest_star"] = [entry(cm, tiers[max_star[cm][1].idx]) for cm in full[:10]]
    num = dict(numetric)
    if len(num) < 5:
        for cm, v in numetric_broad.items():
            if cm not in num: num[cm] = v
    full = sorted(num, key=lambda cm: (num[cm][0], cm))
    full_orders["numetric"] = full
    systems["numetric"] = [entry(cm, tiers[num[cm][1].idx]) for cm in full[:10]]

    applicable = tier1_treatments
    lures = set()
    for cm, (mc, ms) in lure_info.items():
        if best_tier_recs[cm][0] == 3 and ((mc is not None and mc < 0.70)
                                           or (ms is not None and ms >= 4)):
            lures.add(cm)
    info = {"tiers": tiers, "applicable": applicable, "lures": lures,
            "best_tier": {cm: v[0] for cm, v in best_tier_recs.items()},
            "n_tier1_records": n_tier1_records, "n_broad_pass": n_broad_pass,
            "answerable": len(applicable) >= 1, "full_orders": full_orders}
    return systems, info

def tradeoff_status(q, cm, by_cm, exclude_study):
    """Return (has_adverse_gt, flagged_by_join) for non-target crash types.

    Ground truth requires CMF > 1.05, >= 3 stars, and matching intersection
    status; the join flag requires a log-scale 95% CI strictly above 1.
    """
    has_gt = False; flagged = False
    for c in by_cm[cm]:
        if c.study == exclude_study or c.cmf is None: continue
        # Broad or missing crash types cannot establish a non-target effect.
        if not q.crash or c.crash_broad or not c.crash or not q.crash.isdisjoint(c.crash):
            continue
        # Adverse flag requires the log-scale 95% CI to lie entirely above 1.
        if (c.cmf > 1.0 and c.se is not None
                and math.log(c.cmf) - 1.96*c.se/c.cmf > 0):
            flagged = True
        if (c.cmf > 1.05 and c.stars is not None and c.stars >= 3
                and c.inter == q.inter):
            has_gt = True
    return has_gt, flagged
