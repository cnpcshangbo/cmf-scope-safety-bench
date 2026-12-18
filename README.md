# CMF scope-safety test bench

How reliably can software select road-safety countermeasures from the FHWA
Crash Modification Factors (CMF) Clearinghouse? The reference selector
excludes out-of-scope treatments by construction under the tier definitions
it shares with the scorer. Engineer agreement with those definitions remains
untested. Abstention on unanswerable queries is an empirical result and can
fail on new queries. The study has yet to establish reliable ranking.

This repository accompanies *Safe to Exclude, Not Yet Safe to Rank*
(M-TRAIL, University of Maryland, College Park, working draft, 2026).
The runner executes **axes 1–4**. A separate function checks narration
against evidence-card inputs for axis 5.

## The five axes in the historical study

| # | Axis | Question | Headline result on the study snapshot |
|---|---|---|---|
| 1 | Scope safety | Does the shortlist contain treatments studied for a different crash problem? | Rule-style and text-retrieval selectors put an out-of-scope treatment in 26–36% of top-five slots and answered every unanswerable query. The reference selector excluded all Tier-3 treatments. |
| 2 | Temporal calibration | Does a nominal 95% prediction interval cover later studies? | No. Coverage is 0.667. A frozen inflation factor restores coverage to 0.941 only by widening the interval to a ~124-fold range, too wide to separate treatments. |
| 3 | Abstention | Does the system stay silent when evidence is thin? | At the registered threshold the reference selector answered 84% of queries. Observed false accepts were 0/120 and 0/121 on a fresh seed. |
| 4 | Diagnosis noise | What if the diagnosed crash problem is miscoded? | The system confidently answers the wrong diagnosis. Top-five overlap falls to 0.382 at 30% field perturbation while abstention barely moves. Repairs help, and each one fails its pre-registered bar. |
| 5 | Narration faithfulness | Does a generated brief stay inside its evidence card? | Card-locked narration: 0/120 briefs with untraced numbers vs 24/120 unconstrained; benefit-claim violations 8.7% vs 62.5% (lexicon-measured, manually audited). |

A sixth diagnostic, retrievability, is reported alongside: ranking by
interval precision alone selects precise nulls (88.5% of top-five slots are
single-study, median pooled CMF 0.97). Replication-first ordering recovers
much of the loss (Hit@5 0.047 → 0.130, fresh-seed confirmed) and still trails
a popularity baseline. Aggregate tables are in
[docs/RESULTS.md](docs/RESULTS.md); per-query outputs are not redistributed
because they embed Clearinghouse record values (see
[DATA_RIGHTS.md](DATA_RIGHTS.md)).

## Quickstart

No third-party packages. Python 3.9 or later.

```bash
# Smoke test on synthetic data (no download needed)
python3 -m unittest discover -s tests -v

# Run axes 1–4 on synthetic records
python3 scripts/run_bench.py --synthetic

# Run axes 1–4 on your own Clearinghouse CSV
# (instructions and rights notes in DATA_RIGHTS.md)
CMF_CSV=/path/to/cmfclearinghouse.csv python3 scripts/run_bench.py --seed 20261217
```

The CLI reports scope metrics, Hit@5, pooled prediction-interval coverage,
abstention at a fixed 0.50 threshold, and diagnosis-noise results. The
historical TF-IDF comparator, interval calibration variants, area under the
risk–coverage curve (AURC), bootstrap analyses, and narration experiment
are outside this run. For one brief, call
`bench.axes.narration_checks(brief, allowed_numbers, supported)` with the
numbers and benefit verdict from its evidence card.

`examples/synthetic_records.csv` contains the 17 fields used by the bench,
a subset of the 183 fields in the study export. Each synthetic study has
one publication year. The generator includes replicated treatments and
deliberate "lures" with low CMFs and five stars in a different crash scope.
The smoke tests check that ranking by lowest CMF can return out-of-scope
records and that the reference selector excludes them.

## What is in here

