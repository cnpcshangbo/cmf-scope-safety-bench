# Preregistration — Evidence-gated unranked shortlist (ADMIT/S0)

Date frozen: 2026-12-17 (EST), before any confirmatory outcome computed.
Approval: Bo, 2026-12-17 20:59 EST. External-agent led; protocol and
results reviewed by external agents (agy + Codex, 5090, xhigh) before
the confirmatory run and after. Spec: `../shortlist-deep-research.md`
+ tracks A–D. Parallel HYB expert-system experiment runs in a separate
directory; no shared files are written by this experiment.

## 0. Claim ceiling (frozen)

This experiment can at most support: "evidence-gated shortlists" as
decision architecture — exclusion + disclosure + abstention +
invariance — superior to a steelmanned Dai-style reimplementation on
non-circular endpoints under frozen parity. It cannot support "safe
to shortlist", ranking correctness, site effectiveness, or engineer
agreement (no engineer adjudication: nobody is contacted in this run;
that endpoint is missing by design and the claim caliber is lowered
accordingly). S0 is v3's Tier-1 benefit block truncated, de-ordered,
fill-ins moved to labeled panels, explicit abstention added — stated
in every report. SVR = 0 for gated arms is a constructional
implementation check, never a finding. Dai-style numbers characterize
our reimplementation, never Dai et al.'s SafeCMF-LLM.

Cap decision (assumption for Bo, stated): display cap 8 family cards
primary; Set@5 (first 5 by the frozen overflow cut) sensitivity for
budget parity with ranked comparators; cap 5/10/unlimited descriptive.

## 1. Frozen inputs

- Corpus: `../pivot/data/cmfclearinghouse.csv`, SHA-256
  e9229433bbcb06340ea4cc3693a1d3474be24a7054a5139f334c3dab644a8cd7
  (10,178 records). Definitions from `../pivot/common.py` and
  `../pivot/v3_exp23_ranking_noise.py` unchanged (tiering, study-
  aggregated DL pooling, evidence states, trade-off join).
- Calibration facts incorporated: E1 Bayesian PI numerically met bars
  but formally INVALID (stability gate); E2 scope gate FA = 0/119 by
  construction, learned abstention head negative. Therefore Gate A
  credit belongs to E2; this experiment claims only Gate B +
  disclosure + resolvability + shortlist endpoints. No P(harm) display
  claim (E1 not passed).
- Seeds: SeedSequence entropy 20261224; streams: anchor sampling 1,
  random-thinning 2, miscoding MC check 3, cluster bootstrap 5
  (B = 2000; B = 10000 for H5). Hash salts: `shortlist-split-v1`
  (study split), `shortlist-order-v1` (display shuffle),
  `shortlist-anchor-v1` (anchor selection within study).

## 2. Query sets

- **Burned anchor IDs** (excluded): v3 hard-negative 800 + recovery
  1,000 anchors (reconstructed deterministically from frozen code) and
  every anchor_idx in E2 burned/cal/conf query files. Hash of the
  burned list recorded in results.
- **Q_A confirmation**: eligible anchors = specific crash type
  (not broad, not "other"), intersection yes/no, anchor treatment in
  ≥2 studies, anchor_idx not burned. ≤3 distinct-scenario anchors per
  study (scenario = crash/sev-broad+sev/inter/road/area/traffic
  signature; selection by SHA-256(`shortlist-anchor-v1`‖idx) order).
  Studies hash-split 80/20 confirm/dev
  (SHA-256(`shortlist-split-v1`‖study) mod 5 = 0 ⇒ dev).
  Quasi-confirmatory label: anchors new; corpus/definitions developed
  on overlapping studies. Anchor study excluded from all arms.
  Answerable = ≥1 Tier-1 treatment exists (anchor study excluded).
- **Q_U census**: all 189 distinct unanswerable scenarios from E2
  cal+conf query files (70+119), fields as recorded. Clean false-
  accept is a theorem check; miscoding enumeration is exact (§5 H2).
- Dev split: debugging + invariant checks only; no bar decisions.
- Pre-freeze census allowed: counts/answerability/support only.
  Evidence states / NE are endpoints, not census outputs.

## 3. Arms (same queries, same exclusions, same budget accounting)

