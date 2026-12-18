# PREREGISTRATION-E2 — Learned abstention head vs beta recalibration vs deterministic scope gate

Date frozen: 2026-12-17, v2 after external protocol review (§12; v1 in
`review/PREREGISTRATION-E2-v1.md`, reviews in `review/`). Both reviewers
(agy xhigh, Codex xhigh, 5090) returned NO-GO on v1; all must-fix amendments
are incorporated below before any calibration/confirmation query is
generated or scored. Approved by Bo 2026-12-17. Spec:
`calibration-deep-research.md` Track B; `calibration-trackB-abstention.md` §7.

## 0. Leakage / determinism audit (binding interpretation)

Label (Exp.2/V3-2, unchanged): **answerable** iff ≥1 treatment has a Tier-1
(exact-scope) record excluding the anchor study; else **unanswerable**.
The v3 ranker sorts by best tier first, so on clean queries
**top-1 tier == 1 ⟺ answerable, deterministically** (theorem from code;
verified 0 mismatches on burned).

1. Deterministic label proxies (top-1 tier, #Tier-1 treatments/records,
   Tier-1 share of top-5, mean tier of top-5) are excluded from the head.
2. **Exact decoders exist in v1 features and are now removed.** The fixed
   confidence contains two Tier-1 terms (tier term 0.35 vs 0.14, and
   k_exact_studies term ≥0.0625 for Tier-1, forced 0 for Tier-2).
   Algebraically, Y = 1{conf + missing/60 > 0.55} exactly, and similarly
   Y = 1{conf + 0.05·piw_capped > 0.55} (reviewers' derivations, verified
   internally). Therefore raw `conf` is **not** a head feature in v2.
   Code asserts the first decoder on every scored set as an implementation
   sanity check (assertion only; not used for decisions except Arm R/G
   definitions below).
3. Perturbation stability with unchanged draws embeds Tier-1 share of
   top-5 (no-trigger probability 0.85^4 = 0.522). v2 stability is
   **identity-excluded** (§4 F2): only perturbations that change at least
   one effective field count. Remaining features are tier-conditioned
   through ranker selection (graded correlation, no exact decoder known);
   the report must not call them "proxy-free".
4. The deterministic **scope gate** (Arm G: answer iff top-1 tier == 1)
   has FA = 0, cov_ans = 1 on clean queries by construction. This is an
   established identity and a reporting obligation, not a falsification
   criterion. Clean-query head value cannot exceed the gate; the head's
   non-trivial test is (i) added separation over monotone recalibration at
   matched coverage (§9d) and (ii) structured-miscoding robustness (§8),
   where tier-on-stated ≠ gold label.
5. Burned diagnostics: unanswerable conf max 0.517, answerable 5th pct
   0.546 (pooled burned, v3 ranker). Analytical unanswerable conf ceiling
   is 0.54, so Arm R (conf ≥ 0.545) has clean FA = 0 by construction;
   its coverage is empirical. v3's FA = 18/114 at t = 0.50 is largely
   threshold placement inside the unanswerable conf distribution.

## 1. Frozen system

Corpus `pivot/data/cmfclearinghouse.csv`; parsing/tiering/pooling
`pivot/common.py`; ranker v3 (`v3_exp23_ranking_noise.py:custom_pass`);
confidence `common.confidence`; perturbation `repair2_noise_marginalization.py:
perturb_stated`; structured noise `v3_exp23_ranking_noise.py:structured_noise`
+ `modal_categories` (full-corpus modal categories, disclosed). No changes.
Empty ranking (no top-1): every arm abstains, regardless of score.

## 2. Burned set (feature design + fitting only)

Exp.2 queries (seed 20261219) ∪ V3-2 queries (seed 20261220), regenerated
by original builders, **deduplicated by canonical signature** (§3) for
fitting. Used for feature design, head/beta fitting, standardisation.
Never for threshold selection or confirmation claims. Anchor/study overlap
with calibration/confirmation is reported; sensitivity results restricted
to confirmation studies absent from burned are reported (§7).

## 3. Calibration and confirmation sets

Eligible anchors: non-broad crash, crash tokens not containing "other",
nonempty crash tokens, intersection ∈ {yes,no} (4,748 records / 356 studies
at freeze). Partition by anchor study:
`sha256("E2-20261217:"+study_id)` first 8 hex mod 2 → 0 cal, 1 conf.
Anchor-study-disjoint between cal and conf.

Constructions per anchor (7): `complete`; `sev_k/a/b/c/o` (severity =
single KABCO letter, **no** Tier-1-count filter — benchmark-adjacent, not
benchmark-identical; original sparse required ≤2 Tier-1 treatments and
k/a only); `incomplete` (sev/traffic/road blanked).

