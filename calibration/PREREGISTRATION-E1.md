# PREREGISTRATION E1 — Bayesian posterior-predictive PI for temporal CMF prediction

Status: v3, amended 2026-12-17 (EST) after two external protocol reviews
(Codex CLI and agy, both on 5090 xhigh; `review/codex-protocol-review.md`,
`review/agy-protocol-review.md`, both GO-WITH-AMENDMENTS) and BEFORE any
E1 run on real data. v1 preserved at
`review/PREREGISTRATION-E1-v1.md`. Approved by Bo 2026-12-17. Spec:
`../calibration-deep-research.md` Track A and `../calibration-trackA-pi.md`
§5.2/§10. Synthetic-data unit tests are allowed before the run; computing
any E1 outcome on the real corpus is not. Amendment log: §12.

## 0. Honesty label (read first)

The 51 exact-scope temporal pairs are **exploratory-contaminated**: they
informed method selection (DL 0.667/1.069; frozen conformal λ=4.5075…
0.941/4.820; EB pooling 0.784/1.009; variance floor 0.824/1.283; joint bar
coverage ≥0.85 and mean log-width ≤4.0 unmet). Re-running them under this
protocol is a pre-registered *reanalysis*, not confirmation. Fresh seeds do
not decontaminate. A confirmatory claim requires the next eligible unseen
pairs, which do not exist in the current snapshot; §3 secondary populations
enlarge n but are likewise exploratory. No pooled "confirmation" number
across populations will be presented. The design is a publication-year
retrospective reconstruction; historical database availability of records /
adjusted SEs is not established.

Prediction-target audit (code reading, no run): `pivot/common.py:pool`
(study-aggregated DL) sets PI half-width `1.96*sqrt(tau2 + se_mu^2)` — it
predicts a future *true* effect and omits future sampling variance s_new²,
while scoring is against a future *reported* CMF. `pivot/v3_exp1_pooling.py`
adds a typical study variance σ²_typ. E1's primary model includes s_new by
construction; the no-s_new ablation (§6) isolates its contribution. This
mathematical omission is a fact regardless of E1 outcomes; E1 tests whether
the §5.5 variance proxy repairs coverage in practice.

## 1. Question and hypotheses

Does the §5 Bayesian posterior-predictive 95% PI clear the operational bar
on the primary population, and how does it compare pairwise (coverage,
width, interval score) with DL / floored-EB plug-in intervals? Three
conclusion types are kept separate: (1) operational gate pass/fail;
(2) observed paired comparative performance; (3) mechanistic interpretation
(descriptive, from pre-registered ablations; no formal adjudication
thresholds beyond §10).

Mechanistic sub-hypotheses (descriptive):
H-a: part of DL under-coverage is the missing s_new², visible in
bayes_no_snew vs primary and dl_pi vs dl_pi_snew(_integrated).
H-b: τ regularisation/integration gains coverage in DL τ̂²=0 cells,
decomposed by bayes_tau_dl (τ fixed at DL estimate) and bayes_tau_fixed
(τ fixed at posterior median) vs primary.
H-c: cross-scope borrowing and missing-SE handling are quantified by their
ablations; magnitudes reported, not pre-judged "second-order".

## 2. Data (frozen snapshot, do not redistribute)

`pivot/data/cmfclearinghouse.csv`, SHA-256
`e9229433bbcb06340ea4cc3693a1d3474be24a7054a5139f334c3dab644a8cd7`.
Hash-pinned code: `pivot/common.py`
`0cd66aabf46b1494842082fd446a635007e00641243e471c9cb23ff1fc7357da`;
`pivot/repair1_pi_calibration.py`
`5078d5125c9b9a59d9092318382aee629ead19e98523d58fd9a7c1db171a6409`;
`pivot/v3_exp1_pooling.py`
`c0d58b85caa7874e744e9ea3b0c3fb365801bfe33474c4356d8cb77802210438`.
Loading/parsing exactly as `common.py`: record usable iff pubYear present,
0 < CMF ≤ 10; SE = adjusted if present and >0 else unadjusted if present
and >0 else missing (nonfinite/nonpositive treated missing by parser);
log variance v=(se/cmf)². Adjusted SEs embed a quality correction, not
pure sampling error; primary keeps the existing convention for
comparability — stated limitation (§11). No record-level data leave this
machine; external agents see protocol/code/synthetic tests only.