1. **S0 ADMIT cap8** (primary): Tier-1 only; evidence state benefit
   (k_SE ≥ 2 distinct exact-scope studies with usable SE, study-
   aggregated DL 95% CI_hi < 1); severe-K/A demotion: demote to
   specialist panel if a same-treatment record with disjoint-or-broad
   crash scope, severity subset of {K,A} nonempty, CMF > 1.05,
   stars ≥ 3, and log-CI entirely above 1 exists (anchor study
   excluded); Gate A: no Tier-1 treatment ⇒ ABSTAIN-SCOPE; Gate B:
   benefit pool empty after demotion ⇒ ABSTAIN-EVIDENCE (never
   backfill); overflow cut by (k_SE desc, PI log-width asc, label),
   overflow count always reported; display order seeded shuffle
   (membership is the endpoint; order carries no claim).
   Family grouping: exact cmName identity for counting in this run
   (near-duplicate Jaccard grouping deferred; deviation from Track D
   noted, affects slot counting only, membership unchanged).
2. **gate+v3** (honest ranked competitor): abstain iff no Tier-1
   treatment (E2 scope gate); else v3 order top-5 (Set@5 primary
   parity) and top-8 sensitivity.
3. **S6 steelman Dai-style** (primary comparator): `dai_rank` variant
   S6 from `../head-to-head/run_head_to_head.py` unchanged
   (intermediate engineering filter; benefit-weighted retrieval +
   stripped-card rerank; always answers — structural, no abstention
   mechanism in the substitute). Top-5 primary, top-8 sensitivity.
   Never attributed to Dai et al.
4. **Tier2-mixed ablation** (falsification): S0 with Tier-1+Tier-2
   pooled benefit eligibility. Prediction: clean false-accept on Q_U
   returns > 0. Descriptive; if clean FA = 0, tier rationale is wrong
   and must be reported as such.
5. **Matched random-thinning**: per query, 20 seeded draws of a random
   subset of gate+v3 top-5 matched in size to S0's Set@5 display
   (size 0 if S0 abstains); endpoints averaged over draws. Separates
   filtering from returning less.
6. **S0-PI control**: S0 plus predictive harm gate
   P(θ_new > 1) = Φ(μ/√(se_μ² + τ̂²)) ≤ 0.20, and PI_hi < 1 negative
   control variant. Descriptive; prediction: NE collapse for PI_hi<1.
7. **Classifier arm** (§6, locked separately below).

## 4. Invariants (failure = bug; fix, full rerun, deviation log)

I1 Tier-2/3 treatments in S0 main display = 0. I2 non-benefit or
k_SE < 2 in S0 main = 0. I3 clean false-accept S0/gate+v3 on Q_U = 0.
I4 benefit-pool recall = 1 before cap (truncation audit only).
I5 membership invariance: permuting pooled CMF point estimates among
eligible treatments (holding eligibility flags) does not change S0
membership except through the frozen overflow cut keys (k, PI width)
— property test on dev split.

## 5. Hypotheses and bars (H1–H5 per spec; Holm across H1–H3)

Point estimate + cluster-bootstrap 95% CI language; no guarantee
claims. Clusters: anchor study (Q_A), scenario (Q_U).

- **H1 resolvability**: R1 = share of within-S0-display family pairs
  (queries with ≥2 displayed) with |μ_i−μ_j|/√(s_i²+s_j²) ≥ 1.96,
  s = DL se_μ; pairs sharing a contributing study excluded,
  exclusion rate reported; k≥3 stratum sensitivity.
  Supported if UB95(R1) ≤ 0.30; falsified if LB95 ≥ 0.50; else
  inconclusive. (Quantitative content of "not yet safe to rank".)
- **H2 miscoding**: exact enumeration of structured-noise transitions
  (E2 model, p = 0.20: crash confusion groups, adjacent KABCO slip,
  asymmetric intersection flip, modal context replacement — transition
  probabilities as in `structured_noise`) over Q_U census.
  Δ = FA_noise(scope gate) − FA_noise(S0) ≥ 0.05 with LB95 > 0
  (scenario cluster bootstrap over exact per-scenario probabilities).
  Coverage cost under noise reported. Any drop is base-rate shrinkage
  unless shown otherwise; "safe under miscoding" wording prohibited.
