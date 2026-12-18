# Phase 1 audits — CMF calibration (A1 prediction target / A2 denominator / A3 v3 risk–coverage)

Date: 2026-12-17. Author line: M-TRAIL; storyline *Safe to Exclude, Not Yet Safe to Rank* (TR-C).
External independent audit: Codex CLI on 5090 (`gpt-6.3-astra`, xhigh, read-only,
code excerpts only) — `external-audit-packet.md` → `external-codex-audit.md`.
Every number below was recomputed/inspected locally; external claims were
verified before adoption (agreements and the two places we go beyond it are
marked). Audit variants that touch the 51 test pairs / 800-query sets are
**exploratory on burned data**, not confirmatory.

## Verdict summary

| Audit | Verdict |
|---|---|
| A1 PI target | **Specification error for DL / record-level / t-PI** if presented as 95% intervals for future *reported* CMFs: predictive variance omits future sampling error $s_{new}^2$. Adding it (oracle, fallback-typical) lifts exact-scope DL coverage 34/51=0.667 → 39/51=0.765 at width 1.069→1.237 — explains part, not all, of under-coverage. Conformal-inflated PI is **not** missing it (absorbed in λ; naive addition double-counts). EB/floor already include a typical-value substitute $\sigma_{typ}^2$; adding pair-specific $s_{new}^2$ on top double-counts in principle. |
| A2 denominators | v2 "coverage 0.88 at risk ≤0.05" is **overall** coverage and is bought by admitting 24/120 unanswerable queries (FA\|unanswerable = 0.20 at that point). It is incompatible with the FA bar. v3: FA\|unanswerable 18/114=0.158, joint FA 18/800=0.0225, selective risk 18/695=0.0259 — three different quantities; only the first is the bar. 0/120 never proved ≤1.67% (CP95 one-sided upper 2.47%). |
| A2 false exclusion | "Applicable wrongly excluded" is **circular** under benchmark labels (applicable := tier 1, filter keeps tier <3; 0 by construction). Non-circular proxies: anchor-truth treatment excluded as tier 3 in 34/800 (v2 seed) and 43/800 (v3 seed); conditional on any remaining record, 34/491=6.9% and 43/484=8.9%. Under structured noise p=0.30, 30.8% of clean-tier-1 treatment slots become tier 3. "Safe to exclude" is currently rule-consistency, not measured exclusion safety. |
| A3 v3 RC curve | Regenerated deterministically (per-query outputs were not stored; exact match to stored aggregates). v3 AURC 0.01194, AUGRC 0.01140 vs v2-on-same-queries 0.01056 / 0.01015 (= oracle AUGRC; v2 confidence perfectly separates answerable/unanswerable). Area loss is small while threshold FA is large: AURC/AUGRC are insensitive to the operating-point failure and must be reported with the frozen-point triple. |

## Reproduction / verification

- A1 pairs reconstructed from `pivot/` code+data (`audit_a1.py`): exact
  bank ≤2019 / test >2019 gives 51 pairs/32 units, DL coverage 0.667,
  mean log-width 1.069, record-level coverage 0.549 — identical to stored
  `results/exp1_pairs.csv`. λ values reproduce: exact 4.5075, crash_inter
  4.8990, treatment 5.6510.
- A3 per-query regenerated with `build_queries_v3` + `system_tops`
  (SEED_V3=20261218, `audit_a23.py`): v3 FA 18/114, abstention 0.13125,
  SVR@5 0, anchor Hit@5 0.045; v2 FA 0/114; v2.1 FA 86/114 — all match
  `results/v3_exp2.json` exactly. Vectorized tier engine used for
  false-exclusion: 0 mismatches vs `common.tier_of` on first 5 queries
  (all records).

---

## A1. Prediction-target audit

Scoring target in code: $y_{test}$ = **median of log CMFs** of a future
study's records in scope (`exp1_temporal.run_cutoff`,
`repair1_pi_calibration.pairs_for`), including records without SE. Bank
study points are FE-combined log CMFs (`common.pool` = `pool_study_agg`).
For a future *reported* statistic the predictive variance should be
$\hat\tau^2 + \widehat{Var}(\hat\mu) + s_{new}^2$; the standard
meta-analysis PI $\hat\tau^2+Var(\hat\mu)$ targets a future *latent* true
effect.

### Per variant: is $s_{new}^2$ included?