Canonical signature: (anchor_study, crash, sev, sev_broad, inter, road,
area, traffic, itype). Deduplicate within pool by signature; remove
signatures present in burned. Selection deterministic by
`sha256("E2sel-20261217:{pool}:{anchor_idx}:{construction}")` order,
with per-study cap 20 selected queries:
- unanswerable: retain in hash order up to cap 600;
- answerable: retain in hash order up to cap 1,000.
Report realised n, distinct signatures, contributing studies by label,
duplicates removed, burned-study overlap. Target ≥400 unanswerable/pool;
corpus-limited — if realised n_unans < 400, claim caliber is point + CI
(decided here, not post hoc). Realised calibration n_unans = 70 distinct
signatures (36 studies; mostly sev_o) after deduplication: the ≥400 target
is unattainable under the distinct-scenario population definition, and
all claims are point + CI caliber accordingly. Mixtures are hard-negative-enriched, not
deployment prevalence. Overall coverage reported only as binary-prevalence
standardisation to 114/800 unanswerable:
cov_overall = 0.8575·cov_ans + 0.1425·FA, labelled as such (does not
restore benchmark construction mix).

## 4. Learned head (Arm H) — exactly 6 features, no raw conf

Computed from stated query + corpus excluding anchor study:
- F1 `stars1` = clip(mean_stars of top-1 pool, 0, 5)/5; 0 if missing/no top-1.
- F2 `stability` = mean over top-5 of s_exact(cm) =
  P(best tier == 1) + 0.25·P(best tier == 2) under `perturb_stated`
  (rate 0.15), **identity-excluded**: resample until the perturbed query
  differs from stated in ≥1 effective field (crash, sev, sev_broad, inter,
  road, area, traffic); M = 100 accepted samples, max 1,000 draws.
  0 if top-5 empty. Per-query RNG seed from
  `sha256("E2pert-20261217:{anchor_idx}:{construction}")` — same seed for
  clean and noisy scoring of the same query (paired Monte Carlo).
  Burned queries: construction key = stratum + builder index.
- F3 `logk` = log1p(k_studies of top-1 pool); 0 if no top-1.
- F4 `piw1` = top-1 pool PI log-width capped [0,3]; 3 if missing/no top-1.
- F5 `missing` = # unspecified among {crash, severity-broad, intersection,
  road, area, traffic} ∈ 0..6 (incompleteness indicator; structured noise
  overwrites fields and can decrease it — disclosed, not a miscoding detector).
- F6 `margin` = piw(top-2) − piw(top-1), capped as F4; missing entry piw = 3.

Model: L2 logistic regression, exact objective
min Σ_i w_i·logloss_i + 0.5·||β||² (intercept unpenalised; C = 1.0
sklearn-equivalent scaling), class weights w_i = n/(2·n_class)
("balanced"), features standardised by burned mean/SD. Implemented with
scipy L-BFGS-B (sklearn unavailable on this VM; objective stated exactly
here so implementation is unambiguous — pre-enumeration amendment).
Target answerable = 1. Fit on deduplicated burned only. Output is a
**score** (class weighting shifts log-odds; not claimed as calibrated
probability). Standardised coefficients reported with sign diagnostics.
Ablation Arm H−F2: identical refit/recalibration without F2 (for §8
attribution; also reported clean).

## 5. Comparator arms

- Arm B (beta recalibration): logistic on [log s, −log(1−s)],
  s = clip(conf, 1e-6, 1−1e-6), coefficients **constrained ≥ 0**
  (bounded optimisation, unpenalised, intercept free; Kull et al. 2017).
  Monotone non-decreasing in conf by construction; non-constancy checked.
  Ranking/AURC sorting by decision function (logit), not saturated proba.
- Arm G: deterministic scope gate (§0.4).
- Arm R: raw conf ≥ 0.545 (clean FA = 0 by construction, §0.5).
- Arm V3: conf ≥ 0.50 status quo.
Arm H is the sole primary inferential arm; B/G/R/V3/H−F2 descriptive
comparators (per-arm δ stated in §6; no winner-selection multiplicity).

## 6. Threshold rule (H, H−F2, B): nominal CP fixed sequence — heuristic