## 3. Temporal pairs (populations, estimand)

Scope keys exactly as `repair1_pi_calibration.py:scope_key`: exact =
(cmName, crash tokens or ALL, severity letters or ALL, intersectionRelated);
crash_inter = (cmName, crash, intersection); treatment = (cmName).
Bank = year ≤ bank_max; test = test_min..test_max. Unit eligible iff bank
contains ≥2 distinct SE-bearing studies (k := that count throughout;
missing-SE bank studies are added by the Bayesian model but do not create
eligibility). One pair per (unit, test study); y = median log CMF over the
test study's test records in the unit. Intervals computed once per unit
from bank data only.
Estimand: performance for future reported studies in historically
SE-eligible units, pair-weighted under the observed future-study frequency
distribution (unit-weighted coverage secondary). No claim for units with
<2 SE-bearing bank studies.

3.1 **Primary**: exact, bank ≤2019, test >2019 (expected 51 pairs/32
units). If pair membership/count does not reproduce, the operational
verdict is suspended until reconciled and documented.
3.2 **Secondary**: crash_inter and treatment, same split (expected
38/25 and 29/16 from prior runs). Descriptive; bars shown for reference.
3.3 **Secondary historical**: exact, bank ≤2014, test 2015–2019.
Era-dependent quantities (SE distribution, EB hyperparameters) estimated
from ≤2014 only. The conformal comparator there uses the frozen λ derived
from this very era and is labelled a contaminated retrospective reference,
not a prospective comparator.
Study-identity audit (pre-registered, reported per population): distinct
test studies; test studies appearing in multiple units; test study IDs
present anywhere in bank-era records and in the same unit's bank; unit
cluster sizes and largest cluster weight. Pairs are retained as defined;
if any same-unit bank/test study overlap exists, a descriptive sensitivity
excluding those pairs is reported. No other populations/cutoffs/min-k.

## 4. Primary criterion, scoring conventions, power

Primary endpoint: pair-weighted coverage and mean log-width of
bayes_hn035 on the primary population. **Operational pass**: coverage
≥0.85 (≥44/51) AND mean log-width ≤4.0, jointly, point estimate, reported
with cluster bootstrap 95% CI (§8). Not a proof true coverage ≥0.85; will
not be worded as one. Width 4.0 = endpoint ratio e⁴≈54.6; passing at
44/51 = 86.3% coverage is not nominal 95% calibration — both stated in
the report.
Conventions: coverage = inclusive unrounded endpoints; width = hi−lo
natural log; centre = predictive median (0.5 quantile of full mixture;
comparators: DL μ, including EB whose centre is the unchanged DL μ
with only SE(μ) recomputed under τ²_used per v3 code); bias = centre − y; interval score = Winkler α=0.05
(width + 40×miss distance); miss distance reported as mean over misses
and over all pairs; width quantiles linear interpolation; DL τ̂²=0 means
exactly 0.0; subgroup cells with n<10 flagged small.
Secondary endpoints: interval score, median/p90 width, miss distances,
unit-weighted coverage, bias/MAE, paired discordant counts (gains/losses/
unchanged hit/miss, units containing discordances) and two-sided exact
McNemar p
(independent-pair reference) for primary vs every other method.
Power honesty (coverage component only, independent-pair binomial;
clustering widens uncertainty; joint-gate probability not claimed):
P(≥44/51)=11% at p=0.784, 49.5% at 0.85, 87% at 0.90, 99.6% at 0.95.
Rejecting p≤0.85 one-sided 5% needs ≥48/51 (power 24% at 0.90, 75% at
0.95). Wilson 95% CIs: 42/51 [0.697,0.904]; 44/51 [0.743,0.932];
48/51 [0.841,0.980]. Two gains/no losses: McNemar p=0.50; five/no losses
p=0.0625.