- **H3 trade-off disclosure**: TDR_S = flagged share among S0
  displayed slots with adverse non-target ground truth
  (`tradeoff_status` GT/flag definitions unchanged). Bar ≥ 0.65
  point (v3 missed at 0.646); LB < 0.65 ⇒ "partially disclosed"
  wording. Severe-outcome recall descriptive. S6 emits no flags:
  exposure reported, recall is a schema fact (0), not a score.
- **H4 framing**: NE = P(S0 non-empty | answerable, Q_A confirm).
  NE ≥ 0.40 shortlist framing; 0.15–0.40 shortlist + evidence-gap
  map; < 0.15 shortlist framing rejected. Choice coverage P(|S|≥2),
  size distribution, single-item rate, overflow rate reported.
- **H5 held-out retention [support-gated]**: triples = confirm
  anchors (held study = anchor study, packet = query, treatment =
  anchor treatment), Y = median reported CMF of anchor-study records
  for that treatment with CMF present. F = P(surfaced | Y < 1),
  H = P(surfaced | Y > 1.10), surfaced = in S0 Set@5 display vs
  gate+v3 top-5. Support: F_S0 > 0.80·F_gate+v3 and
  H_S0 < 0.50·H_gate+v3 with paired cluster CIs excluding boundary;
  requires ≥30 contributing held studies and ≥20 surfaced triples per
  stratum per arm, else inconclusive-by-design. Temporal optimism
  (pooled μ − log Y among surfaced) descriptive for S0/gate+v3/S6.

Secondary (descriptive, no bars): anchor recovery (in display) S0
cap8/Set@5 vs gate+v3 vs S6 vs random-thinning; SVR@5 constructional
checks; thin-state slot share; abstention taxonomy counts
(ABSTAIN-SCOPE / ABSTAIN-EVIDENCE / answered); erroneous-exclusion
internal decomposition (veto/budget) audit; S0-PI NE; Tier2-mixed
clean FA; Set@5 vs cap8 sensitivity for every primary endpoint.

Kill/falsification rules: H1 falsified ⇒ "not yet safe to rank"
narrowed for well-studied scopes; NE < 0.15 ⇒ shortlist framing
rejected; H3 fail ⇒ no disclosed-trade-offs claim; Tier2-mixed clean
FA = 0 ⇒ tier rationale wrong; invariant failure ⇒ bug protocol (§4).

## 6. Classifier component (locked)

Formulation: factored multi-label selective classification inside
Gate A. Deterministic fields are not learned (scope/tier/benefit
predicates are gates, not features or labels for credit). No
popularity, no CMF-magnitude, no 1/SE leakage features in the primary
arm. Packet-level certification only; per-item probabilities are
never multiplied into a packet claim.

Given E2's negative learned head and temporal support (51 exact-scope
pairs / 32 units), the classifier arm in this run is a locked
diagnostic, not a replacement candidate:

- Task: predict later-study direction (reported CMF < 1) for
  treatment-scope units from de-leaked bank features only
  (mean stars, I², τ̂, adjusted-SE share, completeness/missing-SE
  share, year span, k_all capped — k_SE and CI bounds excluded as
  benefit-predicate decoders; μ excluded as CMF magnitude).
- Model: ridge logistic (λ = 1.0, standardized features), offset
  toward S0-PI statistic logit Φ(−μ/√(se_μ²+τ̂²)) so no-data fallback
  = rule statistic. Comparator: S0-PI statistic with identical
  two-parameter (Platt) recalibration. Split: unit-cluster grouped
  5-fold CV over temporal pairs (E1 exact-scope population);
  features recomputed from bank only (pre-cutoff records).
- Endpoint: Brier skill vs climatology, classifier minus S0-PI.
  Kill rule: upper 95% cluster-bootstrap bound of Δskill < +0.02 ⇒
  classifier killed (rule statistic plus noise). Calibration slope
  outside [0.6, 1.5] ⇒ kill. Support < 30 units or < 10 minority
  events ⇒ inconclusive-by-design, reported as such.
- If killed/inconclusive: S0 stands; classifier reported as negative
  control. Augment/replace claims require engineer labels +
  prospective holdout (future, separately preregistered).

## 7. Analysis rules

