# Selective Abstention and Mixed Separability

Part of the code, protocols, and aggregate results accompanying
*Selective Abstention and Mixed Separability: Operating Characteristics of
Evidence-Gated Countermeasure Selection from the FHWA CMF Clearinghouse*
(M-TRAIL, University of Maryland, College Park, 2026).

How often does crash evidence support a choice of countermeasures? The
evidence-gated selector (ADMIT/S0) requires a Tier 1-rule match to the stated
diagnosis (the prespecified tier rule of the paper — partial crash-type
overlap can suffice, and roadway/area/traffic control need only be
non-disjoint; Tier 1 is not identity on all six fields), at least two studies
with usable standard errors, and a pooled 95% confidence interval below one.
It returns an unranked shortlist or abstains with a typed reason
(`ABSTAIN-SCOPE` / `ABSTAIN-EVIDENCE`).

## Headline results (paper, 2026-12-17 version)

- In a fixed retrospective sample of 193 anchor queries from 110 studies
  (the planned exclusion of all v3 recovery anchors was not achieved as
  implemented — the exclusion redraw used historical seed 20261217 rather
  than v3 seed 20261218 — so overlap with the v3 recovery set is unknown),
  192 had a Tier 1 treatment. S0 returned candidates for 134/192 (69.8%,
  95% CI [0.623, 0.772]) and at least two options for 55.7%. It abstained for
  insufficient evidence on 58 queries and for lack of a Tier 1 treatment on
  one (H4 met).
- Of 1,209 displayed pairs, 349 (28.9%) shared a study and were excluded.
  Among the remaining 860 pairs, 55.5% were separable at 1.96 standard
  errors. The low-separability hypothesis (H1) was **inconclusive** (wider
  scenario-cluster CI [0.498, 0.598]; neither the support nor the
  falsification criterion was met, the latter missed by 0.002; 71 studies
  is the pre-exclusion count). No safe-to-shortlist or safe-to-exclude
  claim is made; erroneous exclusion against independent human applicability
  judgments is unmeasured.
- Under simulated miscoding of 189 unanswerable scenarios, false acceptance
  was 0.285 for the Tier 1 gate alone and 0.0038 for S0, at a 40.4-point
  cost in originally answerable coverage (H2, an operating-point quantity,
  not noise detection; the reported interval [0.252, 0.312] is a
  study-cluster interval as implemented — the prespecified
  scenario-cluster analysis was not verified).
- Mechanism-rule gates (ablations, not in the online selector): the blind
  fail-closed HYB gate failed overall (recovery Hit@5 0.1275 below the
  0.130 criterion; disclosure criterion unmet) — catastrophic false
  exclusion under the implemented predicate was 346/1,200 (28.8%,
  one-sided 95% Wilson upper bound 31.0% vs the 1% reference; the stricter
  preregistered event is unidentified, count between 0 and 346).
  The developmental fail-open KE gate reached 4–5/1,200 (0.33–0.42%) with
  plain exclusion of 10.6–10.7% (hypothesis-generating). Both use the same
  implemented catastrophic-FE predicate (at least one Tier 1 treatment under
  the reference selector, none admitted Tier 1; denominator all 1,200
  recovery queries); the HYB preregistration stated a stricter definition
  whose count cannot be recovered from saved per-query outputs.
- Temporal interval coverage: the original DerSimonian–Laird prediction
  interval covered 34/51 later-study medians; distribution integration
  covered 46/51 in exploratory reanalysis. The preregistered Bayesian
  posterior-predictive check (48/51) is formally INVALID under its frozen
  numerical-stability gate. No calibration PASS is claimed.

An earlier historical study in this repository (five-axis bench, `bench/`,
`docs/RESULTS.md`) was titled *Safe to Exclude, Not Yet Safe to Rank*; that
title and its claims are superseded by the paper above. The historical
runner and results are retained for provenance.

## What is in here

- `shortlist/` — S0 shortlist experiment: preregistration (with amendments),
  manifest, runner, aggregate dev/confirm results (H1/H2/H3/H4/H5).
- `pivot/` — shared core modules used by the experiment scripts (tier rule,
  pooling, confidence score, query builders, noise models). The tier function
  returns the tier only; it emits no reason codes.
- `calibration/` — E1 temporal prediction-interval and E2 abstention
  experiments: preregistrations, results, audits, aggregate JSON.
- `expert-system/` — HYB blind rule gate (preregistration, rules, audits,
  runner, aggregate results) and `ke-pilot/` (developmental fail-open KE
  pilot: rules, preregistration, results, runner).
- `head-to-head/` — Dai-style deterministic retrieval comparison
  (preregistration, runner, aggregate results). These are local
  approximations, not Dai et al.'s model.
- `bench/`, `scripts/`, `tests/`, `examples/` — historical five-axis bench
  and synthetic smoke tests (no Clearinghouse values).

## Data and reproduction boundary

The FHWA CMF Clearinghouse bulk file is **not** redistributed (its download
page states no redistribution licence; see [DATA_RIGHTS.md](DATA_RIGHTS.md)).
Per-query outputs that embed Clearinghouse record values are likewise not
included. To rerun the experiments, download the snapshot yourself, verify
its SHA-256 against DATA_RIGHTS.md, and point the code at it:

```bash
export CMF_CSV=/path/to/cmfclearinghouse.csv
python3 shortlist/run_shortlist.py --help
```

This archive does not support full replay of every result in the paper.
It contains part of the code, protocols and aggregate results; independent
recomputation requires the historical snapshot above and rebuilding
intermediate files first (e.g. run the E2 enumeration in
`calibration/e2_abstention.py` to generate the burned/cal/conf files before
the shortlist runner, and generate `pivot/results/exp1_pairs.csv` via
`pivot/exp1_temporal.py` before the E1 analysis). The full historical run
environment, some protocol files, narration prompts, scoring lexicon,
model outputs, manual-reading records, and revised-prompt/second-model
narration aggregates are not included; narration counts in the paper are
author-reported aggregates. KE hard-set coverage figures are saved-output
values retaining A2-slice abstentions, not recomputations with that block
removed. Known archive defect corrected in v1.0.1: the E1 checker pinned a
`common.py` hash from before an environment-variable fallback was added
and read a fixed data path; it now follows `CMF_CSV` and accepts both the
frozen and archived `common.py` hashes (the historical E1 INVALID verdict
was a numerical-stability failure, not this hash issue).

Smoke test on synthetic data (no download needed):

```bash
python3 -m unittest discover -s tests -v
python3 scripts/run_bench.py --synthetic
```

## Licence

MIT (see [LICENSE](LICENSE)) for code, documentation, synthetic example
data, and aggregate results. It does not cover FHWA CMF Clearinghouse data,
which are not included.