## 5. Primary model

Per unit c, log-CMF: bank study points y_i ~ N(μ_c, v_i + τ_c²).

5.1 Priors (frozen): τ_c ~ HalfNormal(0.35). μ_c prior from §5.3, else
N(0, 1.5²).
5.2 Predictive: y_new ~ N(μ_c, τ_c² + v_new), v_new integrated over §5.5.
PI = 2.5/97.5 percentiles; centre = median.
5.3 Cross-scope borrowing (moment-matched proxy, approximate): parent
records = bank-era, same cmName, scope key ≠ unit key, **excluding every
study contributing any record to unit c's bank** (study-disjoint; amended
per review #1). Parent points: exactly one per study across all its
eligible sibling records (§5.4 aggregation). Parent model y_j ~ N(μ_p,
v_j+τ_p²), μ_p~N(0,1.5²), τ_p~HalfNormal(0.35). Prior for μ_c:
N(E[μ_p|D_p], Var(μ_p|D_p) + E[τ_p²|D_p]), with
Var(μ_p|D_p)=E[V_p|D_p]+Var(m_p|D_p) over conditional moments (m_p,V_p).
τ_p is parent *study* heterogeneity (within-scope + scope differences +
composition), used as a proxy for scope-mean dispersion; it does not
identify between-scope variance, and shrinkage need not be mild. If
parent **total** studies (SE-bearing or missing-SE) <2 (always at
treatment tier): μ_c~N(0,1.5²), flagged
no-parent. Report per population: parent availability (and how many units
lose it under study-disjoint vs record-only exclusion), prior SD
distribution, centre change vs bayes_no_borrow. No record/study is in
both parent and child likelihoods; the §5.5 global distribution is an
empirical plug-in reusing bank records (not test leakage).
5.4 Bank points / missing SEs: group bank records by study. Study with
≥1 SE record: FE inverse-variance aggregate (y_i,v_i) of SE records
(= common.pool aggregation). Study with CMF records but no SE:
y_j = median log CMF, unknown v_j integrated jointly with (μ,τ).
Working assumption, explicit: v_missing and v_new are independent draws
from LogNormal(a,b²) (§5.5), transporting complete-case aggregate
variances to median-based statistics (missing bank points and test
medians) whose true sampling-variance distributions may differ; (a,b)
parameter uncertainty omitted; missingness may be informative — all
stated limitations. Test-study SEs never used.
5.5 Study-variance distribution: log v ~ N(a,b²), a = mean, b = sample
sd (ddof=1) of log v over all (exact-unit, study) SE-aggregated variances
from records year ≤ bank_max, regardless of unit test eligibility,
**including bank-ineligible (k=1) exact units**.
Prospective and frozen per cutoff. v_median = exp(a); E[v]=exp(a+b²/2)
reported alongside.

## 6. Variants, ablations, sensitivities (all reported; primary fixed)

Primary: **bayes_hn035**.
Child-level ablations (parent prior held at primary unless stated):
**bayes_no_snew** (v_new=0); **bayes_no_borrow** (μ_c~N(0,1.5²), parent
removed); **bayes_complete_case** (child missing-SE studies dropped);
**bayes_missing_plugin** (child missing v_j=exp(a) fixed);
**bayes_tau_fixed** (child τ = primary marginal posterior median;
μ/missing-v conditional posterior recomputed at that τ);
**bayes_tau_dl** (child τ = sqrt(DL τ̂²), conditional recomputed).
Whole-procedure sensitivities (parent+child where applicable):
**bayes_hn020 / bayes_hn050** (τ prior scale both levels);
**bayes_hc035** (HalfCauchy(0.35) both levels, **truncated at τ=2.5**,
removing 8.86% prior mass — heavier-tail-within-range sensitivity only);
**bayes_se067 / bayes_se150** (variance scale ×0.67/×1.5 on parent+child
missing v and v_new); **bayes_se067_missing / bayes_se150_missing**
(parent+child missing v scaled, v_new unscaled; all se067/se150
factors are **variance** multipliers, not SE multipliers);
**bayes_se067_snew / bayes_se150_snew** (v_new only, primary posterior).
Child-level missing-SE ablations leave parent missing-SE studies active
and therefore understate total missing-SE impact if it enters mainly via
parents — stated wherever H-c is discussed.
No post hoc selection; negative results stay.

