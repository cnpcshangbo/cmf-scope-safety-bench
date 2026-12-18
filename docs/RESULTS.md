# Aggregate results from the source study

Aggregate metrics only; no record-level Clearinghouse values. Snapshot:
10,178 records / 603 studies / 1,290 treatments, SHA-256 in
[../DATA_RIGHTS.md](../DATA_RIGHTS.md). Seeds: 20261217 main round,
20261218 fresh-seed confirmation. "Registered" means the criterion was
written down before the run; post-hoc findings are labelled as such.
Machine-readable version: [../results/summary_tables.csv](../results/summary_tables.csv).

**Release note.** These tables preserve the historical study results. The
released bench corrects Numetric-style tier attribution by scoring the
selected record and corrects trade-off joins by requiring a specific crash
type disjoint from the target. Comparator numbers will differ slightly from
these tables. The runner also reports and excludes ordinary queries with no
Tier-1 treatment after holdout from axes 1 and 3, and computes `svr_at_k`,
`hit_at_k`, and `tradeoff_recall` on answered answerable queries only
(alongside `n_answerable_answered`, `coverage_answerable`, and
`coverage_answered`) so abstained `v2` queries are not credited. Its default
query sample differs from the study's stratified sample.

## Axis 1 — scope safety (800 hard-negative queries)

| System | Scope-violation rate @5 | False-accept (unanswerable) |
|---|---:|---:|
| Reference selector (strict tiers) | 0.000 | 0/120 |
| Pilot v1 (benefit-weighted) | 0.083 | — |
| Numetric-style Boolean rules | 0.255 | 1.000 (comparators) |
| TF-IDF text retrieval | 0.364 (0.636 sparse stratum) | 1.000 (comparators) |
| Lowest CMF | 0.916 | — |
| Highest star | 0.985 | — |

Trade-off disclosure recall for the reference selector: 0.721 — 28% of
adverse non-target effects are attached to the treatment but not flagged by
the confidence-interval join. Anchor Hit@5 is the worst of all systems
(0.019 in this query set): safety is bought with retrievability. Tier labels
share the selector's definitions, so SVR = 0 validates implementation and
baseline leakage, not engineer agreement.

## Axis 2 — temporal calibration (bank ≤2019, test >2019; 51 pairs, 32 cells)

Each cell groups records by treatment, crash scope, severity scope and
intersection status. Broad crash or severity scopes use `ALL`. Each bank
needs at least two distinct studies with usable log CMFs and standard
errors. Each later study contributes one median ln CMF per cell, even when
its standard error is missing. Coverage and mean log-width weight each
cell–study pair equally. The runner computes the first row below.

| Interval | Coverage (nominal 0.95) | Mean log-width |
|---|---:|---:|
| Random-effects 95% prediction interval | 0.667 | 1.069 |
| Highest-star Wald | 0.569 | 0.721 |
| Calibrated inflation, frozen λ = 4.51 | 0.941 | 4.820 |
| Partial pooling, EB shrinkage (v3) | 0.784 | 1.009 |
| Partial pooling, variance floor (v3) | 0.824 | 1.283 |

Registered bar for the calibrated interval (coverage ≥ 0.85 and log-width
≤ 4.0) was not met: coverage yes, width no. The calibrated interval spans a
~124-fold range and scores worse than the uncalibrated one on interval score
(5.692 vs 5.181). Partial pooling narrows intervals and improves the proper
score, and still under-covers the 0.85 bar. Verdict: intervals are an honesty
device on this corpus, not a decision device.

## Axis 3 — abstention (risk–coverage)

Scope AURC 0.0117; coverage 0.88 at risk ≤ 0.05. At the registered operating
point (confidence threshold 0.50): coverage 0.84, false-accept 0/120 and
0/121 on a fresh seed. An uncalibrated "fewer than five broad records" rule
never fires. Non-replication AURC 0.0537 declines only modestly, so the
confidence score separates scope risk better than replication risk.

## Axis 4 — diagnosis noise (field perturbation p)

| p | Top-5 Jaccard | Abstention | Clean-scope SVR |
|---:|---:|---:|---:|
| 0.10 | 0.751 | — | — |
| 0.20 | 0.583 | — | — |
| 0.30 | 0.382 | 0.048 → 0.078 | 0.338 |

The registered escalation hypothesis was falsified: abstention barely moves
while the shortlist degrades. Two repairs were pre-registered and run.
Noise marginalization (re-ranking form) met escalation (abstention
0.080 → 0.203) and failed safety and clean-fidelity bars. The v3
confidence-only form under structured confusion noise failed its primary
criteria (abstention gain +0.015 vs +0.10 required; answered-SVR reduction
13.4% vs 30% required).

## Axis 5 — narration faithfulness (120 packets × 2 conditions)

| Measure | Card-locked | Unconstrained |
|---|---:|---:|
| Briefs with untraced numbers | 0/120 | 24/120 |
| Benefit-claim violations (lexicon) | 8.7% | 62.5% |
| Abstention compliance | 20/20 | 12/20 |
| Briefs with invented URLs | 0 | 71 |

Kept negatives: trade-off retention and uncertainty disclosure are equal in
both conditions (30/30), and card-locked narration under-endorses supported
treatments (1/40 in v2; a prompt fix brought this to 39/40 in v3, with the
benefit-claim lexicon bar missed only on manually verified false positives).
Stripped evidence cards collapse the safety properties (trade-off retention
1/6), so card content, not prompt discipline alone, carries them.

## Retrievability diagnostic (dual axis)

| System | Hit@5 |
|---|---:|
| Reference v2 (precision ordering) | 0.047 (fresh seed 0.045) |
| v2.1 replication-first (post-hoc, fresh-seed confirmed) | 0.130 |
| v3 evidence-state + replication-first | 0.156 |
| Context+count (popularity) | 0.193–0.214 |
| Pilot v1 | 0.160 |

Precision ordering is a precise-null detector: 88.5% of top-five slots are
single-study, median pooled CMF 0.97, 23% above 1. The v3 variant meets its
retrievability bar and fails its safety bar (false-accept 18/114 = 0.158 vs
≤ 0.0167 required; trade-off recall 0.646 vs 0.65). No variant beats
popularity on recovery. That is the "not yet safe to rank" half of the title.

## Readiness

NO-GO for submission as a deployment claim, and NO-GO from two rounds of
external review for the paper as originally framed. Open gates: confidence
recalibration for the v3 ranking, interval coverage repair on fresh seeds,
diagnosis-uncertainty handling that preserves shortlist fidelity, and a
blinded engineer study (protocol designed, not run, nobody contacted).