| Variant | Half-width (log scale) | $s_{new}^2$? | Verdict |
|---|---|---|---|
| DL study-agg (`pool`) | $1.96\sqrt{\hat\tau^2+SE_\mu^2}$ | No | Target mismatch (bug w.r.t. stated scoring target; conventional latent-effect PI) |
| DL record-level (`pool_records`) | same form, record-level $\hat\tau^2,SE_\mu$ | No | Same, plus correlated records treated as independent |
| t-PI ($t_{k-2}$, k≥3) | $t_{.975,k-2}\sqrt{\hat\tau^2+SE_\mu^2}$ | No | Critical value ≠ future sampling error |
| Conformal-inflated | $\lambda\cdot1.96\sqrt{\hat\tau^2+SE_\mu^2}$, λ from train-era ratios $\lvert y-\hat\mu\rvert/h$ | Implicit | Not a bug: calibration residuals already contain future reporting noise. Adding $s_{new}^2$ requires **recalibrating λ**; keeping λ=4.51 double-counts |
| EB shrinkage (v3-1a) | $1.96\sqrt{\tau_{shrunk}^2+SE_{used}^2+\sigma_{typ}^2}$ | Typical substitute | Design choice: $\sigma_{typ}^2$ = median study-level FE variance in training banks (exact tier 0.00779), not pair-specific and on FE scale, while target is a median |
| Variance floor (v3-1b) | $1.96\sqrt{\tau_{floor}^2+SE_{used}^2+\sigma_{typ}^2}$ | Typical substitute | Same |

External audit agrees on every row.

### What $s_{new}^2$ is here (and its limits)

- $s^2_{med}$: variance of the scored median estimator approximated by the
  median record's $v=(SE/CMF)^2$ (even record count: $(v_a+v_b)/4$).
  Exact for single-record test studies; an upper-ish proxy when many
  records (true median variance under iid normality ≈ $\pi v/(2m)$;
  same-study records are correlated sub-estimates, so neither formula is
  exact — external audit flags this, we adopt the caveat).
- $s^2_{FE}=1/\sum 1/v_i$: variance of the FE study point (bank
  convention); lower scale.
- Availability (exact test, 51 pairs): $s^2_{med}$ for 38, $s^2_{FE}$ for
  41, all test records have SE in only 36. Missing → fallback
  $\sigma_{typ}^2$ in "fb" rows. **Oracle rows use future SEs unavailable
  at prediction time** — retrospective sensitivity only; $\sigma_{typ}^2$
  rows are the deployable analogue.
- Variance components (exact test, means): $\hat\tau^2$ 0.130,
  $SE_\mu^2$ 0.0666, $s^2_{med}$ 0.0232 (median 0.0081),
  $\sigma_{typ}^2$ 0.00779. $\hat\tau^2=0$ in 10/51 pairs; k=2 in 32/51.

### Quantified effect — exact scope, test era (51 pairs)

Interval score: α=0.05, log scale, lower better.

| Variant | Hits | Coverage | Mean log-width | Interval score |
|---|---:|---:|---:|---:|
| DL original | 34/51 | 0.667 | 1.069 | 5.181 |
| DL + $\sigma_{typ}^2$ (deployable) | 38/51 | 0.745 | 1.174 | 4.451 |
| DL + $s^2_{med}$ fb (oracle+fallback) | 39/51 | 0.765 | 1.237 | 4.186 |
| DL + $s^2_{FE}$ fb | 38/51 | 0.745 | 1.177 | 4.540 |
| DL original, $s^2_{med}$-available subset | 28/38 | 0.737 | 1.108 | 4.075 |
| DL + $s^2_{med}$ oracle, same subset | 32/38 | 0.842 | 1.291 | 3.148 |
| Record-level PI original | 28/51 | 0.549 | 0.935 | 5.264 |
| Record-level PI + $s^2_{med}$ fb | 35/51 | 0.686 | 1.116 | 4.026 |
| t-PI original (k≥3 subset) | 15/19 | 0.789 | 5.566 | 8.273 |
| t-PI + $s^2_{med}$ fb | 16/19 | 0.842 | 6.667 | 8.406 |
| Inflated, λ=4.508 frozen (original) | 48/51 | 0.941 | 4.820 | 5.692 |
| Inflated, naive +$s^2_{med}$, old λ | 51/51 | 1.000 | 5.576 | 5.576 |
| Inflated, recalibrated λ′=3.207 with $s^2_{med}$ base | 49/51 | 0.961 | 3.968 | 4.185 |
| Inflated, recalibrated λ′=2.661 with $\sigma_{typ}^2$ base | 48/51 | 0.941 | 3.123 | 4.020 |
| EB original ($\sigma_{typ}^2$) | 40/51 | 0.784 | 1.009 | 4.454 |
| EB, future var removed | 37/51 | 0.725 | 0.916 | 4.906 |
| EB, replace $\sigma_{typ}^2$→$s^2_{med}$ fb | 39/51 | 0.765 | 1.077 | 4.066 |
| EB, add $s^2_{med}$ on top (double-count) | 43/51 | 0.843 | 1.153 | 3.803 |
| Floor original ($\sigma_{typ}^2$) | 42/51 | 0.824 | 1.283 | 3.897 |
| Floor, future var removed | 41/51 | 0.804 | 1.211 | 4.125 |
| Floor, replace $\sigma_{typ}^2$→$s^2_{med}$ fb | 43/51 | 0.843 | 1.347 | 3.515 |
| Floor, add $s^2_{med}$ on top (double-count) | 44/51 | 0.863 | 1.410 | 3.388 |