Single confirmatory look after protocol review + code/params freeze
(hash recorded). Dev split for debugging only. Holm across H1–H3
familywise α = 0.05 for directional claims; H4 framing tiers frozen;
H5 support-gated. Missing SE: not pooled (thin), no imputation.
Deviations append-only in RESULTS.md. Real numbers only; negative
results stay negative.

## 8. Deliverables

`run_shortlist.py`, `results.json`, `per_query.csv`, `RESULTS.md`,
`PAPER-PATCH-NOTES.md` (EN) + `PAPER-PATCH-NOTES-ZH.md`, external
protocol + results reviews in `review/`.

## Amendment v2 (2026-12-17, after agy + Codex protocol review, before confirmatory run)

Both external reviews: FIX-FIRST. Dev split (39) was run for debugging
before amendment; confirm outcomes not computed. Amendments:

1. **Claim ceiling lowered**: procedural/operating characteristics of
   evidence-gated shortlists on a frozen retrospective benchmark,
   quasi-confirmatory. No S6-superiority claim; S6/S9 descriptive
   under Set@5 parity (cap8 = S0 policy display; Set@5 = primary
   between-arm budget; k=3 sensitivity, sign reversal downgrades).
   S9 arm added. One card = one canonical cmName in every arm;
   near-duplicate eviction noted as limitation (exact-name counting).
2. **Holm dropped** (no valid p-value family as specified). H1/H2/H4
   CIs B=10,000 cluster bootstrap; H1 wider of study/scenario cluster
   CI governs; H3 estimation only; H5 support-gated descriptive
   contrasts. Directional language tied to CIs, no familywise claim.
3. **H2 relabeled** nested operating-point/base-rate quantity (S0
   acceptance ⊆ gate acceptance pointwise; Δ≥0 deterministic).
   Coverage cost on corrupted clean-answerable confirm anchors by
   exact enumeration + matched-random-abstention FA at S0 noisy
   coverage reported. Q_U is E2-reused census; cal/conf split noted.
   Tier2-mixed arm has no Tier-1 gate (its Gate A is Tier≤2
   existence); clean FA>0 predicted; FA=0 wording = "fails predicted
   ablation result on this census", not tier-rationale refutation.
4. **H3 demoted to descriptive internal-linkage estimation**
   (definition-dependent per spec; bar 0.65 retained as reference
   line only, no confirmatory claim). Strict/loose side by side;
   demoted-slot GT decomposition reported.
5. **H5 support gate repaired**: support = denominator strata +
   held studies + comparator surfaced counts; no S0 adverse-surfaced
   minimum. Y scope-matched to packet (crash overlap, severity
   overlap-or-broad, same intersection); neutral Y∈[1,1.10] stratum
   reported via denominators; linear contrasts alongside ratios;
   "held-study log discrepancy" replaces "temporal optimism"
   (no temporal wall in anchor design). S6/S9 F/H descriptive.
6. **Severe-K/A demotion clarified**: log-CI lower bound > 0
   (CMF lower bound > 1); severity nonempty subset of {K,A};
   same-crash narrower-severity harm not captured (limitation).
   I4 benefit recall pre-demotion; demotion count reported.
7. **Classifier**: exploratory diagnostic on burned E1 temporal pairs;
   offset contains μ/se_μ by design (rule statistic), features
   de-leaked only; k_all removed (popularity). Three-way
   kill/inconclusive/signal rule; signal licenses no augment/replace
   claim. Platt recalibration fit on train folds only (cross-fitted
   predictions); standardization inside fold.
8. **Estimands**: H1 pooled-pairs primary + macro query-level
   secondary; support gate ≥30 studies with pairs / ≥50 pairs else
   inconclusive. H4 tier by point estimate, CI reported; unqualified
   shortlist framing also requires choice coverage ≥0.25.
   Zero denominators ⇒ undefined/inconclusive, never 0/1.
9. **Freeze manifest**: SHA-256 of this file, run_shortlist.py,
   burned list, confirm/dev anchor IDs, Q_U fields recorded in
   MANIFEST.json before confirmatory execution. Post-outcome fixes
   preserve original results; confirmatory label does not transfer
   to a rerun on the same confirm set.
10. **Exclusion barrier**: anchor study excluded from tiering,
    pooling, demotion, trade-off join, S6/S9 retrieval (code audit);
    I6 invariant: no displayed slot's contributing studies contain
    the anchor study.