## 7. Comparators (same pairs, frozen)

- **dl_pi**: study-aggregated DL PI, half 1.96√(τ̂²+SE_μ²).
  Replication target 34/51, width 1.069.
- **dl_pi_snew**: half 1.96√(τ̂²+SE_μ²+exp(a)).
- **dl_pi_snew_integrated**: centre μ_DL, predictive
  N(μ_DL, τ̂²+SE_μ²+v_new), v_new~§5.5 integrated by quadrature (§8);
  quantiles by CDF inversion. Matched target-correction comparator.
- **conformal_lambda451**: dl_pi half × λ, λ=4.50751567976223 exactly
  (stored Repair-1 exact-tier value; "4.51" rounded). Replication
  48/51, 4.820. Secondary tiers descriptive; historical contaminated (§3.3).
- **eb_shrinkage / eb_floor**: exactly v3_exp1_pooling definitions;
  hyperparameters from ≤2014 training banks per tier; half-widths
  1.96√(τ²_used + SE_used² + σ²_typ) with τ²_used = shrunk
  (w·τ̂²+(1−w)·prior median, w=k/(k+2)) resp. floored
  (max(τ̂², p25 of positive training τ̂²)); σ²_typ = median training
  study variance. Replication exact: 0.784/1.009, 0.824/1.283.
Comparators use SE-complete bank points only, as originally defined.
EB centre is the unchanged DL μ (v3 code recomputes only SE(μ) under
τ²_used); EB training banks are all ≤2014 units with k≥2 at the tier,
not conditioned on later test studies (verified in v3 code).
Comparator replication mismatch (hits not exact, or mean width off by
>0.002 from targets above) suspends the operational verdict until
reconciled, same as §3.1 pair mismatch.

## 8. Computation (grid + importance integration; deterministic CDF)

bayesmeta/Stan not installed; low-dimensional model ⇒ grid over τ +
analytic μ + Monte Carlo over missing v is exact-up-to-quadrature/MC and
more reproducible than MCMC here. Frozen numerics:
- τ grid: G=480 **points** including endpoints, u=linspace(0,1,G),
  τ=2.5·(exp(3u)−1)/(exp(3)−1)
  (spacing ≈0.0008 at 0, ≈0.016 at 2.5); trapezoid weights in τ,
  applied exactly once. HN(0.35) mass >2.5 <1e-11; HN(0.50) ≈5.7e-7;
  HC truncation §6. Trapezoid error on HN(0.35) density ≈+8.5e-6
  (known, test (vi) tolerance set accordingly).
- Marginal likelihood (exact form frozen): μ prior N(m0,V0); for grid
  τ_g and missing-v draw r, d_i=v_i^(r)+τ_g² over all points,
  V=(V0⁻¹+Σd_i⁻¹)⁻¹, m=V(m0/V0+Σy_i/d_i),
  L_gr ∝ √(V/V0)·Πd_i^(−1/2)·exp(−½[(m−m0)²/V0+Σ(y_i−m)²/d_i]).
  Joint weights w_gr ∝ q_g·p_τ(τ_g)·L_gr, single normalisation over all
  (g,r); log-scale evaluation; one independent v per missing study per
  draw; same draw vector across τ grid; no extra lognormal density
  factor (draws are from that prior). Normalising per-draw then
  averaging is incorrect and prohibited.