Reading:

1. Missing $s_{new}^2$ is real and material (+4–5 hits for DL) but does
   **not** explain under-coverage fully: corrected DL is 0.745–0.765,
   still far from 0.95 (and below the 0.85 bar). Remaining gap is
   $\hat\tau^2$ plug-in at k=2–5 (32/51 pairs k=2) and temporal drift.
2. Single-record test subset (exact, $s^2$ definition exact, n=14):
   DL 12/14=0.857 → +$s^2$ 14/14, median width 0.745→1.022. Small n;
   direction consistent.
3. Target-statistic mismatch (bank FE point vs test median) is second
   order on exact scope: median |y − y_FE| = 0.0039; DL vs FE target
   32/41=0.780, +$s^2_{FE}$ 34/41=0.829 (width 1.169, IS 3.191).
   Larger on crash_inter (median diff 0.0179) and treatment (0.0313).
   Still, align bank/test statistics in any re-registration.
4. Recalibrated-λ rows: λ′ is fit on the training era only (2015–19,
   27 pairs), so no test leakage in λ itself — but the *variant* was
   chosen after seeing test results. The $\sigma_{typ}^2$-base inflated
   interval (0.941 coverage, width 3.123) meets the joint bar
   (≥0.85, ≤4.0) on burned data; that is a hypothesis for fresh pairs,
   not a result. Note λ=4.508 is the **maximum** train ratio
   (rank ⌈28·0.95⌉=27 of 27; in-era calibrated coverage 1.000) —
   structural at this n, as the deep-research spec said.
5. "Add on top" EB/floor rows score best empirically despite
   double-counting, because $\sigma_{typ}^2$ (median FE variance) is too
   small for a median target with mean $s^2_{med}$ 0.0232. Do not adopt
   post-hoc; the principled fix is a correctly scaled future-variance
   term (e.g. predictive distribution over $s_{new}^2$), pre-registered.
6. External extra finding (verified in code): EB/floor retain the
   DL-weighted centre $\hat\mu$ but recompute $SE_{used}$ under
   $\tau_{used}^2$ as if weights changed — centre/SE inconsistency.
   Fix by recomputing centre under $\tau_{used}^2$ or using
   $\sum a_s^2(v_s+\tau_{used}^2)$ for the actual weights.

Secondary tiers (same pattern): crash_inter (38 pairs) DL 0.658 →
+$s^2_{med}$ fb 0.789 (30/38, width 1.263); floor replace 0.789, add-on-top
0.842; recalibrated-$\sigma_{typ}$ inflated 0.947/width 3.847.
Treatment (29 pairs) DL 0.655 → 0.690; EB replace 0.862 (25/29); floor
original 0.897/0.984, replace 0.897, add-on-top 0.931. Full tables in
`a1_pi_target_audit.json`; per-pair data `a1_pairs_with_snew.csv`.

---

## A2. Denominator audit

Definitions: N=all queries, U=unanswerable (no tier-1 treatment),
A=N−U answerable, D=answered (confidence ≥0.50), F=answered∩unanswerable.
FA|unanswerable = F/U (the bar, ≤2/120=0.0167); joint FA = F/N;
selective risk (scope) = F/D here because top-1 is never tier 3 and
answerable ⟺ top-1 tier 1 (see mechanism below); overall coverage = D/N;
answerable coverage = (D−F)/A.

