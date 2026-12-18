# Pre-registration template

Copy this file, fill in every field, and commit it before running the
experiment it describes. Anything decided after seeing outcomes is post-hoc:
label it as such wherever the number appears, and confirm it on a fresh seed
before making a claim.

## Identity

- Experiment name / axis:
- Date registered:
- Data snapshot: source URL, download date, record count, SHA-256 of the CSV
  (see DATA_RIGHTS.md; do not commit the CSV itself)
- Code version (commit hash) at registration:

## Question and hypothesis

- Question in one sentence:
- Hypothesis, with direction:
- What result would falsify it:

## Systems under test

- Selector(s) and exact ranking rules, including tie-breaking:
- Comparator baselines:
- Anything the selector is forbidden to use (e.g. popularity, CMF benefit):

## Queries

- Construction (anchor sampling, holdout unit — whole study, not record):
- Strata and counts, including unanswerable queries:
- Seed(s): query construction / perturbation / bootstrap, with offsets.
  A seed used before is not a fresh seed; say which seeds are fresh.

## Metrics and bars

For each axis you run, write the metric definition and the pass bar before
running. Examples from the source study:

| Axis | Metric | Bar (fill in yours) |
|---|---|---|
| Scope safety | Scope-violation rate in top 5; false-accept rate on unanswerable queries | e.g. SVR = 0; false-accept ≤ 1/60 |
| Temporal calibration | Coverage of nominal 95% prediction interval on later studies; mean log-width | e.g. coverage ≥ 0.85 and log-width ≤ 4.0 |
| Abstention | Risk–coverage curve; coverage and false-accept at the operating threshold | e.g. threshold fixed at 0.50 before the run |
| Diagnosis noise | Top-5 Jaccard, abstention, answered SVR at perturbation rates 0.1/0.2/0.3 | e.g. abstention gain ≥ 0.10 at p = 0.3 |
| Narration | Untraced numbers, benefit-claim violations, abstention compliance; manual audit of flagged cases | e.g. lexicon fixed in advance; false positives reported, not retuned |

## Analysis rules

- Primary vs secondary endpoints:
- Handling of missing standard errors, CMF ≤ 0, CMF > 10:
- Pooling level (within-study aggregation before across-study pooling):
- Deviations from this registration: log each one, with date and reason, in
  the results report. A deviation discovered by external review is still a
  deviation.

## Reporting

- Negative results are reported with the same prominence as positive ones.
- Aggregate tables only in public artifacts; per-query outputs embedding
  record values stay local (DATA_RIGHTS.md).
- State readiness plainly: what would have to change for the verdict to flip.