- Missing-v draws: R=1024 base standard normals per (unit, component),
  layout (R, M) with missing studies sorted by study ID, from keyed
  substreams (below), transformed per config (common random numbers
  across matched variants). ESS over draws, W_r=Σ_g w_gr,
  ESS=1/ΣW_r², child and parent separately, reported only where M≥1
  (min/median, escalation counts, post-escalation ESS<128 counts).
  Escalation: while ESS<128 and R<32768, R←min(32768, 8R) then 4R
  (1024→8192→32768; same substream, earlier draws identical).
  Hard floor: primary-population child or parent ESS<64 at R=32768 for
  the primary config ⇒ computational failure, invalid run, no pass.
  Secondary populations: ESS<64 flagged in report.
  bayes_tau_fixed/bayes_tau_dl use exact deterministic μ-grid
  integration at fixed τ (missing v factorises conditional on μ,
  31-node GH over log v; μ grid ≥1601 points, centre±max(3,14·sd_approx), expanded until boundary mass <1e-7)
  because conditional importance-sampling ESS at τ=0 can collapse to
  ~1 (synthetic-verified); row ESS reported for transparency only.
- Predictive quantiles by deterministic CDF inversion, no predictive
  sampling: F(x)=Σ_gr w_gr·E_vnew[Φ((x−m_gr)/√(V_gr+τ_g²+v_new))],
  E_vnew by 31-node Gauss–Hermite over log v (v_new=0: single node;
  node-count accuracy checked in synthetic tests vs 41 nodes).
  Mixture components: if N_comp≤S, exact weighted CDF (no resampling);
  else reduced to S=2048 by systematic resampling, (g,r) flattened
  C-order (g outer, r inner), thresholds (u0+arange(S))/S with
  u0=rng.random() from keyed substream (common across matched variants;
  identical model inputs ⇒ identical intervals, incl. no-parent
  primary=no_borrow). Bisection to endpoint tolerance ≤1e-5.
  τ posterior median = step quantile min{τ_g: Σ_{j≤g}W_j≥0.5}.
- RNG: numpy PCG64; substream seed = first 8 bytes little-endian of
  SHA-256 of UTF-8 string "20261217|{population}|{tier}|{unit_str}|
  {component}", unit_str = scope-key parts joined by "|"; components:
  child_missing, parent_missing, component_selection. Bootstrap clusters
  sorted lexicographically, seed 20261218; refinement seed 20261219.
  Processing-order invariant.
- Refinement check (primary population, primary variant): G=960 points,
  R=8192 base (ESS escalation to 32768 as above), S=8192, 61-node
  Gauss–Hermite, refinement substreams; compare per-unit lo/median/hi
  and hit indicators. Trigger: any hit differs OR
  max(|Δlo|,|Δmedian|,|Δhi|)>0.002. If triggered: rerun **all**
  primary-population Bayesian variants at refined settings (preserving
  CRN/posterior sharing), those become the reported primary-population
  numbers (main shown alongside), and run one stability check of the
  primary variant at G=960, R=32768 base, S=16384, 61-node GH, seed
  20261220; if that still differs from refined by trigger criteria,
  declare numerical instability and no operational pass. Otherwise main
  numbers stand and agreement is reported.
- Cluster bootstrap: resample units with replacement, same multiplicities
  all methods, pair-weighted statistics with replicate denominator
  (Σb_c h_c / Σb_c n_c), 10000 reps, percentile 95% CIs for coverage/
  width/IS and paired diffs primary vs every other method. Inference
  conditional on frozen bank. Sensitivity: connected components of
  unit–test-study graph as clusters (same procedure), primary population,
  with component count and effective component count 1/Σ(n_C/N)²
  reported (few components ⇒ those CIs anti-conservative, flagged).
  Effective unit clusters 1/Σ(n_c/N)² reported.
- Computational failure on any pair ⇒ invalid/incomplete run, no
  operational pass declared; failure reported, pair not dropped silently.