- `bench/core.py` implements the record model, reference selector and
  comparators. `tier_of` returns an integer only (1 exact, 2 broadened,
  3 rejected). It supplies no rejection reasons. The reference selector
  excludes Tier 3 and pools ln CMF within studies before applying
  DerSimonian–Laird random effects across studies. Its ranking uses neither
  popularity nor estimated benefit. Comparators include the benefit-weighted
  pilot, context scoring with and without counts, lowest CMF, highest star
  rating and Numetric-style Boolean rules.
- `bench/axes.py` generates queries, scores axes 1–4 and Hit@k, and provides
  the lexical narration checker. Each query holds out the entire anchor
  study. For axes 1 and 3, ordinary anchors with no remaining Tier-1 treatment
  are counted in `n_excluded_no_tier1` and excluded from scoring. Deliberately
  unanswerable queries remain in the false-accept and coverage denominators.
  Only `v2` abstains (below the 0.50 confidence threshold); comparators have
  no abstention threshold and answer whenever their ranking is non-empty.
  `svr_at_k`, `hit_at_k`, and `tradeoff_recall` are answered-only metrics
  computed over answered answerable queries (abstained queries receive no
  credit and are tracked via `n_answerable_answered`, `coverage_answerable`,
  and overall `coverage_answered`).
  Axis 4 uses the noisy diagnosis to decide whether to answer and the original
  diagnosis to score each returned treatment's best available tier.
- `bench/synthetic.py` generates the deterministic synthetic corpus.
- `docs/PREREGISTRATION-TEMPLATE.md`: the template used to register axes,
  bars, and seeds before running. Fill it in before you look at outcomes;
  anything decided after seeing outcomes is labelled post-hoc and needs a
  fresh seed.
- `docs/RESULTS.md`, `results/summary_tables.csv`: aggregate results from
  the study, failures included.

## Reproducibility

- Study snapshot: 10,178 records, 183 fields, 603 studies, 1,290 treatments.
  Only 549 records carry an adjusted standard error; 35.2% have no usable
  standard error at all. SHA-256 of the snapshot CSV:
  `e9229433bbcb06340ea4cc3693a1d3474be24a7054a5139f334c3dab644a8cd7`.
  External review on 2026-12-17 matched this hash to the September 15, 2026
  release. A different hash identifies a different snapshot.
- The runner uses `--seed` (default 20261217) for synthetic generation and
  query sampling. Diagnosis noise uses `seed + 4` (default 20261221).
  The historical confirmation round used base seed 20261218.
- The CSV isn't in this repository. [DATA_RIGHTS.md](DATA_RIGHTS.md)
  explains why, and where to get it.

## Limitations, stated plainly

This bench is a research instrument, not a deployment-ready selector, and
the study it comes from is not yet a submission-ready paper. External review
returned NO-GO for submission as framed, twice; the failures above are part
of the record, not edited out. Known limits:

- Scope labels come from the same tier definitions the reference selector
  enforces, so its zero scope-violation rate validates the implementation
  and exposes baseline leakage. It doesn't show that engineers agree with
  the tiers. A blinded engineer study is designed but hasn't been run; no
  engineer has used this tool.
- Intervals under-cover (axis 2), ranking by precision selects precise
  nulls, and diagnosis noise is absorbed badly (axis 4). Partial-pooling and
  evidence-state variants improved width and retrievability and still missed
  their registered bars on coverage and false accepts.
- Narration checks are lexical. In the study, flagged cases were audited by
  hand; the lexicon produced false positives, which were reported rather
  than tuned away.
- The Numetric-style comparator approximates the vendor's rules. The
  released bench fixes tier attribution by scoring the selected record
  and fixes trade-off joins by requiring a specific crash type disjoint
  from the query. Comparator results will differ slightly from the
  historical study tables, which retain the original figures.
- The study flagged a possible transcription error in one Clearinghouse
  record. The discrepancy remains unresolved and the source data are unchanged.

## Citation and license

See [CITATION.cff](CITATION.cff). The [MIT license](LICENSE) covers the
code, documentation, synthetic example CSV (`examples/synthetic_records.csv`),
and aggregate results CSV (`results/summary_tables.csv`) in this repository.
It does not cover FHWA CMF Clearinghouse data, which are not included; see
[DATA_RIGHTS.md](DATA_RIGHTS.md).