| System / set | N, U, A | D | Overall cov | Answerable cov | FA\|U | Joint FA | Selective risk |
|---|---|---:|---:|---:|---:|---:|---:|
| v2 original seed | 800, 120, 680 | 674 | 0.8425 | 674/680=0.991 | 0/120=0 | 0 | 0/674=0 |
| v2 fresh seed (stored aggregates) | 800, 121, 679 | 672 | 0.840 | 672/679=0.990 | 0/121=0 | 0 | 0 |
| v2 on v3 queries | 800, 114, 686 | 677 | 0.8463 | 677/686=0.987 | 0/114=0 | 0 | 0 |
| **v3** | 800, 114, 686 | 695 | 0.8688 | 677/686=0.987 | **18/114=0.158** | 18/800=0.0225 | 18/695=0.0259 |
| v2.1 on v3 queries | 800, 114, 686 | 763 | 0.9538 | 677/686=0.987 | 86/114=0.754 | 0.1075 | 86/763=0.1127 |

Note v2/v3/v2.1 answer exactly the same 677 answerable queries at t=0.50
(9 answerable abstained, all in incomplete stratum); they differ only in
how many unanswerable queries cross 0.50. By stratum (v3): complete
FA 1/15, incomplete 0 unanswerable, sparse FA 17/99=0.172 (selective risk
in sparse 17/118=0.144). The pooled selective risk 0.0259 hides the sparse
stratum; report per stratum.

### The 0.88 caliber

`exp3` computes `coverage_at_risk_scope_le_0.05` as j/n over all 800
queries sorted by confidence: **overall coverage**. At coverage 0.88:
admitted 704 = all 680 answerable + 24 unanswerable; selective risk
24/704=0.0341 ≤0.05, but FA|unanswerable = 24/120 = 0.20. So the 0.88
point and the FA bar are mutually exclusive; quoting "0.88 coverage at
risk ≤0.05" next to "FA 0/120" mixes two operating points (t≈0.468 vs
t=0.50) and two denominators. External audit independently bounded
24≤F≤30 from aggregates; per-query data give F=24 exactly.

Maximum overall coverage compatible with the bar (all answerable admitted):
zero-FA ceiling = A/N = 0.850 (v2 mixture), 0.8575 (v3 mixture). With
FA rate ≤2/120: v2 mixture F≤2 → 682/800=0.8525; v3 mixture F≤1 (rate
reading, 2/114=0.0175>0.0167) → 687/800=0.8588; absolute-count reading
(F≤2) → 688/800=0.860. The spec's "max 0.860" uses the count reading —
pre-register which bar is meant.

### Clopper–Pearson bounds (verified)

| Observation | Rate | CP95 one-sided upper | CP95 two-sided |
|---|---:|---:|---|
| 0/120 | 0 | 0.0247 | [0, 0.0303] |
| 0/121 | 0 | 0.0245 | [0, 0.0300] |
| 0/114 (v2 on v3 queries) | 0 | 0.0259 | [0, 0.0318] |
| 0/241 (pooled v2 seeds, only if pre-specified same system/mixture) | 0 | 0.0124 | [0, 0.0152] |
| 18/114 (v3) | 0.158 | 0.225 | [0.096, 0.238] |
| 18/800 joint | 0.0225 | 0.0332 | [0.013, 0.035] |
| 18/695 selective | 0.0259 | 0.0382 | [0.015, 0.041] |

CP95 upper ≤0.0167 requires n_unanswerable ≥178 with 0 errors, 283 with
1, 375 with 2, 462 with 3, 546 with 4. Current n≈114–121 cannot certify
the bar even with zero errors.

### Mechanism: why v3 crosses 0.50 and v2 does not (structural)