Synthetic unit tests before real run (must pass):
(i) known-v posterior predictive vs brute-force 2-D (μ,τ) grid, fixed
v_new: quantiles ≤0.005; (ii-a) large-k τ≈0, constant v_new: width
within 0.03 of 3.92√v_new, centre within 0.02 of sample mean;
(ii-b) Gauss–Hermite v_new CDF at b=2.0 and b=3.0, τ≈0/tiny V, vs
101-node GH: quantiles ≤0.002 (raise node count if failed);
(iii) predictive variance identity Var_reported − Var_latent = E[v_new]
within 1e-9 via mixture moments, and width monotonicity in a controlled
symmetric case; (iv) one missing-SE study vs independent 1-D quadrature
over log v (joint with τ grid): quantiles ≤0.01; (v) parent moments vs
brute-force grid within 0.005; (vi) grid integrates HN(0.35) density to
1−tail within 2e-5, and G=960 error <3e-6 (≈4× reduction);
(vii) identical inputs ⇒ identical intervals; (viii) dl_pi comparator
formula exact on synthetic pair; (ix) ESS formula and escalation CRN
(first draws identical after escalation) on synthetic missing-SE case.

## 9. Subgroups (descriptive only)

Primary population by bank k (2 / 3–4 / ≥5, SE-bearing), DL τ̂²=0 vs >0,
any missing-SE bank study vs none, parent vs no-parent. n, units,
coverage/width/IS for bayes_hn035, bayes_no_snew, bayes_tau_fixed,
bayes_tau_dl, bayes_no_borrow, bayes_complete_case, bayes_missing_plugin,
dl_pi, dl_pi_snew_integrated, eb_floor. n<10 flagged, not interpreted.

## 10. Falsification / interpretation rules

- Operational failure: ≤43/51 hits or mean width >4.0 ⇒ bar failed.
- Severe operational shortfall: ≤38/51 (binomial tail at p=0.85 ≈0.035,
  independent-pair reference only).
- Simpler-method rule: if any non-Bayesian comparator (dl_pi, dl_pi_snew,
  dl_pi_snew_integrated, eb_shrinkage, eb_floor) has hits ≥ primary hits
  AND mean width ≤ primary AND interval score < primary (unrounded, same
  pairs), report recommends the simpler method; likewise if a simpler
  comparator clears the operational bar while primary fails.
- Mechanistic language: ablation hit/width/IS differences reported as
  observed decompositions on these pairs; no claim that a mechanism
  "explains" historical undercoverage beyond that. If s_new ablations
  show no gain, the §5.5 proxy (not the target-mismatch fact) is judged
  inadequate.
- Prior fragility: |hits(hn050)−hits(hn020)| ≥4 (7.84pp net) ⇒ labelled
  prior-sensitive; discordant counts reported either way.

## 11. Limitations declared in advance

Exploratory-contaminated pairs; n=51 power; adjusted-SE convention;
median-outcome variance proxy and (a,b) plug-in; informative missingness
possible; moment-matched borrowing proxy; HC truncation; temporal drift /
non-exchangeability unmodelled; within-study dependence handled only by
aggregation; publication-year reconstruction; cluster bootstrap with
~32 clusters approximate, cross-unit test-study dependence addressed only
by component sensitivity.

## 12. Amendment log

