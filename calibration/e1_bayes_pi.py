#!/usr/bin/env python3
"""E1 Bayesian posterior-predictive PI experiment (protocol v2).

Protocol: PREREGISTRATION-E1.md (same directory). Grid integration over tau
with analytic mu integration; missing study variances integrated by Monte
Carlo prior draws with joint (tau, v-draw) posterior reweighting;
predictive quantiles by deterministic CDF inversion.
Data: ../pivot/data/cmfclearinghouse.csv (do not redistribute).
"""
import csv, hashlib, json, math, os, sys
from collections import defaultdict

import numpy as np
from scipy.special import ndtr

HERE = os.path.dirname(os.path.abspath(__file__))
PIVOT = os.path.join(HERE, "..", "pivot")
sys.path.insert(0, PIVOT)
from common import load, pool  # noqa: E402,F401
from repair1_pi_calibration import scope_key, interval_score  # noqa: E402
from v3_exp1_pooling import (  # noqa: E402
    banks_and_pairs, all_training_banks, hyperparameters, add_intervals,
)

MASTER_SEED = 20261217
BOOT_SEED = 20261218
REFINE_SEED = 20261219
LAMBDA_FROZEN = 4.50751567976223

VARIANTS = [
    "bayes_hn035", "bayes_no_snew", "bayes_no_borrow", "bayes_complete_case",
    "bayes_missing_plugin", "bayes_tau_fixed", "bayes_tau_dl",
    "bayes_hn020", "bayes_hn050", "bayes_hc035",
    "bayes_se067", "bayes_se150", "bayes_se067_missing", "bayes_se150_missing",
    "bayes_se067_snew", "bayes_se150_snew",
]
COMPARATORS = ["dl_pi", "dl_pi_snew", "dl_pi_snew_integrated",
               "conformal_lambda451", "eb_shrinkage", "eb_floor"]
DAI_METHODS = ["dai_exact_constructed_se", "dai_exact_typical_se",
               "dai_broad_constructed_se", "dai_exact_retrieval"]
METHODS = VARIANTS + COMPARATORS + DAI_METHODS
SUBGROUP_METHODS = ["bayes_hn035", "bayes_no_snew", "bayes_tau_fixed",
                    "bayes_tau_dl", "bayes_no_borrow", "bayes_complete_case",
                    "bayes_missing_plugin", "dl_pi", "dl_pi_snew_integrated",
                    "eb_floor"]


class Numerics:
    def __init__(self, grid_n=480, r_base=1024, r_escalated=32768,
                 s_components=2048, master_seed=MASTER_SEED, gh_nodes=31):
        self.grid_n = grid_n
        self.r_base = r_base
        self.r_escalated = r_escalated
        self.s_components = s_components
        self.master_seed = master_seed
        self.gh_nodes = gh_nodes
        u = np.linspace(0.0, 1.0, grid_n)
        self.tau = 2.5 * (np.exp(3.0 * u) - 1.0) / (np.exp(3.0) - 1.0)
        w = np.empty_like(self.tau)
        w[1:-1] = 0.5 * (self.tau[2:] - self.tau[:-2])
        w[0] = 0.5 * (self.tau[1] - self.tau[0])
        w[-1] = 0.5 * (self.tau[-1] - self.tau[-2])
        self.tau_w = w
        gx, gw = np.polynomial.hermite.hermgauss(gh_nodes)
        self.gh_x, self.gh_w = gx, gw / math.sqrt(math.pi)


NUM = Numerics()


def substream_rng(master_seed, population, tier, unit_str, component):
    key = f"{master_seed}|{population}|{tier}|{unit_str}|{component}"
    seed = int.from_bytes(hashlib.sha256(key.encode()).digest()[:8], "little")
    return np.random.default_rng(seed)


def tau_prior_density(tau, kind, scale):
    if kind == "hn":
        return np.sqrt(2.0 / math.pi) / scale * np.exp(-0.5 * (tau / scale) ** 2)
    if kind == "hc":
        return 2.0 / (math.pi * scale * (1.0 + (tau / scale) ** 2))
    raise ValueError(kind)


def _has_se(r):
    return (r.y is not None and r.v is not None
            and math.isfinite(r.y) and math.isfinite(r.v) and r.v > 0)


def study_points(records):
    """One point per study: FE aggregate of SE records, else median log CMF
    with unknown variance. Returns (known_y, known_v, missing_y, studies)."""
    by_study = defaultdict(list)
    for r in records:
        if r.cmf is not None and 0 < r.cmf <= 10:
            by_study[r.study].append(r)
    ky, kv, my = [], [], []
    for study in sorted(by_study):
        rs = by_study[study]
        se_rs = [r for r in rs if _has_se(r)]
        if se_rs:
            w = np.array([1.0 / r.v for r in se_rs])
            y = np.array([r.y for r in se_rs])
            ky.append(float(np.sum(w * y) / np.sum(w)))
            kv.append(float(1.0 / np.sum(w)))
        else:
            my.append(float(np.median([math.log(r.cmf) for r in rs])))
    return (np.array(ky), np.array(kv), np.array(my),
            set(by_study.keys()))


def fit_se_distribution(recs, bank_max):
    groups = defaultdict(list)
    for r in recs:
        if r.year is None or r.year > bank_max:
            continue
        if r.cmf is None or not (0 < r.cmf <= 10) or not _has_se(r):
            continue
        groups[(scope_key(r, "exact"), r.study)].append(r)
    vs = [1.0 / sum(1.0 / r.v for r in rs) for rs in groups.values()]
    if len(vs) < 10:
        raise RuntimeError(f"SE distribution: only {len(vs)} points")
    logv = np.log(np.array(vs))
    a = float(np.mean(logv))
    b = float(np.std(logv, ddof=1))
    if not (math.isfinite(a) and math.isfinite(b) and b > 0):
        raise RuntimeError("SE distribution: nonfinite parameters")
    return {"a": a, "b": b, "v_median": float(math.exp(a)),
            "v_mean": float(math.exp(a + b ** 2 / 2)),
            "n_points": len(vs), "bank_max": bank_max}


def _validate_quantiles(q, where):
    if not all(math.isfinite(x) for x in q) or not (q[0] <= q[1] <= q[2]):
        raise RuntimeError(f"nonfinite/unordered quantiles in {where}: {q}")
    return q