Ranking is tier-first lexicographic and answerable ⟺ ∃ tier-1 treatment,
so top-1 tier =1 for all 686 answerable and =2 for all 114 unanswerable
queries (all systems). Confidence encodes tier (0.35·1.0 vs 0.35·0.4);
for tier-2 top-1, k_exact=0, so confidence ≤0.14+0.20+0.10+0.10=0.54,
and ≤0.49 if top-1 pool has k<2 (I² fallback 0.5). Crossing 0.50
therefore requires a tier-2 top-1 with k≥2, narrow PI, low I².
v2's within-tier key (narrowest PI first) picks thin k=1 top-1s on
unanswerable queries (confidence max 0.472, median 0.462 — perfect
separation from answerable min 0.496). v3's state ordering
(benefit<conflicting<null<thin<harm) picks k≥2 "benefit" tier-2 top-1s:
18 unanswerable confidences land in [0.500, 0.514] (median PI width
0.083, median I² 0), 67 more sit at 0.496. v2.1 (k≥2 first) is worse:
86/114. The fixed confidence formula was calibrated (implicitly) to v2's
top-1 composition; any ranker change voids it — recalibrate per ranker.

Corollary baseline: a **tier-1-only gate** (answer iff top-1 tier 1)
achieves FA 0 with overall coverage 0.850 (v2 mixture) / 0.8575 (v3
mixture) and answerable coverage 1.000 — dominating the t=0.50 confidence
gate for v2 (0.8425, FA 0) and trading 0.011 coverage for FA 0.158→0
vs v3. But this is partly tautological: answerability is defined by the
same tier system. It is a benchmark-internal ceiling, not independent
evidence of safety (external audit concurs; SVR@5=0 is likewise
structural).

### False exclusion (erroneous exclusions by tier filtering)

Circular version: applicable := tier-1 treatments; filter keeps best-tier
<3. Tier-1 slots 47,215 (v2 queries) / 49,632 (v3 queries), excluded 0 —
by construction, no information. Non-circular ground truths:

| Ground truth | v2-seed queries (800) | v3-seed queries (800) | Interpretation |
|---|---:|---:|---|
| Anchor truth treatment is tier 3 (excluded) | 34/800=0.0425, CP95 [0.030, 0.059] | 43/800=0.0538, CP95 [0.039, 0.072] | Generating treatment eliminated by scope filter |
| Anchor truth excluded \| any remaining record exists | 34/491=0.069, CP95 [0.048, 0.095] | 43/484=0.089, CP95 [0.065, 0.118] | Excludes 309/316 queries where anchor study was the treatment's only record (absence, not filtering) |
| Crash+intersection-matching treatments excluded (per-query mean rate; pooled slots) | mean 0.296; 13,599/72,117=0.189 | mean 0.281; 13,773/75,704=0.182 | Incremental burden of sev/road/area/traffic constraints; some exclusions are correct — over-exclusion proxy, not error rate |
| Pilot-pass treatments (crash overlap-or-broad + inter) excluded | mean 0.292; 117,708/431,273=0.273 | mean 0.287; 118,464/438,126=0.270 | Same, broader reference set |
| Clean tier-1 slots → tier 3 under structured noise (v3 complete, 400 q) | p=0.10: 1,970/28,497=0.069; p=0.20: 0.174; p=0.30: 8,772/28,497=0.308 (per-query mean 0.295; anchor truth newly excluded 59/400) | — | Robustness of exclusion to miscoded stated query; inherits clean-tier definition |

Anchor-truth best tier (v3 queries): tier 1 in 161, tier 2 in 280,
tier 3 in 43, absent 316. So even retained, the generating treatment is
usually only tier 2 — exclusion safety and rankability are separate
failures. Pooled-slot CIs are nominal (treatment-query slots repeat);
per-query means are primary. A substantive "safe to exclude" claim needs
independent applicability adjudication; none exists in the benchmark.

---

## A3. v3 risk–coverage curve

Per-query v3 outputs were not stored; regenerated deterministically
(verification above). Score = system confidence; loss = scope loss
(unanswerable, or top-1 missing/tier 3 — here identical to unanswerable
indicator). Grouped-tie trapezoidal AURC (exp3 convention: first interval
constant at R₁); AUGRC = trapezoidal area of generalized risk
G=C·R=cum_loss/N. Oracle AURC (continuous) $p+(1-p)\ln(1-p)$,
oracle AUGRC $p^2/2$, random AURC $p$, random AUGRC $p/2$, p=base loss rate.