- v1 (2026-12-17): initial protocol before external review / any run.
- v2 (2026-12-17): after Codex xhigh protocol review
  (`review/codex-protocol-review.md`, GO-WITH-AMENDMENTS; 3 blockers,
  16 major/minor findings). Verified issues addressed: study-disjoint
  parent (#1); parent proxy interpretation + total-variance formula +
  reporting (#2); explicit missing-v working assumption + separate
  missing/s_new SE sensitivities (#3); empirical-reuse wording, sd
  convention (#4); historical conformal labelled contaminated, exact λ
  (#5); study-overlap audit + reconstruction wording (#6); estimand/k
  definition (#7); exact marginal-likelihood equations (#8);
  deterministic CDF inversion replacing predictive sampling, ESS +
  escalation, refinement rule (#9); finer near-zero grid, HC truncation
  quantified (#10); synthetic tests replaced with valid assertions
  (#11); keyed RNG substreams/common random numbers (#12);
  dl_pi_snew_integrated comparator, EB formulas stated (#13);
  bayes_tau_dl + tau_fixed conditional definition + subgroup contrasts
  (#14); bayes_missing_plugin, child-level ablation definitions, prior/SE
  sensitivity scope (#15); three conclusion types, simpler-method rule
  (#16); component-cluster bootstrap sensitivity, dependence reporting
  (#17); severe-shortfall wording, discordant/McNemar reporting (#18);
  scoring conventions, failure/replication rules, hash pinning (#19).
  No finding was rejected; #9's 1e-4 endpoint target adopted as
  bisection tolerance 1e-5 with refinement decision threshold 0.002
  (component-reduction error dominates bisection error).
- v2.1 (2026-12-17, pre-run, compute sizing on synthetic timing only):
  R base 2048→1024, S 4096→2048, Gauss–Hermite 21→15 nodes; ESS
  escalation and the G/R/S refinement check (which can override primary
  numbers) unchanged, so numerical error remains bounded by that check.
- v3 (2026-12-17): after agy xhigh protocol review of v2
  (`review/agy-protocol-review.md`, GO-WITH-AMENDMENTS; 3 blockers).
  Addressed: grid test (vi) tolerance 1e-6→2e-5 with G=960 reduction
  check, G pinned as points (#1; synthetic run confirmed error
  +8.49e-6, other tests passed); refinement trigger incl. median,
  41-node GH, all-variant refined rerun preserving CRN, second
  stability check before any pass (#2); ESS escalation
  1024→8192→32768 with hard floor ESS<64 = computational failure on
  primary population, ESS reporting restricted to M≥1 (#3; exact
  deterministic 2-D integration alternative noted, not adopted —
  escalation+floor bounds the risk at far lower implementation risk);
  §5.5 includes k=1 units explicitly (#4); parent threshold = ≥2 total
  studies (#5); EB centre = unchanged DL μ, comparator replication
  suspension, EB training banks not test-conditioned (#6);
  resampling/RNG/median conventions pinned (#7); test (ii) split,
  GH accuracy test at b=2/3, tolerances, ESS/CRN test (#8);
  child-level missing-SE qualification, variance-multiplier wording
  (#9); simpler-method rule extended, component effective count,
  two-sided McNemar (#10).
- v3.1 (2026-12-17, pre-run): after Codex xhigh code review
  (`review/codex-code-review.md`, FIX-FIRST). Fixes: verdict states
  PASS/FAIL/SUSPENDED/INVALID gated on hash verification, pair
  membership vs `pivot/results/exp1_pairs.csv`, uniqueness, and
  comparator replication; ESS hard-floor failures accumulate across
  main/refinement/stability stages; fixed-τ μ grid expands until
  boundary mass <1e-7 with adaptive spacing (counterexample regression
  test added); parent posteriors pre-escalated for all prior configs
  before moments (order invariance, accurate ESS snapshots); row ESS
  from log-likelihoods, finite/ordered quantile validation,
  allow_nan=False JSON; memory chunking over (τ, draws) and lazy
  configuration construction; canonical component IDs; explicit
  finite-v predicate; simpler-method rule restricted to the five §10
  comparators and evaluated after validity; per-population overlap
  sensitivity/borrowing diagnostics; comparator GH frozen at 31 nodes
  across refinement, integrated-comparator median exactly μ.
- v3.2 (2026-12-17 20:20 EST, Bo request, pre-run): §14 Dai-style
  same-task comparator amendment (point prediction, constructed-interval
  sensitivities, thin-evidence/flag rates, fair-labelling statement).
  Main criterion unchanged.
- (Post-run changes, if any, labelled post hoc with both versions.)

## 13. Deliverables

`calibration/E1-RESULTS.md` (Chinese summary vs bars + full tables),
`calibration/results/e1_results.json`, `calibration/results/e1_pairs.csv`
(per-pair intervals/coverage all methods; derived quantities + unit/
test-study ids only), code `calibration/e1_bayes_pi.py` + synthetic
tests, reviews under `calibration/review/`.

## 14. Dated amendment — Dai-style same-task comparator (2026-12-17 20:20 EST)

Added at Bo's request BEFORE any E1 run and before seeing any Dai-style
result on these pairs. Main criterion (§4) unchanged; this is a secondary
descriptive comparison, no pass/fail vs Dai.

Fair-labelling statement (must accompany all Dai-style numbers): the 67%
figure is **our** reference DL PI coverage; Dai et al. make no CI/coverage
claim (SE enters their retrieval only as weight 1/(1+10·SE); compact
reranker cards strip SE/CI/method/year; no interval is emitted). The
comparison is therefore "same temporal prediction task: point prediction
and uncertainty expression", **not** an accusation that a Dai interval
failed. Dai-style here is a reimplementation approximation following
`../head-to-head/PREREGISTRATION.md` §4 (approximations A1–A4 there);
their fine-tuned LLM, query set and weights are not public, so no number
is Dai et al.'s performance. Their learned empty-set abstention cannot be
reproduced by the substitute and is not evaluated here.

14.1 Representative-record selection (frozen). Primary **dai_exact**:
candidate pool = bank-era records in the exact unit with usable CMF
(same evidence access as our pooling; context = 1 for all).
Retrieval score = (1−CMF)·(stars/5)·1/(1+10·SE), stars missing → 0,
SE missing → factor 0.5 (head-to-head A2 convention); Top-30 pool
(ties: record index); rerank within pool by card-visible fields only:
(1−CMF)·(stars/5) (ties: record index). Point prediction = log CMF of
top reranked record. Sensitivity **dai_broad**: pool = all bank-era
records with same cmName any scope; context factor 1.0 exact scope,
0.6 same crash+intersection different severity, 0.4 same intersection
only, 0.2 otherwise (declared approximation); retrieval/rerank as above
with context multiplied in. Sensitivity **dai_exact_retrieval**:
representative = top retrieval record (SE visible, no rerank).
14.2 Point metrics (primary population; secondary tiers descriptive):
log-CMF MAE, bias (centre−y), median absolute error, RMSE for dai_exact
vs bayes_hn035 predictive median (and DL μ for reference); paired
per-pair absolute-error differences with unit-cluster bootstrap 95% CI
(same bootstrap as §8). No superiority claim beyond these pairs.
14.3 Intervals: Dai-style emits **no interval ⇒ coverage not applicable**
(primary declaration). Constructed-interval sensitivities, labelled
not-Dai-output: (a) **dai_exact_constructed_se**: representative log CMF
±1.96·(se/cmf) using the record's own SE (oracle: card strips it), or
±1.96·√v_median if SE missing; (b) **dai_exact_typical_se**:
±1.96·√v_median for all. Coverage/width/interval score vs Bayesian PI
reported under that label only.
14.4 Thin evidence and uncertainty flags. Thin (primary) = bank
SE-bearing studies k=2 (minimum eligibility); secondary thin = k≤3.
Report share of pairs/units thin. Uncertainty-flag rates overall and by
thin/non-thin: ours = Bayesian 95% PI includes log CMF 0 (CMF=1);
Dai-style substitute = 0 by construction (no flag mechanism; learned
abstention not reproduced — not evidence about Dai model abstention);
constructed flag = dai_exact_constructed_se interval includes 0.
Point MAE by thin/non-thin for dai_exact and bayes_hn035.
14.5 What this can/cannot show. Can: on identical later-study targets,
whether pooling+predictive uncertainty beats single-record
benefit-rewarding selection in point error and expresses uncertainty
where evidence is thin. Cannot: Dai model quality on their query task,
their abstention, or any interval-calibration claim about Dai et al.