Grid t ∈ {0.001, 0.005, 0.01, 0.02, …, 0.99, 0.995, 0.999} on arm score
(answer iff score ≥ t and ranking non-empty). Fixed sequence strict →
permissive; at each t, one-sided 95% Clopper–Pearson upper bound on
calibration FA|unanswerable; certify while upper ≤ α = 1/60 ≈ 0.01667;
stop at first failure; t* = most permissive certified point. If no point
certifies: arm reported "not certified on calibration" (bar §7.3 missed),
and operating t* falls back to the most permissive grid point with
calibration FA **point estimate** ≤ 1/60 (empirical Neyman–Pearson rule,
explicitly uncertified; if none, t* = 0.999). Fallback amendment added
2026-12-17 after enumeration revealed deduplicated calibration
n_unans = 70 (composition counts only; no scores computed or inspected),
at which CP certification is mathematically impossible (needs ≥179);
without a fallback the operating point would be predetermined-degenerate
and the matched-coverage/noise comparisons meaningless.
**Validity label (binding):** calibration rows are clustered
(constructions/anchors/studies), so row-level CP/LTT is a pre-registered
threshold-selection heuristic, **not** a finite-sample risk guarantee.
No guarantee-grade language anywhere in E2 outputs. δ = 0.05 per arm.
Power/sample-size arithmetic (i.i.d. reference only): CP-95% upper ≤ 1/60
needs n_unans ≥ 179/283/376/463 with 0/1/2/3 errors.
Thresholds frozen after calibration; confirmation single look, no interim
inspection of confirmation scores/composition, no re-tuning or n-extension.

## 7. Metrics, denominators, bars (confirmation, single look)

- FA|unanswerable = answered unans / n_unans. **Primary.**
- cov_ans = answered ans / n_ans; cov_overall standardised (§3).
- Selective scope risk = answered scope-errors / answered
  (scope error = unanswerable OR top-1 missing/tier 3; empty ranking
  abstains so contributes to neither).
- AURC/AUGRC: score-descending, ties grouped, risk_scope as above;
  AURC trapezoid with exp3 first-segment convention; AUGRC trapezoid of
  (coverage, coverage × risk) incl. origin. Confirmation pooled selected
  set (prevalence ≈ enriched; **never compared to v2 AURC 0.0117**).
  Paired study-cluster bootstrap CI for AURC_H − AURC_B and AUGRC diff.
- Per-construction FA/cov_ans (sev_b/c/o separated); answered
  anchor_hit@5 (clean); study-balanced sensitivity (weights ∝ 1/rows-per-study);
  burned-absent-study sensitivity subset.
- Uncertainty: nominal two-sided 95% CP (labelled independence-assuming);
  anchor-study cluster bootstrap percentile 95% CI (2,000 reps, seed
  20261221+31; zero-denominator reps skipped and counted); study-level
  exact CP upper on (studies with ≥1 FA)/(studies with ≥1 unans query).
  Boundary rule: if FA count = 0, cluster-bootstrap CI is degenerate —
  report [0, study-level CP upper] as primary interval, labelled hybrid.
  Report error concentration by study.

**Operational pass bars (Arm H; same reported for comparators):**
1. Confirmation FA point ≤ 1/60.
2. Confirmation cov_ans ≥ 0.90, and no benchmark-adjacent construction
   (complete/incomplete/sev_k/sev_a) cov_ans < 0.75.
3. Calibration certification achieved (§6 heuristic).
Claim caliber: point estimate + CIs above. Nothing stronger.

## 8. Structured-miscoding robustness (co-primary falsifiable secondary)

Confirmation queries under V3-3 structured noise p = 0.20 (field-trigger
parameter, not query-corruption rate), RNG `random.Random(20261221+77)`
sequential over confirmation CSV order (= selection hash order, frozen in
the CSV). Same noisy realisations for all arms. Gold = clean label;
features/scores/thresholds frozen (§4–§6; F2 paired seed §4).
Report per arm (H, H−F2, B, G, R, V3):
- FA_noise|clean-unans; cov_ans_noise; **safe coverage** =
  P(answered ∧ clean-tier(noisy top-1) == 1 | clean-ans);
  selective scope risk under noise = P(clean-unans ∨ clean-tier(top-1)==3
  ∨ empty | answered); answered top-1 clean-Tier-1 correctness;
  answered SVR@5 vs clean best tiers (empty top-5: SVR undefined,
  excluded with count reported);
- noisy AURC/AUGRC (risk = clean-unans ∨ clean-tier(top-1)==3 ∨ empty);
- FA_noise at matched cov_ans_noise ∈ {0.90, 0.95} via score sweep
  (descriptive; G/R/V3 single points);
- clean→stated answerability transitions, realised field-change counts,
  unchanged-query subset results separately.
**Noise hypothesis (falsifiable):** at matched cov_ans_noise = 0.95,
FA_noise(H) ≤ FA_noise(B) − 0.01, and FA_noise(H) < FA_noise(H−F2)
(F2 attribution). Comparable-coverage tolerance for frozen-point
comparison: |cov diff| ≤ 0.02, else matched-coverage sweep governs.