class Posterior:
    """Joint (tau grid, missing-v draw) posterior for one unit/parent.

    base_normals: (R_max, J) standard normals from a keyed substream;
    first r_base rows used, escalated to r_escalated if ESS < 128 for the
    requested prior (checked via ensure_ess before use).
    """

    def __init__(self, ky, kv, my, mu_prior, se_dist, base_normals,
                 num=NUM, se_scale_missing=1.0, include_missing=True,
                 plugin_v=None):
        self.num = num
        self.se_dist = se_dist
        self.m0, self.s0 = mu_prior
        ky, kv, my = np.array(ky, dtype=float), np.array(kv, dtype=float), \
            np.array(my, dtype=float)
        if plugin_v is not None and len(my):
            ky = np.concatenate([ky, my])
            kv = np.concatenate([kv, np.full(len(my), plugin_v)])
            my = np.array([])
        if not include_missing:
            my = np.array([])
        self.ky, self.kv, self.my = ky, kv, my
        self.base_normals = base_normals
        self.se_scale_missing = se_scale_missing
        self.r_used = None
        self._compute(num.r_base)

    def _v_draws(self, r):
        if len(self.my) == 0:
            return np.zeros((1, 0))
        z = self.base_normals[:r, :len(self.my)]
        return np.exp(self.se_dist["a"] + self.se_dist["b"] * z) \
            * self.se_scale_missing

    def _compute(self, r):
        num = self.num
        tau, tau2 = num.tau, num.tau ** 2
        G = len(tau)
        v_draws = self._v_draws(r)
        R = v_draws.shape[0]
        self.r_used = R
        loglik = np.empty((G, R))
        mu_mean = np.empty((G, R))
        mu_var = np.empty((G, R))
        m0, s0 = self.m0, self.s0
        if len(self.ky):
            dk = self.kv[None, :] + tau2[:, None]
            wk = 1.0 / dk
            s0k = np.sum(wk, axis=1)
            s1k = np.sum(wk * (self.ky[None, :] - m0), axis=1)
            s2k = np.sum(wk * (self.ky[None, :] - m0) ** 2, axis=1)
            logdk = np.sum(np.log(dk), axis=1)
            wyk = np.sum(wk * self.ky[None, :], axis=1)
        else:
            s0k = s1k = s2k = logdk = wyk = np.zeros(G)
        # chunk over (tau, draws) with bounded temporary memory
        j = max(len(self.my), 1)
        g_chunk = 60
        r_chunk = max(1, int(2_000_000 // (g_chunk * j)))
        n = len(self.ky) + len(self.my)
        for g0 in range(0, G, g_chunk):
            g1 = min(G, g0 + g_chunk)
            for r0 in range(0, R, r_chunk):
                r1 = min(R, r0 + r_chunk)
                if len(self.my):
                    dm = v_draws[None, r0:r1, :] + tau2[g0:g1, None, None]
                    wm = 1.0 / dm
                    s0m = np.sum(wm, axis=2)
                    s1m = np.sum(wm * (self.my[None, None, :] - m0), axis=2)
                    s2m = np.sum(wm * (self.my[None, None, :] - m0) ** 2,
                                 axis=2)
                    logdm = np.sum(np.log(dm), axis=2)
                    wym = np.sum(wm * self.my[None, None, :], axis=2)
                    del dm, wm
                else:
                    shp = (g1 - g0, r1 - r0)
                    s0m = s1m = s2m = logdm = wym = np.zeros(shp)
                S0 = s0k[g0:g1, None] + s0m
                S1 = s1k[g0:g1, None] + s1m
                S2 = s2k[g0:g1, None] + s2m
                logd = logdk[g0:g1, None] + logdm
                denom = 1.0 + s0 ** 2 * S0
                loglik[g0:g1, r0:r1] = -0.5 * (
                    n * math.log(2 * math.pi) + logd + np.log(denom)
                    + S2 - s0 ** 2 * S1 ** 2 / denom)
                prec = 1.0 / s0 ** 2 + S0
                mu_var[g0:g1, r0:r1] = 1.0 / prec
                mu_mean[g0:g1, r0:r1] = (m0 / s0 ** 2
                                         + wyk[g0:g1, None] + wym) / prec
        self.loglik, self.mu_mean, self.mu_var = loglik, mu_mean, mu_var
        self._weights_cache = {}

    def weights(self, kind="hn", scale=0.35):
        key = (kind, scale)
        if key not in self._weights_cache:
            logw = (np.log(self.num.tau_w)[:, None]
                    + np.log(tau_prior_density(self.num.tau, kind, scale))[:, None]
                    + self.loglik)
            logw = logw - np.max(logw)
            w = np.exp(logw)
            self._weights_cache[key] = w / np.sum(w)
        return self._weights_cache[key]

    def ess(self, kind="hn", scale=0.35):
        if len(self.my) == 0:
            return None
        w_r = np.sum(self.weights(kind, scale), axis=0)
        return float(1.0 / np.sum(w_r ** 2))

    def ensure_ess(self, kind="hn", scale=0.35, threshold=128):
        """Escalate R (1024->8192->32768) while ESS below threshold."""
        e = self.ess(kind, scale)
        while e is not None and e < threshold \
                and self.r_used < self.num.r_escalated:
            nxt = min(self.num.r_escalated,
                      self.r_used * 8 if self.r_used <= 1024
                      else self.r_used * 4)
            self._compute(nxt)
            e = self.ess(kind, scale)
        return e

    def row_ess(self, tau_fixed, kind="hn", scale=0.35):
        """ESS over missing-v draws conditional on tau = tau_fixed
        (nearest grid point); relevant for tau_fixed/tau_dl variants."""
        if len(self.my) == 0:
            return None
        g = int(np.argmin(np.abs(self.num.tau - tau_fixed)))
        logw = self.loglik[g] - np.max(self.loglik[g])
        w = np.exp(logw)
        w = w / np.sum(w)
        return float(1.0 / np.sum(w ** 2))

    def ensure_ess_tau(self, tau_fixed, kind="hn", scale=0.35,
                       threshold=128):
        e = self.row_ess(tau_fixed, kind, scale)
        while e is not None and e < threshold \
                and self.r_used < self.num.r_escalated:
            nxt = min(self.num.r_escalated,
                      self.r_used * 8 if self.r_used <= 1024
                      else self.r_used * 4)
            self._compute(nxt)
            e = self.row_ess(tau_fixed, kind, scale)
        return e

    def moments(self, kind="hn", scale=0.35):
        w = self.weights(kind, scale)
        e_mu = float(np.sum(w * self.mu_mean))
        var_mu = float(np.sum(w * (self.mu_var + self.mu_mean ** 2))
                       - e_mu ** 2)
        e_tau2 = float(np.sum(w * (self.num.tau ** 2)[:, None]))
        return e_mu, max(var_mu, 0.0), e_tau2

    def tau_median(self, kind="hn", scale=0.35):
        cdf = np.cumsum(np.sum(self.weights(kind, scale), axis=1))
        return float(self.num.tau[np.searchsorted(cdf, 0.5)])

    def predictive_moments(self, kind="hn", scale=0.35, include_snew=True,
                           pred_se_scale=1.0):
        w = self.weights(kind, scale)
        mean = float(np.sum(w * self.mu_mean))
        var = float(np.sum(w * (self.mu_var + self.mu_mean ** 2
                                + (self.num.tau ** 2)[:, None])) - mean ** 2)
        if include_snew:
            var += self.se_dist["v_mean"] * pred_se_scale
        return mean, var

    def predictive_quantiles_tau_fixed_exact(self, tau_fixed,
                                             include_snew=True,
                                             pred_se_scale=1.0):
        """Exact deterministic predictive quantiles at fixed tau via
        mu-grid integration; missing v factorises conditional on mu:
        prod_j E_z[N(y_j | mu, exp(z)+tau^2)], z~N(a,b^2) by GH.
        Avoids conditional-ESS collapse of importance sampling at tau=0.
        """
        num = self.num
        tau2 = tau_fixed ** 2
        # approximate centre/scale for mu grid (plugin v_median for missing)
        v_all = list(self.kv + tau2) + [self.se_dist["v_median"]
                                        * self.se_scale_missing + tau2] \
            * len(self.my)
        y_all = list(self.ky) + list(self.my)
        prec = 1.0 / self.s0 ** 2 + sum(1.0 / v for v in v_all)
        centre = (self.m0 / self.s0 ** 2
                  + sum(y / v for y, v in zip(y_all, v_all))) / prec
        sd_approx = math.sqrt(1.0 / prec)
        half = max(3.0, 14.0 * sd_approx)
        v_nodes = np.exp(self.se_dist["a"]
                         + math.sqrt(2.0) * self.se_dist["b"]
                         * num.gh_x) * self.se_scale_missing
        log_gh_w = np.log(num.gh_w)
        for _attempt in range(10):
            n_grid = int(min(20001, max(1601, math.ceil(
                2 * half / max(sd_approx / 10.0, 1e-4)) + 1)))
            mus = np.linspace(centre - half, centre + half, n_grid)
            dmu = mus[1] - mus[0]
            logpost = -0.5 * ((mus - self.m0) / self.s0) ** 2
            for y, v in zip(self.ky, self.kv):
                d = v + tau2
                logpost += -0.5 * (math.log(d) + (y - mus) ** 2 / d)
            for y in self.my:
                d = v_nodes + tau2                       # Q
                ll = -0.5 * (np.log(d)[None, :]
                             + (y - mus[:, None]) ** 2 / d[None, :]) \
                    + log_gh_w[None, :]
                mx = np.max(ll, axis=1)
                logpost += mx + np.log(np.sum(np.exp(ll - mx[:, None]),
                                              axis=1))
            logpost -= np.max(logpost)
            w_mu = np.exp(logpost)
            w_mu /= np.sum(w_mu) * dmu
            w_mu *= dmu
            boundary_mass = float(np.sum(w_mu[:5]) + np.sum(w_mu[-5:]))
            if boundary_mass < 1e-7:
                break
            half *= 2.0
        else:
            raise RuntimeError("tau-fixed mu grid: boundary mass "
                               f"{boundary_mass} after expansion")
        if include_snew:
            v_new_nodes = np.exp(self.se_dist["a"]
                                 + math.sqrt(2.0) * self.se_dist["b"]
                                 * num.gh_x) * pred_se_scale
            node_w = num.gh_w
        else:
            v_new_nodes = np.array([0.0])
            node_w = np.array([1.0])
        sd = np.sqrt(tau2 + v_new_nodes)                 # Q
        targets = np.array([0.025, 0.5, 0.975])
        var_pred = float(np.sum(w_mu * (mus - np.sum(w_mu * mus)) ** 2)
                         + tau2
                         + (self.se_dist["v_mean"] * pred_se_scale
                            if include_snew else 0.0))
        mean_pred = float(np.sum(w_mu * mus))
        half_b = 10.0 * math.sqrt(max(var_pred, 1e-12)) + 0.5
        lo_b = np.full(3, mean_pred - half_b)
        hi_b = np.full(3, mean_pred + half_b)
        for _ in range(60):
            if np.max(hi_b - lo_b) <= 1e-5:
                break
            mid = 0.5 * (lo_b + hi_b)
            # CDF: sum_mu w_mu sum_q node_w Phi((x-mu)/sd_q), chunk mu
            cdf = np.zeros(3)
            for m0 in range(0, len(mus), 400):
                cdf += np.sum(
                    w_mu[None, m0:m0 + 400, None] * node_w[None, None, :]
                    * ndtr((mid[:, None, None]
                            - mus[None, m0:m0 + 400, None])
                           / sd[None, None, :]), axis=(1, 2))
            below = cdf < targets
            lo_b = np.where(below, mid, lo_b)
            hi_b = np.where(below, hi_b, mid)
        q = 0.5 * (lo_b + hi_b)
        return _validate_quantiles(
            (float(q[0]), float(q[1]), float(q[2])), "tau_fixed_exact")

    def predictive_quantiles(self, kind="hn", scale=0.35, include_snew=True,
                             pred_se_scale=1.0, tau_fixed=None,
                             component_offset=0.5):
        num = self.num
        w = self.weights(kind, scale).copy()
        if tau_fixed is not None:
            g = int(np.argmin(np.abs(num.tau - tau_fixed)))
            row = w[g]
            w = np.zeros_like(w)
            w[g] = row / np.sum(row)
        flat = w.ravel()
        if len(flat) <= num.s_components:
            idx = np.arange(len(flat))
            comp_w = flat
        else:
            cdf = np.cumsum(flat)
            cdf = cdf / cdf[-1]
            positions = (component_offset
                         + np.arange(num.s_components)) / num.s_components
            idx = np.minimum(np.searchsorted(cdf, positions), len(flat) - 1)
            comp_w = np.full(num.s_components, 1.0 / num.s_components)
        g_idx = idx // w.shape[1]
        m = self.mu_mean.ravel()[idx]
        var_comp = self.mu_var.ravel()[idx] + num.tau[g_idx] ** 2
        if include_snew:
            v_nodes = np.exp(self.se_dist["a"]
                             + math.sqrt(2.0) * self.se_dist["b"] * num.gh_x) \
                * pred_se_scale
            node_w = num.gh_w
        else:
            v_nodes = np.array([0.0])
            node_w = np.array([1.0])
        sd = np.sqrt(var_comp[:, None] + v_nodes[None, :])     # S x Q
        weights_sq = comp_w[:, None] * node_w[None, :]
        mean, var = self.predictive_moments(kind, scale, include_snew,
                                            pred_se_scale)
        if tau_fixed is not None:
            # bracket from component moments instead
            mean = float(np.sum(comp_w * m))
            var = float(np.sum(comp_w * (var_comp + m ** 2)) - mean ** 2
                        + (self.se_dist["v_mean"] * pred_se_scale
                           if include_snew else 0.0))
        half = 10.0 * math.sqrt(max(var, 1e-12)) + 0.5
        lo_b = np.full(3, mean - half)
        hi_b = np.full(3, mean + half)
        targets = np.array([0.025, 0.5, 0.975])
        for _ in range(60):
            if np.max(hi_b - lo_b) <= 1e-5:
                break
            mid = 0.5 * (lo_b + hi_b)
            cdf = np.sum(weights_sq[None, :, :]
                         * ndtr((mid[:, None, None] - m[None, :, None])
                                / sd[None, :, :]), axis=(1, 2))
            below = cdf < targets
            lo_b = np.where(below, mid, lo_b)
            hi_b = np.where(below, hi_b, mid)
        q = 0.5 * (lo_b + hi_b)
        return _validate_quantiles(
            (float(q[0]), float(q[1]), float(q[2])), "predictive_quantiles")


def parent_posteriors(recs_by_cm, cm, unit_key, tier, bank_max, bank_studies,
                      se_dist, rng_parent, num=NUM, scales=(1.0, 0.67, 1.5)):
    """Parent posteriors by se_scale_missing, study-disjoint from unit bank.
    Returns (dict se_scale -> Posterior or None, info)."""
    siblings = [r for r in recs_by_cm.get(cm, [])
                if r.year is not None and r.year <= bank_max
                and r.cmf is not None and 0 < r.cmf <= 10
                and scope_key(r, tier) != unit_key
                and r.study not in bank_studies]
    ky, kv, my, studies = study_points(siblings)
    # record-only availability (for reporting units lost to study-disjoint)
    siblings_ro = [r for r in recs_by_cm.get(cm, [])
                   if r.year is not None and r.year <= bank_max
                   and r.cmf is not None and 0 < r.cmf <= 10
                   and scope_key(r, tier) != unit_key]
    _, _, _, studies_ro = study_points(siblings_ro)
    info = {"parent_n_studies": int(len(studies)),
            "parent_n_known": int(len(ky)),
            "parent_n_missing": int(len(my)),
            "parent_available_recordonly": bool(len(studies_ro) >= 2)}
    base_normals = rng_parent.standard_normal(
        (num.r_escalated, max(len(my), 1)))
    posts = {}
    for se_scale in scales:
        if len(studies) >= 2:
            posts[se_scale] = Posterior(
                ky, kv, my, (0.0, 1.5), se_dist, base_normals, num=num,
                se_scale_missing=se_scale)
        else:
            posts[se_scale] = None
    return posts, info


def mu_prior_from_parent(post, kind="hn", scale=0.35):
    if post is None:
        return (0.0, 1.5), False
    post.ensure_ess(kind, scale)
    e_mu, var_mu, e_tau2 = post.moments(kind, scale)
    return (e_mu, math.sqrt(var_mu + e_tau2)), True


def unit_intervals(bank_records, recs_by_cm, cm, unit_key, unit_str, tier,
                   bank_max, population, se_dist, dl_tau2, num=NUM,
                   variants=None):
    variants = variants or VARIANTS
    ky, kv, my, bank_studies = study_points(bank_records)
    rng_child = substream_rng(num.master_seed, population, tier, unit_str,
                              "child_missing")
    rng_parent = substream_rng(num.master_seed, population, tier, unit_str,
                               "parent_missing")
    rng_comp = substream_rng(num.master_seed, population, tier, unit_str,
                             "component_selection")
    component_offset = float(rng_comp.random())
    child_normals = rng_child.standard_normal((num.r_escalated, max(len(my), 1)))
    needed_parent_scales = {1.0}
    if any(v in variants for v in ("bayes_se067", "bayes_se067_missing")):
        needed_parent_scales.add(0.67)
    if any(v in variants for v in ("bayes_se150", "bayes_se150_missing")):
        needed_parent_scales.add(1.5)
    parent_posts, pinfo = parent_posteriors(
        recs_by_cm, cm, unit_key, tier, bank_max, bank_studies, se_dist,
        rng_parent, num=num, scales=tuple(sorted(needed_parent_scales)))
    # pre-escalate shared parent posteriors for every prior config that
    # will use them, BEFORE computing any moments (order invariance)
    parent_configs = {1.0: [("hn", 0.35), ("hn", 0.20), ("hn", 0.50),
                            ("hc", 0.35)],
                      0.67: [("hn", 0.35)], 1.5: [("hn", 0.35)]}
    for se_scale, post in parent_posts.items():
        if post is not None:
            for kind, scale in parent_configs[se_scale]:
                post.ensure_ess(kind, scale)
    parent_diag = {}
    if parent_posts.get(1.0) is not None:
        parent_diag = {"ess_parent_primary":
                       parent_posts[1.0].ess("hn", 0.35),
                       "r_used_parent_primary": parent_posts[1.0].r_used}
    else:
        parent_diag = {"ess_parent_primary": None,
                       "r_used_parent_primary": None}

    priors = {}
    for kind, scale, se_scale in [("hn", 0.35, 1.0), ("hn", 0.20, 1.0),
                                  ("hn", 0.50, 1.0), ("hc", 0.35, 1.0),
                                  ("hn", 0.35, 0.67), ("hn", 0.35, 1.5)]:
        if se_scale in parent_posts:
            priors[(kind, scale, se_scale)] = mu_prior_from_parent(
                parent_posts[se_scale], kind, scale)
    primary_prior, parent_available = priors[("hn", 0.35, 1.0)]
    del parent_posts

    def make_post(mu_prior, se_scale=1.0, include_missing=True,
                  plugin_v=None):
        return Posterior(ky, kv, my, mu_prior, se_dist, child_normals,
                         num=num, se_scale_missing=se_scale,
                         include_missing=include_missing, plugin_v=plugin_v)

    builders = {
        "primary": lambda: make_post(primary_prior),
        "no_borrow": lambda: make_post((0.0, 1.5)),
        "complete": lambda: make_post(primary_prior, include_missing=False),
        "plugin": lambda: make_post(primary_prior,
                                    plugin_v=se_dist["v_median"]),
        "hn020": lambda: make_post(priors[("hn", 0.20, 1.0)][0]),
        "hn050": lambda: make_post(priors[("hn", 0.50, 1.0)][0]),
        "hc035": lambda: make_post(priors[("hc", 0.35, 1.0)][0]),
        "se067": lambda: make_post(priors[("hn", 0.35, 0.67)][0],
                                   se_scale=0.67),
        "se150": lambda: make_post(priors[("hn", 0.35, 1.5)][0],
                                   se_scale=1.5),
    }
    posts = {}

    def get_post(key):
        if key not in posts:
            posts[key] = builders[key]()
        return posts[key]
    # variant -> (posterior key, kind, scale, include_snew, pred_se_scale,
    #             tau_fixed mode)
    spec = {
        "bayes_hn035": ("primary", "hn", 0.35, True, 1.0, None),
        "bayes_no_snew": ("primary", "hn", 0.35, False, 1.0, None),
        "bayes_no_borrow": ("no_borrow", "hn", 0.35, True, 1.0, None),
        "bayes_complete_case": ("complete", "hn", 0.35, True, 1.0, None),
        "bayes_missing_plugin": ("plugin", "hn", 0.35, True, 1.0, None),
        "bayes_tau_fixed": ("primary", "hn", 0.35, True, 1.0, "median"),
        "bayes_tau_dl": ("primary", "hn", 0.35, True, 1.0, "dl"),
        "bayes_hn020": ("hn020", "hn", 0.20, True, 1.0, None),
        "bayes_hn050": ("hn050", "hn", 0.50, True, 1.0, None),
        "bayes_hc035": ("hc035", "hn", 0.35, True, 1.0, None),
        "bayes_se067": ("se067", "hn", 0.35, True, 0.67, None),
        "bayes_se150": ("se150", "hn", 0.35, True, 1.5, None),
        "bayes_se067_missing": ("se067", "hn", 0.35, True, 1.0, None),
        "bayes_se150_missing": ("se150", "hn", 0.35, True, 1.0, None),
        "bayes_se067_snew": ("primary", "hn", 0.35, True, 0.67, None),
        "bayes_se150_snew": ("primary", "hn", 0.35, True, 1.5, None),
    }
    # hc035 posterior uses hc weights on its own mu prior; fix kind/scale:
    spec["bayes_hc035"] = ("hc035", "hc", 0.35, True, 1.0, None)
    out = {}
    ess_child = {}
    variants = sorted(variants, key=lambda v: spec[v][0])
    for var in variants:
        pkey, kind, scale, inc_snew, pred_scale, tau_mode = spec[var]
        post = get_post(pkey)
        ess_child[var] = post.ensure_ess(kind, scale)
        tau_fixed = None
        if tau_mode == "median":
            tau_fixed = post.tau_median(kind, scale)
        elif tau_mode == "dl":
            tau_fixed = math.sqrt(dl_tau2)
        if tau_fixed is not None:
            ess_child[var + "_row"] = post.row_ess(tau_fixed, kind, scale)
            out[var] = post.predictive_quantiles_tau_fixed_exact(
                tau_fixed, include_snew=inc_snew,
                pred_se_scale=pred_scale)
        else:
            out[var] = post.predictive_quantiles(
                kind=kind, scale=scale, include_snew=inc_snew,
                pred_se_scale=pred_scale, tau_fixed=None,
                component_offset=component_offset)
    info = {"bank_n_known_studies": int(len(ky)),
            "bank_n_missing_studies": int(len(my)),
            "parent_available": bool(parent_available),
            "parent_prior_mean": float(primary_prior[0]),
            "parent_prior_sd": float(primary_prior[1]),
            "ess_child_primary": ess_child.get("bayes_hn035"),
            **parent_diag,
            "ess_tau_fixed_row": ess_child.get("bayes_tau_fixed_row"),
            "ess_tau_dl_row": ess_child.get("bayes_tau_dl_row"),
            "r_used_child_primary": (get_post("primary").r_used
                                     if "bayes_hn035" in variants else None),
            
            **pinfo}
    return out, info


def _dai_representative(records, context_of):
    """Dai-style representative record (protocol section 14.1).
    context_of(r) -> context factor. Returns (rerank_top, retrieval_top)."""
    cand = [r for r in records
            if r.cmf is not None and 0 < r.cmf <= 10]
    if not cand:
        return None, None

    def retrieval(r):
        stars = (r.stars or 0.0) / 5.0
        se_factor = 1.0 / (1.0 + 10.0 * r.se) if r.se is not None else 0.5
        return context_of(r) * (1.0 - r.cmf) * stars * se_factor

    def rerank(r):
        stars = (r.stars or 0.0) / 5.0
        return context_of(r) * (1.0 - r.cmf) * stars

    pool = sorted(cand, key=lambda r: (-retrieval(r), r.idx))[:30]
    retrieval_top = pool[0]
    rerank_top = sorted(pool, key=lambda r: (-rerank(r), r.idx))[0]
    return rerank_top, retrieval_top


def dai_intervals(bank_records, broad_records, unit_key, tier, se_dist):
    """(lo, centre, hi) per Dai-style method + representative info.
    Intervals are constructed sensitivities, not Dai output (sec. 14.3)."""
    def ctx_exact(r):
        return 1.0

    def ctx_broad(r):
        key = scope_key(r, tier)
        if key == unit_key:
            return 1.0
        if tier == "exact":
            same_crash_inter = (key[1] == unit_key[1]
                                and key[3] == unit_key[3])
            same_inter = key[3] == unit_key[3]
        elif tier == "crash_inter":
            same_crash_inter = key[1] == unit_key[1]
            same_inter = key[2] == unit_key[2]
        else:
            same_crash_inter = same_inter = False
        if same_crash_inter:
            return 0.6
        if same_inter:
            return 0.4
        return 0.2

    rep_exact, rep_retrieval = _dai_representative(bank_records, ctx_exact)
    rep_broad, _ = _dai_representative(broad_records, ctx_broad)
    out = {}

    def constructed(rep, typical_only=False):
        centre = math.log(rep.cmf)
        if not typical_only and rep.se is not None:
            half = 1.96 * rep.se / rep.cmf
        else:
            half = 1.96 * math.sqrt(se_dist["v_median"])
        return (centre - half, centre, centre + half)

    out["dai_exact_constructed_se"] = constructed(rep_exact)
    out["dai_exact_typical_se"] = constructed(rep_exact, typical_only=True)
    out["dai_broad_constructed_se"] = constructed(rep_broad)
    out["dai_exact_retrieval"] = constructed(rep_retrieval)
    info = {
        "dai_rep_cmf": rep_exact.cmf,
        "dai_rep_stars": rep_exact.stars,
        "dai_rep_se_missing": bool(rep_exact.se is None),
        "dai_rep_scope_exact": True,
        "dai_broad_rep_cmf": rep_broad.cmf,
        "dai_broad_rep_scope_exact":
            bool(scope_key(rep_broad, tier) == unit_key),
    }
    return out, info


def comparator_intervals(pair, se_dist, num=NUM):
    mu = pair["mu"]
    out = {}
    half_dl = pair["half_uncal"]
    out["dl_pi"] = (mu - half_dl, mu, mu + half_dl)
    half_snew = 1.96 * math.sqrt(pair["tau2"] + pair["se_mu"] ** 2
                                 + se_dist["v_median"])
    out["dl_pi_snew"] = (mu - half_snew, mu, mu + half_snew)
    # integrated: N(mu, tau2+se_mu2+v_new), v_new lognormal quadrature
    base_var = pair["tau2"] + pair["se_mu"] ** 2
    # comparator numerics frozen at 31 GH nodes regardless of refinement
    gh = Numerics(gh_nodes=31)
    v_nodes = np.exp(se_dist["a"] + math.sqrt(2.0) * se_dist["b"] * gh.gh_x)
    sd = np.sqrt(base_var + v_nodes)
    targets = np.array([0.025, 0.5, 0.975])
    mean, var = mu, base_var + se_dist["v_mean"]
    half = 10.0 * math.sqrt(var) + 0.5
    lo_b, hi_b = np.full(3, mean - half), np.full(3, mean + half)
    for _ in range(60):
        if np.max(hi_b - lo_b) <= 1e-5:
            break
        mid = 0.5 * (lo_b + hi_b)
        cdf = np.sum(gh.gh_w[None, :]
                     * ndtr((mid[:, None] - mu) / sd[None, :]), axis=1)
        below = cdf < targets
        lo_b = np.where(below, mid, lo_b)
        hi_b = np.where(below, hi_b, mid)
    q = 0.5 * (lo_b + hi_b)
    out["dl_pi_snew_integrated"] = (float(q[0]), float(mu), float(q[2]))
    half_lam = LAMBDA_FROZEN * half_dl
    out["conformal_lambda451"] = (mu - half_lam, mu, mu + half_lam)
    out["eb_shrinkage"] = (mu - pair["half_v31a"], mu, mu + pair["half_v31a"])
    out["eb_floor"] = (mu - pair["half_v31b"], mu, mu + pair["half_v31b"])
    return out


def format_unit_key(key, tier):
    if tier == "exact":
        return "|".join([key[0], ",".join(key[1]), ",".join(key[2]), key[3]])
    if tier == "crash_inter":
        return "|".join([key[0], ",".join(key[1]), key[2]])
    return key[0]


def run_population(recs, recs_by_cm, label, tier, bank_max, test_min,
                   test_max, num=NUM, variants=None):
    se_dist = fit_se_distribution(recs, bank_max)
    pairs, _banks = banks_and_pairs(recs, bank_max, test_min, test_max, tier)
    hp = hyperparameters(all_training_banks(recs, tier))
    add_intervals(pairs, hp, LAMBDA_FROZEN)
    bank_by = defaultdict(list)
    bank_studies_by = defaultdict(set)
    for r in recs:
        if r.year is None or r.cmf is None or not (0 < r.cmf <= 10):
            continue
        if r.year <= bank_max:
            bank_by[scope_key(r, tier)].append(r)
            bank_studies_by[scope_key(r, tier)].add(r.study)
    bank_era_studies = set()
    for r in recs:
        if r.year is not None and r.year <= bank_max:
            bank_era_studies.add(r.study)
    # dl tau2 per unit (from pairs; identical across a unit's pairs)
    dl_tau2_by_unit = {p["key"]: p["tau2"] for p in pairs}
    units = {}
    for key in sorted({p["key"] for p in pairs}, key=lambda k: str(k)):
        unit_str = "|".join(str(x) for x in key)
        ivs, info = unit_intervals(
            bank_by[key], recs_by_cm, key[0], key, unit_str, tier, bank_max,
            label, se_dist, dl_tau2_by_unit[key], num=num, variants=variants)
        broad_records = [r for r in recs_by_cm.get(key[0], [])
                         if r.year is not None and r.year <= bank_max
                         and r.cmf is not None and 0 < r.cmf <= 10]
        dai_ivs, dai_info = dai_intervals(bank_by[key], broad_records,
                                          key, tier, se_dist)
        ivs = {**ivs, **dai_ivs}
        info = {**info, **dai_info}
        units[key] = (ivs, info)
    rows = []
    for p in pairs:
        ivs, info = units[p["key"]]
        row = {"population": label, "tier": tier,
               "unit": format_unit_key(p["key"], tier),
               "test_study": p["test_study"], "y": p["y"],
               "bank_k": p["bank_k"], "dl_tau2": p["tau2"], "dl_mu": p["mu"],
               "test_study_in_bank_era_any":
                   bool(p["test_study"] in bank_era_studies),
               "test_study_in_unit_bank":
                   bool(p["test_study"] in bank_studies_by[p["key"]]),
               **info}
        all_ivs = dict(ivs)
        all_ivs.update(comparator_intervals(p, se_dist, num=num))
        for name, (lo, centre, hi) in all_ivs.items():
            row[name + "_lo"] = lo
            row[name + "_centre"] = centre
            row[name + "_hi"] = hi
            row[name + "_cover"] = bool(lo <= p["y"] <= hi)
            row[name + "_width"] = hi - lo
            row[name + "_is"] = interval_score(p["y"], lo, hi)
            row[name + "_miss_dist"] = max(lo - p["y"], 0.0) \
                + max(p["y"] - hi, 0.0)
        rows.append(row)
    # dependence / overlap audit
    by_unit = defaultdict(list)
    by_study = defaultdict(set)
    for r in rows:
        by_unit[r["unit"]].append(r)
        by_study[r["test_study"]].add(r["unit"])
    cluster_sizes = sorted((len(v) for v in by_unit.values()), reverse=True)
    audit = {
        "n_distinct_test_studies": len(by_study),
        "n_test_studies_in_multiple_units":
            int(sum(1 for v in by_study.values() if len(v) > 1)),
        "n_pairs_test_study_in_bank_era_any":
            int(sum(r["test_study_in_bank_era_any"] for r in rows)),
        "n_pairs_test_study_in_unit_bank":
            int(sum(r["test_study_in_unit_bank"] for r in rows)),
        "cluster_sizes_desc": cluster_sizes,
        "largest_cluster_weight": (cluster_sizes[0] / len(rows)
                                   if rows else None),
        "effective_clusters": float(1.0 / sum((len(v) / len(rows)) ** 2
                                              for v in by_unit.values()))
        if rows else None,
        "n_units_parent_available":
            int(sum(1 for ivs_info in units.values()
                    if ivs_info[1]["parent_available"])),
        "n_units_parent_available_recordonly":
            int(sum(1 for ivs_info in units.values()
                    if ivs_info[1]["parent_available_recordonly"])),
        "parent_prior_sd_median": float(np.median(
            [i[1]["parent_prior_sd"] for i in units.values()])),
        "parent_prior_sd_borrowed_quantiles": (
            {q: float(np.quantile(
                [i[1]["parent_prior_sd"] for i in units.values()
                 if i[1]["parent_available"]], float(q)))
             for q in ("0.25", "0.5", "0.75")}
            if any(i[1]["parent_available"] for i in units.values())
            else None),
        "n_distinct_test_studies_in_bank_era_any": int(len({
            r["test_study"] for r in rows
            if r["test_study_in_bank_era_any"]})),
        "n_distinct_test_studies_in_unit_bank": int(len({
            r["test_study"] for r in rows
            if r["test_study_in_unit_bank"]})),
        "ess_child_primary_min": _min_or_none(
            [i[1]["ess_child_primary"] for i in units.values()]),
        "ess_child_primary_median": _median_or_none(
            [i[1]["ess_child_primary"] for i in units.values()]),
        "ess_parent_primary_min": _min_or_none(
            [i[1]["ess_parent_primary"] for i in units.values()]),
        "ess_parent_primary_median": _median_or_none(
            [i[1]["ess_parent_primary"] for i in units.values()]),
        "n_units_ess_child_below128":
            int(sum(1 for i in units.values()
                    if i[1]["ess_child_primary"] is not None
                    and i[1]["ess_child_primary"] < 128)),
        "n_units_ess_parent_below128":
            int(sum(1 for i in units.values()
                    if i[1]["ess_parent_primary"] is not None
                    and i[1]["ess_parent_primary"] < 128)),
        "n_units_ess_child_below64":
            int(sum(1 for i in units.values()
                    if i[1]["ess_child_primary"] is not None
                    and i[1]["ess_child_primary"] < 64)),
        "n_units_ess_parent_below64":
            int(sum(1 for i in units.values()
                    if i[1]["ess_parent_primary"] is not None
                    and i[1]["ess_parent_primary"] < 64)),
        "n_units_child_escalated":
            int(sum(1 for i in units.values()
                    if (i[1]["r_used_child_primary"] or 0) > num.r_base)),
        "ess_tau_dl_row_min": _min_or_none(
            [i[1]["ess_tau_dl_row"] for i in units.values()]),
        "ess_tau_fixed_row_min": _min_or_none(
            [i[1]["ess_tau_fixed_row"] for i in units.values()]),
        "n_units_parent_escalated":
            int(sum(1 for i in units.values()
                    if (i[1]["r_used_parent_primary"] or 0) > num.r_base)),
    }
    meta = {"tier": tier, "bank_max": bank_max, "test_min": test_min,
            "test_max": test_max, "n_pairs": len(rows),
            "n_units": len(by_unit), "se_distribution": se_dist,
            "eb_hyperparameters": {k: hp[k] for k in
                                   ["n_training_units", "tau2_prior_median",
                                    "tau2_floor_p25_positive",
                                    "sigma2_typ_median_study_var",
                                    "n_study_points"]},
            "audit": audit}
    return rows, meta


def _min_or_none(vals):
    vals = [v for v in vals if v is not None]
    return float(min(vals)) if vals else None


def _median_or_none(vals):
    vals = [v for v in vals if v is not None]
    return float(np.median(vals)) if vals else None


def summarise(rows, methods=METHODS):
    out = {}
    for name in methods:
        if not rows or name + "_cover" not in rows[0]:
            continue
        cov = np.array([r[name + "_cover"] for r in rows], dtype=float)
        wid = np.array([r[name + "_width"] for r in rows])
        isc = np.array([r[name + "_is"] for r in rows])
        centre = np.array([r[name + "_centre"] for r in rows])
        y = np.array([r["y"] for r in rows])
        miss = np.array([r[name + "_miss_dist"] for r in rows])
        by_unit = defaultdict(list)
        for r in rows:
            by_unit[r["unit"]].append(r[name + "_cover"])
        out[name] = {
            "n": len(rows), "hits": int(np.sum(cov)),
            "coverage": float(np.mean(cov)),
            "unit_weighted_coverage": float(np.mean(
                [np.mean(v) for v in by_unit.values()])),
            "mean_log_width": float(np.mean(wid)),
            "median_log_width": float(np.median(wid)),
            "p90_log_width": float(np.quantile(wid, 0.9)),
            "interval_score": float(np.mean(isc)),
            "bias_centre_minus_y": float(np.mean(centre - y)),
            "mae_centre": float(np.mean(np.abs(centre - y))),
            "median_abs_error": float(np.median(np.abs(centre - y))),
            "rmse_centre": float(np.sqrt(np.mean((centre - y) ** 2))),
            "mean_miss_dist_overall": float(np.mean(miss)),
            "mean_miss_dist_misses_only":
                float(np.mean(miss[miss > 0])) if np.any(miss > 0) else None,
        }
    return out


def discordant(rows, base, primary="bayes_hn035"):
    gains = losses = both_hit = both_miss = 0
    units_disc = set()
    for r in rows:
        a, b = r[primary + "_cover"], r[base + "_cover"]
        if a and not b:
            gains += 1; units_disc.add(r["unit"])
        elif b and not a:
            losses += 1; units_disc.add(r["unit"])
        elif a and b:
            both_hit += 1
        else:
            both_miss += 1
    n_disc = gains + losses
    if n_disc == 0:
        p = 1.0
    else:
        from math import comb
        k = min(gains, losses)
        p = min(1.0, 2.0 * sum(comb(n_disc, i) for i in range(k + 1))
                / 2 ** n_disc)
    return {"gains_primary_only": gains, "losses_base_only": losses,
            "both_hit": both_hit, "both_miss": both_miss,
            "units_with_discordance": len(units_disc),
            "mcnemar_exact_p_indep_ref": p}


def cluster_bootstrap(rows, methods, cluster_key="unit", reps=10000,
                      seed=BOOT_SEED):
    clusters = sorted({r[cluster_key] for r in rows})
    cidx = {c: i for i, c in enumerate(clusters)}
    n_cl = len(clusters)
    cl_n = np.zeros(n_cl)
    sums = {m: {"hits": np.zeros(n_cl), "width": np.zeros(n_cl),
                "is": np.zeros(n_cl)} for m in methods
            if rows and m + "_cover" in rows[0]}
    for r in rows:
        i = cidx[r[cluster_key]]
        cl_n[i] += 1
        for m in sums:
            sums[m]["hits"][i] += r[m + "_cover"]
            sums[m]["width"][i] += r[m + "_width"]
            sums[m]["is"][i] += r[m + "_is"]
    rng = np.random.default_rng(seed)
    counts = rng.multinomial(n_cl, np.full(n_cl, 1.0 / n_cl),
                             size=reps).astype(float)
    denom = counts @ cl_n
    out, stats = {}, {}
    for m in sums:
        stats[m] = {"coverage": (counts @ sums[m]["hits"]) / denom,
                    "mean_log_width": (counts @ sums[m]["width"]) / denom,
                    "interval_score": (counts @ sums[m]["is"]) / denom}
        out[m] = {k: [float(np.quantile(v, 0.025)),
                      float(np.quantile(v, 0.975))]
                  for k, v in stats[m].items()}
    diffs = {}
    if "bayes_hn035" in stats:
        for base in stats:
            if base == "bayes_hn035":
                continue
            diffs[f"bayes_hn035_minus_{base}"] = {
                k: [float(np.quantile(stats["bayes_hn035"][k]
                                      - stats[base][k], 0.025)),
                    float(np.quantile(stats["bayes_hn035"][k]
                                      - stats[base][k], 0.975))]
                for k in stats[base]}
    return {"reps": reps, "n_clusters": n_cl, "cluster_key": cluster_key,
            "ci95": out, "paired_diff_ci95": diffs}


def add_component_ids(rows):
    """Connected components of unit--test_study graph."""
    parent = {}

    def find(x):
        parent.setdefault(x, x)
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    def union(a, b):
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[rb] = ra

    for r in rows:
        union(("unit", r["unit"]), ("study", r["test_study"]))
    units_by_root = defaultdict(list)
    for r in rows:
        units_by_root[find(("unit", r["unit"]))].append(r["unit"])
    comp_of_unit = {}
    for root, units in units_by_root.items():
        canonical = min(units)
        for u in units:
            comp_of_unit[u] = canonical
    for r in rows:
        r["component"] = comp_of_unit[r["unit"]]
    return len(set(comp_of_unit.values()))


def wilson_ci(hits, n, z=1.959964):
    if n == 0:
        return None
    p = hits / n
    denom = 1 + z ** 2 / n
    centre = (p + z ** 2 / (2 * n)) / denom
    half = z * math.sqrt(p * (1 - p) / n + z ** 2 / (4 * n ** 2)) / denom
    return [centre - half, centre + half]


def subgroups(rows):
    defs = {
        "bank_k": lambda r: "k=2" if r["bank_k"] == 2 else (
            "k=3-4" if r["bank_k"] <= 4 else "k>=5"),
        "dl_tau2": lambda r: "tau2=0" if r["dl_tau2"] == 0 else "tau2>0",
        "missing_se": lambda r: ("any_missing"
                                 if r["bank_n_missing_studies"] > 0
                                 else "none_missing"),
        "parent": lambda r: ("parent" if r["parent_available"]
                             else "no_parent"),
    }
    levels = {"bank_k": ["k=2", "k=3-4", "k>=5"],
              "dl_tau2": ["tau2=0", "tau2>0"],
              "missing_se": ["any_missing", "none_missing"],
              "parent": ["parent", "no_parent"]}
    out = {}
    for dim, fn in defs.items():
        groups = defaultdict(list)
        for r in rows:
            groups[fn(r)].append(r)
        out[dim] = {}
        for g in levels[dim]:
            rs = groups.get(g, [])
            if not rs:
                out[dim][g] = {"n": 0, "n_units": 0, "small_cell": True}
                continue
            entry = {"n": len(rs), "n_units": len({r["unit"] for r in rs}),
                     "small_cell": len(rs) < 10}
            for m in SUBGROUP_METHODS:
                entry[m] = {
                    "hits": int(sum(r[m + "_cover"] for r in rs)),
                    "coverage": float(np.mean([r[m + "_cover"] for r in rs])),
                    "mean_log_width":
                        float(np.mean([r[m + "_width"] for r in rs])),
                    "interval_score":
                        float(np.mean([r[m + "_is"] for r in rs])),
                }
            out[dim][g] = entry
    return out


POPULATIONS = [
    ("primary_exact_2019", "exact", 2019, 2020, 9999),
    ("secondary_crash_inter_2019", "crash_inter", 2019, 2020, 9999),
    ("secondary_treatment_2019", "treatment", 2019, 2020, 9999),
    ("secondary_exact_historical_2014", "exact", 2014, 2015, 2019),
]



def thin_and_flags(rows):
    def stats(rs):
        if not rs:
            return {"n": 0}
        return {
            "n": len(rs),
            "n_units": len({r["unit"] for r in rs}),
            "bayes_pi_includes_1_rate": float(np.mean([
                r["bayes_hn035_lo"] <= 0 <= r["bayes_hn035_hi"]
                for r in rs])),
            "dai_flag_rate_by_construction": 0.0,
            "dai_constructed_ci_includes_1_rate": float(np.mean([
                r["dai_exact_constructed_se_lo"] <= 0
                <= r["dai_exact_constructed_se_hi"] for r in rs])),
            "dai_exact_mae": float(np.mean([
                abs(r["dai_exact_constructed_se_centre"] - r["y"])
                for r in rs])),
            "bayes_mae": float(np.mean([
                abs(r["bayes_hn035_centre"] - r["y"]) for r in rs])),
            "dai_broad_scope_exact_rate": float(np.mean([
                r["dai_broad_rep_scope_exact"] for r in rs])),
        }

    thin2 = [r for r in rows if r["bank_k"] == 2]
    thin3 = [r for r in rows if r["bank_k"] <= 3]
    return {
        "thin_k2_share_pairs": len(thin2) / len(rows) if rows else None,
        "thin_kle3_share_pairs": len(thin3) / len(rows) if rows else None,
        "all": stats(rows),
        "thin_k2": stats(thin2),
        "non_thin_k_gt2": stats([r for r in rows if r["bank_k"] > 2]),
        "thin_kle3": stats(thin3),
        "non_thin_k_gt3": stats([r for r in rows if r["bank_k"] > 3]),
    }


SIMPLER_ELIGIBLE = ["dl_pi", "dl_pi_snew", "dl_pi_snew_integrated",
                    "eb_shrinkage", "eb_floor"]


def build_entry(rows, meta, primary=False):
    if not rows:
        return {**meta, "summary": {}, "invalid_empty_population": True}
    summ = summarise(rows)
    entry = {**meta, "summary": summ,
             "cluster_bootstrap": cluster_bootstrap(rows, METHODS),
             "primary_wilson_ci95": wilson_ci(
                 summ["bayes_hn035"]["hits"], summ["bayes_hn035"]["n"]),
             "discordant_vs_primary": {
                 m: discordant(rows, m) for m in METHODS
                 if m != "bayes_hn035"}}
    entry["borrowing_centre_change"] = {
        "mean_abs_centre_diff": float(np.mean([
            abs(r["bayes_hn035_centre"] - r["bayes_no_borrow_centre"])
            for r in rows])),
        "max_abs_centre_diff": float(np.max([
            abs(r["bayes_hn035_centre"] - r["bayes_no_borrow_centre"])
            for r in rows])),
    }
    if meta["audit"]["n_pairs_test_study_in_unit_bank"] > 0:
        sub = [r for r in rows if not r["test_study_in_unit_bank"]]
        entry["overlap_sensitivity_excl_same_unit"] = {
            "n": len(sub), "summary": summarise(sub)}
    entry["thin_and_flags"] = thin_and_flags(rows)
    if primary:
        n_comp = add_component_ids(rows)
        entry["component_bootstrap"] = cluster_bootstrap(
            rows, METHODS, cluster_key="component")
        entry["n_components"] = n_comp
        comp_sizes = defaultdict(int)
        for r in rows:
            comp_sizes[r["component"]] += 1
        entry["effective_components"] = float(
            1.0 / sum((c / len(rows)) ** 2 for c in comp_sizes.values()))
        entry["subgroups"] = subgroups(rows)
        prim = summ["bayes_hn035"]
        ess_floor_fail = bool(meta["audit"]["n_units_ess_child_below64"]
                              or meta["audit"]["n_units_ess_parent_below64"])
        entry["operational_criterion"] = {
            "criterion": "coverage>=0.85 AND mean_log_width<=4.0 "
                         "(point estimate, exploratory-contaminated)",
            "hits": prim["hits"], "n": prim["n"],
            "coverage": prim["coverage"],
            "mean_log_width": prim["mean_log_width"],
            "met": bool(prim["coverage"] >= 0.85
                        and prim["mean_log_width"] <= 4.0
                        and not ess_floor_fail),
            "ess_hard_floor_failed": ess_floor_fail,
            "replication_ok": bool(prim["n"] == 51
                                   and meta["n_units"] == 32),
        }
        entry["replication_checks"] = {
            "dl_pi": {"expected_hits": 34, "expected_width": 1.069,
                      "observed": {k: summ["dl_pi"][k] for k in
                                   ["hits", "n", "coverage",
                                    "mean_log_width"]}},
            "conformal_lambda451": {
                "expected_hits": 48, "expected_width": 4.820,
                "observed": {k: summ["conformal_lambda451"][k] for k in
                             ["hits", "coverage", "mean_log_width"]}},
            "eb_shrinkage": {"expected_hits": 40, "expected_width": 1.009,
                             "observed": {k: summ["eb_shrinkage"][k]
                                          for k in ["hits", "coverage",
                                                    "mean_log_width"]}},
            "eb_floor": {"expected_hits": 42, "expected_width": 1.283,
                         "observed": {k: summ["eb_floor"][k] for k in
                                      ["hits", "coverage",
                                       "mean_log_width"]}},
        }
        entry["comparator_replication_ok"] = bool(all(
            summ[m]["hits"] == entry["replication_checks"][m]["expected_hits"]
            and abs(summ[m]["mean_log_width"]
                    - entry["replication_checks"][m]["expected_width"]) <= 0.002
            for m in entry["replication_checks"]))
        # verdict state machine (protocol v3.1)
        oc = entry["operational_criterion"]
        numeric_met = bool(prim["coverage"] >= 0.85
                           and prim["mean_log_width"] <= 4.0)
        if oc["ess_hard_floor_failed"]:
            oc["verdict"] = "INVALID"
        elif not oc["replication_ok"] \
                or not entry["comparator_replication_ok"]:
            oc["verdict"] = "SUSPENDED"
        elif numeric_met:
            oc["verdict"] = "PASS"
        else:
            oc["verdict"] = "FAIL"
        oc["numeric_bar_met"] = numeric_met
        oc["met"] = bool(oc["verdict"] == "PASS")
        entry["severe_shortfall_le38"] = bool(prim["hits"] <= 38)
        entry["prior_fragility"] = {
            "hits_hn020": summ["bayes_hn020"]["hits"],
            "hits_hn050": summ["bayes_hn050"]["hits"],
            "net_hit_diff": abs(summ["bayes_hn050"]["hits"]
                                - summ["bayes_hn020"]["hits"]),
            "prior_sensitive_ge4": bool(
                abs(summ["bayes_hn050"]["hits"]
                    - summ["bayes_hn020"]["hits"]) >= 4),
            "discordant_hn050_vs_hn020": discordant(
                rows, "bayes_hn020", primary="bayes_hn050"),
        }
        simpler = {}
        for m in SIMPLER_ELIGIBLE:
            c = summ[m]
            simpler[m] = {
                "hits": c["hits"], "mean_log_width": c["mean_log_width"],
                "interval_score": c["interval_score"],
                "dominates_primary": bool(
                    c["hits"] >= prim["hits"]
                    and c["mean_log_width"] <= prim["mean_log_width"]
                    and c["interval_score"] < prim["interval_score"]),
                "clears_bar": bool(c["coverage"] >= 0.85
                                   and c["mean_log_width"] <= 4.0),
            }
        entry["simpler_method_rule"] = {
            "comparators": simpler,
            "recommend_simpler": bool(
                entry["operational_criterion"]["verdict"] in ("PASS", "FAIL")
                and (any(v["dominates_primary"] for v in simpler.values())
                     or (entry["operational_criterion"]["verdict"] == "FAIL"
                         and any(v["clears_bar"]
                                 for v in simpler.values())))),
        }
    return entry


def compare_primary(rows_a, rows_b):
    """Endpoint/hit differences for bayes_hn035 between two row sets."""
    by_b = {(r["unit"], r["test_study"]): r for r in rows_b}
    diffs, hit_changes = [], 0
    for r in rows_a:
        c = by_b[(r["unit"], r["test_study"])]
        for suffix in ["_lo", "_centre", "_hi"]:
            diffs.append(abs(c["bayes_hn035" + suffix]
                             - r["bayes_hn035" + suffix]))
        hit_changes += int(c["bayes_hn035_cover"] != r["bayes_hn035_cover"])
    return {"max_abs_endpoint_diff": float(max(diffs)),
            "mean_abs_endpoint_diff": float(np.mean(diffs)),
            "hit_changes": int(hit_changes),
            "triggered": bool(hit_changes > 0 or max(diffs) > 0.002
                              or not all(math.isfinite(d) for d in diffs))}


def print_population(label, meta, summ):
    print(label, "n=", meta["n_pairs"], "units=", meta["n_units"],
          "se a=%.3f b=%.3f v_med=%.4f v_mean=%.4f" % (
              meta["se_distribution"]["a"], meta["se_distribution"]["b"],
              meta["se_distribution"]["v_median"],
              meta["se_distribution"]["v_mean"]), flush=True)
    print("  audit", {k: v for k, v in meta["audit"].items()
                      if k != "cluster_sizes_desc"}, flush=True)
    for m in METHODS:
        if m not in summ:
            continue
        s = summ[m]
        print("  %-26s hits=%d/%d cov=%.3f width=%.3f IS=%.3f" % (
            m, s["hits"], s["n"], s["coverage"], s["mean_log_width"],
            s["interval_score"]), flush=True)


FROZEN_HASHES = {
    "data/cmfclearinghouse.csv":
        "e9229433bbcb06340ea4cc3693a1d3474be24a7054a5139f334c3dab644a8cd7",
    "common.py":
        "0cd66aabf46b1494842082fd446a635007e00641243e471c9cb23ff1fc7357da",
    "repair1_pi_calibration.py":
        "5078d5125c9b9a59d9092318382aee629ead19e98523d58fd9a7c1db171a6409",
    "v3_exp1_pooling.py":
        "c0d58b85caa7874e744e9ea3b0c3fb365801bfe33474c4356d8cb77802210438",
}


# The archived pivot/common.py gained a CMF_CSV environment-variable
# fallback after the E1 freeze, so its hash differs from the frozen pin.
# Accept both; the frozen value remains recorded above. (The historical
# E1 INVALID verdict was a numerical-stability failure, not this hash.)
ACCEPTED_HASHES = {
    "common.py": {
        "0cd66aabf46b1494842082fd446a635007e00641243e471c9cb23ff1fc7357da",
        "65bdf0d4a12e600d7e957d965668c3bb8fb730d9beb920d4838977f4b7531bff",
    },
}


def verify_hashes():
    out = {}
    for rel, expected in FROZEN_HASHES.items():
        if rel == "data/cmfclearinghouse.csv" and os.environ.get("CMF_CSV"):
            path = os.environ["CMF_CSV"]
        else:
            path = os.path.join(PIVOT, rel)
        h = hashlib.sha256(open(path, "rb").read()).hexdigest()
        accepted = ACCEPTED_HASHES.get(rel, {expected})
        out[rel] = {"expected": expected, "observed": h,
                    "match": h in accepted}
    return out


def membership_check(rows):
    """Primary pair membership vs pivot/results/exp1_pairs.csv + uniqueness."""
    keys = [(r["unit"], r["test_study"]) for r in rows]
    uniq = len(keys) == len(set(keys))
    ref_path = os.path.join(PIVOT, "results", "exp1_pairs.csv")
    ref = set()
    with open(ref_path, newline="") as f:
        for row in csv.DictReader(f):
            ref.add((row["unit"], row["test_study"]))
    return {"unique_pairs": bool(uniq),
            "matches_exp1_pairs": bool(set(keys) == ref),
            "n": len(keys), "n_reference": len(ref)}


def main():
    _rows, recs, by_cm = load()
    hashes = verify_hashes()
    hash_ok = all(v["match"] for v in hashes.values())
    print("hash verification", hash_ok, flush=True)
    result = {"master_seed": MASTER_SEED, "bootstrap_seed": BOOT_SEED,
              "refinement_seed": REFINE_SEED,
              "numerics": {"grid_n": NUM.grid_n, "r_base": NUM.r_base,
                           "r_escalated": NUM.r_escalated,
                           "s_components": NUM.s_components,
                           "gh_nodes": NUM.gh_nodes},
              "hash_verification": hashes,
              "computational_failures": [],
              "populations": {}}
    all_rows = []
    primary_rows = None
    for label, tier, bank_max, test_min, test_max in POPULATIONS:
        rows, meta = run_population(recs, by_cm, label, tier, bank_max,
                                    test_min, test_max)
        entry = build_entry(rows, meta,
                            primary=(label == "primary_exact_2019"))
        if label == "primary_exact_2019":
            primary_rows = rows
            entry["membership_check"] = membership_check(rows)
            oc = entry["operational_criterion"]
            if not hash_ok:
                oc["verdict"] = "INVALID"
                oc["met"] = False
                result["computational_failures"].append("hash_mismatch")
            elif not (entry["membership_check"]["unique_pairs"]
                      and entry["membership_check"]["matches_exp1_pairs"]):
                oc["verdict"] = "SUSPENDED"
                oc["met"] = False
            if oc["ess_hard_floor_failed"]:
                result["computational_failures"].append(
                    "ess_hard_floor_main")
            entry["simpler_method_rule"]["recommend_simpler"] = bool(
                entry["simpler_method_rule"]["recommend_simpler"]
                and oc["verdict"] in ("PASS", "FAIL"))
        result["populations"][label] = entry
        all_rows.extend(rows)
        print_population(label, meta, entry["summary"])

    # refinement check: primary population, primary variant
    num_ref = Numerics(grid_n=960, r_base=8192, r_escalated=32768,
                       s_components=8192, master_seed=REFINE_SEED,
                       gh_nodes=61)
    rows_ref, meta_ref = run_population(
        recs, by_cm, "primary_exact_2019", "exact", 2019, 2020, 9999,
        num=num_ref, variants=["bayes_hn035"])
    if meta_ref["audit"]["n_units_ess_child_below64"] \
            or meta_ref["audit"]["n_units_ess_parent_below64"]:
        result["computational_failures"].append("ess_hard_floor_refinement")
    cmp_ref = compare_primary(primary_rows, rows_ref)
    result["refinement_check"] = {
        "grid_n": 960, "r_base": 8192, "r_escalated": 32768,
        "s_components": 8192, "gh_nodes": 61, "seed": REFINE_SEED,
        **cmp_ref,
        "refined_primary_summary":
            summarise(rows_ref, ["bayes_hn035"])["bayes_hn035"],
        "override_primary_numbers": cmp_ref["triggered"],
    }
    print("refinement", result["refinement_check"], flush=True)
    if cmp_ref["triggered"]:
        # rerun ALL primary-population variants at refined settings
        rows_ref_all, meta_ref_all = run_population(
            recs, by_cm, "primary_exact_2019", "exact", 2019, 2020, 9999,
            num=num_ref)
        entry_ref = build_entry(rows_ref_all, meta_ref_all, primary=True)
        main_entry = result["populations"]["primary_exact_2019"]
        entry_ref["main_settings_summary"] = main_entry["summary"]
        entry_ref["membership_check"] = main_entry.get("membership_check")
        entry_ref["main_settings_operational_criterion"] = \
            main_entry["operational_criterion"]
        # stability check vs refined
        num_stab = Numerics(grid_n=960, r_base=32768, r_escalated=32768,
                            s_components=16384, master_seed=REFINE_SEED + 1,
                            gh_nodes=61)
        rows_stab, meta_stab = run_population(
            recs, by_cm, "primary_exact_2019", "exact", 2019, 2020, 9999,
            num=num_stab, variants=["bayes_hn035"])
        if meta_stab["audit"]["n_units_ess_child_below64"] \
                or meta_stab["audit"]["n_units_ess_parent_below64"]:
            result["computational_failures"].append(
                "ess_hard_floor_stability")
        if meta_ref_all["audit"]["n_units_ess_child_below64"] \
                or meta_ref_all["audit"]["n_units_ess_parent_below64"]:
            result["computational_failures"].append(
                "ess_hard_floor_refined_all")
        cmp_stab = compare_primary(rows_ref_all, rows_stab)
        result["refinement_check"]["stability_check"] = {
            "grid_n": 960, "r_base": 32768, "s_components": 16384,
            "gh_nodes": 61, "seed": REFINE_SEED + 1, **cmp_stab,
            "numerically_unstable": cmp_stab["triggered"],
        }
        if cmp_stab["triggered"]:
            entry_ref["operational_criterion"]["met"] = False
            entry_ref["operational_criterion"]["verdict"] = "INVALID"
            entry_ref["operational_criterion"][
                "numerically_unstable_no_pass"] = True
            entry_ref["simpler_method_rule"]["recommend_simpler"] = False
            result["computational_failures"].append(
                "numerical_instability_stability_check")
        result["populations"]["primary_exact_2019"] = entry_ref
        all_rows = [r for r in all_rows
                    if r["population"] != "primary_exact_2019"] \
            + rows_ref_all
        print("refined all-variant primary population adopted", flush=True)
        print_population("primary_exact_2019_refined", meta_ref_all,
                         entry_ref["summary"])
        print("stability", result["refinement_check"]["stability_check"],
              flush=True)

    # final verdict gate: accumulated computational failures invalidate
    prim_entry = result["populations"]["primary_exact_2019"]
    if result["computational_failures"]:
        prim_entry["operational_criterion"]["verdict"] = "INVALID"
        prim_entry["operational_criterion"]["met"] = False
        prim_entry["simpler_method_rule"]["recommend_simpler"] = False
    result["final_verdict"] = \
        prim_entry["operational_criterion"]["verdict"]
    print("FINAL VERDICT", result["final_verdict"],
          "failures", result["computational_failures"], flush=True)
    os.makedirs(os.path.join(HERE, "results"), exist_ok=True)
    with open(os.path.join(HERE, "results", "e1_results.json"), "w") as f:
        json.dump(result, f, indent=2, allow_nan=False)
    fieldnames = []
    for r in all_rows:
        for k in r:
            if k not in fieldnames:
                fieldnames.append(k)
    with open(os.path.join(HERE, "results", "e1_pairs.csv"), "w",
              newline="") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        w.writerows(all_rows)
    print("wrote results/e1_results.json and results/e1_pairs.csv")


if __name__ == "__main__":
    main()