| System (800 queries) | p | AURC | AUGRC | Oracle AURC/AUGRC | Max cov, zero loss | Cov @ sel. risk ≤0.0167 / ≤0.05 |
|---|---:|---:|---:|---|---:|---|
| v3 | 0.1425 | 0.01194 | 0.01140 | 0.01067 / 0.01015 | 0.840 (thr ≥0.529) | 0.850 / 0.871 |
| v2 (same queries) | 0.1425 | 0.01056 | 0.01015 | 0.01067 / 0.01015 | 0.8575 (thr ≥0.496) | 0.8575 / 0.886 |
| v2.1 (same queries) | 0.1425 | 0.01195 | 0.01141 | 0.01067 / 0.01015 | 0.840 | 0.850 / 0.865 |
| v2 (original seed) | 0.150 | 0.01175 | 0.01125 | 0.01186 / 0.01125 | 0.850 | 0.854 / 0.880 |

Operating points (v3): t=0.50 → coverage 0.8688, selective risk 0.0259,
FA 18/114. Risk at first attainable coverage ≥0.80 is 0; ≥0.85 is
0.0044 (3/680 admitted unanswerable); the next tie group (confidence
0.496, 67 unanswerable) jumps coverage 0.871→0.955 with risk 0.114 —
"risk at coverage 0.88" is not an attainable deterministic-threshold
point; report realized coverage with any risk-at-coverage number.
exp3's `risk_at_coverage` uses min over all points with C≥c (optimistic
envelope, external finding — verified); `coverage_at_risk` scans all
points (here any-point max = monotone prefix for all rows above, checked).

Key reading: v3 and v2.1 have nearly identical AURC/AUGRC (0.01194/0.01140
vs 0.01195/0.01141) despite FA 18/114 vs 86/114 at t=0.50, and v3's area
is only ~12% above oracle. The confidence *ordering* barely degraded;
the *threshold* broke because v3 shifted unanswerable confidences up by
≈0.034 (median 0.462→0.496) across the fixed 0.50 line. This refines the
deep-research diagnosis: monotone recalibration cannot change AURC, but
here separation (ordering) is nearly intact — a threshold/gate fix
(e.g. tier-1 gate, or recalibrated threshold on disjoint calibration
queries) addresses the FA failure directly, while a learned abstention
head is needed only if ordering must improve beyond the tier signal.
Caveat: ordering quality is itself largely the tier label restated
(answerable min confidence 0.496 > v2 unanswerable max 0.472).

Curve data: `a3_risk_coverage_curves.csv`; plot `a3_risk_coverage.png/.pdf`;
per-query `a3_v3_per_query.csv`.

---

## Implications for the paper / pre-registration

1. PI claims: DL/t intervals must be labeled latent-effect PIs scored
   against reported medians (target mismatch quantified above), or
   replaced by a future-reported-statistic interval with an explicit,
   correctly scaled $s_{new}^2$ predictive term. Corrected DL still
   under-covers (0.75–0.77); do not claim the omission "explains" 0.667.
2. The recalibrated-λ $\sigma_{typ}^2$-base inflated PI and floor+replace
   variants are candidates for a fresh-pair confirmation, chosen on
   burned data — state that.
3. Abstention claims must carry denominator + operating point together:
   (FA|U, overall coverage, answerable coverage) per stratum at the
   frozen threshold. Retire "0.88 coverage at risk ≤0.05" as a headline
   next to FA; if kept, state F=24/120 at that point.
4. Decide bar type before any run: rate (F/U≤0.0167) vs count (F≤2);
   guarantee (CP upper ≤ bar; needs ≥178 unanswerable at 0 errors) vs
   point estimate + CI.
5. "Safe to Exclude" → qualify as rule-consistent filtering until
   false-exclusion is measured against independent applicability labels.
   Anchor-truth exclusion 4.3–5.4% (6.9–8.9% conditional) and noise
   fragility (30.8% of clean tier-1 slots excluded at p=0.30) belong in
   the paper as the current exclusion-safety evidence.
6. Report AURC/AUGRC only with frozen-point triples; area metrics do not
   detect threshold breakage (v2.1 counterexample).
7. Any ranker/tier/generator change re-opens confidence calibration
   (v3 and v2.1 both broke the v2-era fixed formula, in opposite
   magnitudes).

## Files

- `AUDITS.md` (this file)
- `audit_a1.py`, `a1_pi_target_audit.json`, `a1_pairs_with_snew.csv`
- `audit_a23.py`, `a23_denominator_rc_audit.json`, `a3_v3_per_query.csv`,
  `a3_risk_coverage_curves.csv`, `a3_risk_coverage.png`, `a3_risk_coverage.pdf`
- `external-audit-packet.md`, `external-codex-audit.md` (5090 Codex,
  independent; all adopted claims locally verified)