## 9. Falsification criteria

- Operational claim fails if §7 bars 1–3 any missed.
- (d) Added-separation claim (clean): success requires, at matched
  cov_ans = 0.95 on confirmation (score-quantile thresholds, descriptive),
  FA_H ≤ FA_B − 0.01 **and** paired study-cluster bootstrap 95% CI for
  FA_H − FA_B entirely < 0. AURC/AUGRC differences are supporting
  diagnostics only. Otherwise: "added separation not demonstrated".
- Noise claim fails per §8 hypothesis.
- Gate identity (§0.4) must be stated in conclusions regardless of outcome.
Negative results stay with equal prominence.

## 10. Seeds, code freeze, outputs

Base seed 20261221; hashes §3–§4; bootstrap +31; noise +77.
Code `calibration/e2_abstention.py` written and **sha256-frozen before
enumeration stage runs** (hash recorded in §12); stages:
enumerate → fit+calibrate → confirm(+noise) → verify.
Confirmation composition/scores not printed or inspected before confirm
stage. Outputs: `E2-RESULTS.md`, `e2_results.json`, per-query CSVs
(burned/cal/conf/conf_noise), risk–coverage figure (PNG+PDF, H/B clean +
noise). Independent verification script recomputes headline
FA/coverage/AURC from CSVs before reporting.

## 11. What will not be done

No feature/threshold/bar changes after calibration inspection; no
confirmation peeking/n-extension; no pooling burned into confirmation;
no isotonic; no deployment-prevalence claims from enriched mixtures;
no guarantee language; no AURC comparison to v2 0.0117.

## 12. External protocol review disposition

- Codex xhigh (5090): NO-GO v1. Must-fixes adopted: exact-decoder leakage
  (F1 removed, §0.2/§4), F2 identity exclusion + ablation, beta
  monotonicity constraint, CP heuristic relabelling + α = 1/60 exact +
  corrected n, signature/dedup/study reporting, boundary-CI handling,
  gate identity separated from falsification, matched-coverage criterion
  (d) with margin + paired CI, noise metrics/comparability/H−F2,
  code freeze before enumeration, Arm R comparator, decoder assertions,
  study-balanced sensitivity.
- agy xhigh (5090): NO-GO v1. Must-fixes adopted: same leakage purge
  (Option B; clean claim narrowed, noise operationalised §8),
  pseudoreplication/guarantee removal + study-level CP, beta constraint +
  decision-function sorting + extended grid, dedup/per-study cap/
  prevalence labelling + burned-absent sensitivity, noise AURC/AUGRC +
  matched coverage + safe coverage + CSV order + empty-top5 rule,
  §7/§9 alignment + per-construction floors + freeze before calibrate.
  Not adopted: promoting noise to sole primary with noisy training data
  (scope: Bo-approved E2 bars are clean FA/coverage; noise is co-primary
  falsifiable secondary with frozen clean-trained arms — limitation stated
  in results).
- Code freeze (2026-12-17, before enumeration stage): sha256
  `e2_abstention.py` d1d00d2ed4e973ac500dbc5d9cd0fcb6b1a1e7c6c09aff4f2847f2feb08c8483;
  `pivot/common.py` 0cd66aabf46b1494842082fd446a635007e00641243e471c9cb23ff1fc7357da;
  `pivot/v3_exp23_ranking_noise.py` 51d6b5de5b5a789b9a5da7a609aa1a4ad42398505089e90bfd12505d0f22cdd3;
  `pivot/repair2_noise_marginalization.py` 07f4cf35efecdc687d30c89a3fb1c26b94ab94567d13c467d0bd74d59b8cff2c;
  `pivot/exp2346_benchmark.py` 6dd7c0fd2529f75fbc08274d5bb1593888709fd759f9e421e3a7fffad1c63d6d;
  corpus `pivot/data/cmfclearinghouse.csv` e9229433bbcb06340ea4cc3693a1d3474be24a7054a5139f334c3dab644a8cd7.
- Bug-fix amendment (2026-12-17, during first enumerate run, before any
  calibration/confirmation composition was printed or inspected):
  JSON tuple-key crash in stats printing; fixed, outputs deleted,
  enumerate rerun from scratch. New `e2_abstention.py` sha256
  92fe672618d327efad31475e7450fa004442ccad5fe0935a937cbc95a8ce2c54.
  No protocol change.
- Threshold-fallback amendment (2026-12-17, §6, after enumeration counts,
  before any scoring): `e2_abstention.py` sha256
  20474979b5fe159f9223977a38e61d68956dbb635f1bf81d2a4894e35a572f8d.
