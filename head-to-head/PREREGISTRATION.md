# Pre-registration: Dai-style head-to-head (Workstream B)

Written 2026-12-17 evening (America/New_York), **before any Dai-style
selector was run on any query**. Approved by Bo ("Dai head-to-head via
public repo"). Nothing in this workstream is published or sent anywhere.
Local Clearinghouse CSV (`pivot/data/cmfclearinghouse.csv`) is used
locally only and is not redistributed; nothing from Dai et al.'s
repository is redistributed either.

## 1. What can and cannot be compared

Paper: Dai et al., *Accident Analysis & Prevention* 239:108799
(DOI 10.1016/j.aap.2026.108799). Repository
`github.com/Dai-BingU/SafeCMF-LLM`, cloned read-only to scratch and
inspected 2026-12-17: single commit
`58f8601722c1e7cb17aca87161c530089f2ed453` ("Initial public project
materials"). Inventory: `README.md`, framework figure (PDF/PNG) and an
example-case PNG, `data/evidence_store.jsonl` (8,844 evidence cards,
~30 MB), `data/release/example.jsonl` (exactly **one** training record,
`v3_query_0023`, 30 candidates, 3 reference recommendations),
`data/release/README.md`, `data/release/manifest.json`
(`full_training_set_included: false`, `test_set_included: false`;
2,935 queries total = 2,635 train / 300 test). **No code, no query set,
no model weights, no licence file.** Absent a licence, reuse rights are
unstated: the repository is treated as read-only reference only.

Consequence, stated in every output: a head-to-head against Dai et
al.'s fine-tuned model on their 300 test queries is **not reproducible
from public artifacts** (query set/weights requested by email
2026-12-17, no reply as of this writing). What is run here is a
**Dai-style reimplementation** of the published pipeline shape on our
benchmark queries, with every approximation labelled. It is not the Dai
model, and no number below may be cited as Dai et al.'s performance.

Verified pipeline facts used (full text read via institutional access,
recorded in `pivot/dai-fulltext-check.md` addendum; repo-verified card
schema):

- Candidate construction: context-aware retrieval + mechanism-aware
  recall + engineering applicability filtering → Top-30 pool.
- Retrieval score multiplies context match × safety-effect term
  (1 − CMF) × evidence-quality term; effect size is explicitly rewarded.
- Standard error enters retrieval only as weight 1/(1 + 10·SE);
  confidence intervals are not mentioned in the article.
- Compact reranker input cards carry evidence ID, countermeasure,
  category/subcategory, conditions, effect {CMF, CRF}, star rating —
  **no SE, CI, total quality points, methodology, year, or state**,
  although the store holds them.
- Fine-tuned LLM (Qwen3-32B best reported) selects ≤3 evidence IDs;
  empty list = abstention. Descriptions/effects/sources are fetched
  from the store by ID (no free narration stage in the released design).

## 2. Queries and seeds (matched to our benchmark)

Identical query sets to Method v3 (V3-2), so Dai-style and reference
numbers are paired query-by-query:

- **Hard-negative set**: 800 queries (400 complete / 200 incomplete /
  200 sparse), Exp. 2 construction, seed stream `20261218 + 2`
  (`v3_exp23_ranking_noise.build_queries_v3`).
- **Recovery set**: 1,000 anchor queries, Exp. 6 eligibility,
  `random.Random(20261218).sample(...)`.
- Anchor study excluded from every system's candidate records, as in
  Exp. 2/6. Same frozen snapshot and definitions (`pivot/common.py`:
  tiers, pooling, trade-off status, confidence).

These queries were used for v3 before this protocol; the Dai-style
selector's constants below are fixed from the published description
only, before seeing any Dai-style outcome, and are not tuned on these
queries. Sensitivity variants (§4) are declared here, not chosen
post hoc.

## 3. Systems

1. **dai_style** (primary reimplementation; §4).
2. **v3** — our reference selector (evidence-state + replication-first,
   `v3_exp23_ranking_noise.custom_pass`), confidence rule
   `common.confidence`, abstain < 0.50, trade-off join flags.
3. **lowest_cmf**, **highest_star**, **tfidf** — existing baselines
   from `common.rank_treatments` / `exp2346_benchmark.Tfidf`, unchanged.

All systems return a ranked list of **distinct treatments**; record-
based systems (dai_style, lowest_cmf, highest_star, tfidf) keep the
best-ranked record per treatment as its representative (the existing
baseline convention). Primary cut-off @5 (benchmark convention);
@3 also reported because Dai et al.'s native output is ≤3.

## 4. Dai-style selector: construction and labelled approximations

Per query, over all records except the anchor study:

1. **Applicability filter (approximation A1).** Dai et al.'s exact
   filter rules are not public. Primary approximation is the permissive
   filter consistent with the one released pool (broad "All" crash
   types and fatal-only severity retained for a general right-angle
   query): keep a record iff crash type is broad or overlaps the query
   crash set, **and** intersection-relatedness is compatible or
   unspecified on either side. Severity, roadway, area, and traffic
   control do **not** filter (they enter context score only). This is
   deliberately not our Tier-3 rule; using our tier rule as their
   filter would beg the scope question.
2. **Retrieval score (approximation A2 for the unpublished context and
   quality formulas).**
   `retrieval = context × (1 − CMF) × quality`, where
   - `context = common.context_score(q, c) / 10` (our published
     field-weighted context match, normalised to [0,1]; Dai et al.'s
     context formula is not public);
   - `(1 − CMF)` unclipped (harm records score negative, as the
     published multiplication implies); records with missing CMF are
     excluded from the pool (score undefined);
   - `quality = (stars/5) × 1/(1 + 10·SE)`, stars missing → 0;
     SE missing → factor 0.5 (neutral, declared here; neither the
     reward-missingness 1.0 nor exclusion 0).
3. **Top-30 pool** by retrieval score (ties: evidence record index,
   deterministic). Mechanism-aware recall augmentation is **omitted
   (approximation A3)**: its rules are not public. Omission can only
   shrink the pool; pool diagnostics (§5) show how binding Top-30 is.
4. **Reranker substitute (approximation A4, the largest).** No weights
   are public, so the fine-tuned LLM is replaced by a deterministic
   score using **only fields present on the stripped card**:
   `rerank = context × (1 − CMF) × (stars/5)` — no SE/CI/method/year,
   mirroring the information the LLM can see. Rank pool records by
   rerank score, dedupe to distinct treatments, return top 5 (top 3
   also scored). This tests the pipeline's information design, not
   LLM judgement; a fine-tuned model could do better or worse,
   in particular on abstention (§5, axis 2).
5. **No abstention mechanism, no trade-off join, no interval** in the
   substitute — matching the released design's absence of the latter
   two, but **not** matching Dai et al.'s learned empty-set abstention,
   which the substitute cannot reproduce. False-accept for dai_style
   is therefore reported as "always answers (substitute)" and must not
   be read as the Dai model's false-accept rate. An exploratory
   score-threshold coverage–risk sweep (top-1 rerank score as
   confidence) is reported separately and labelled non-Dai.

Declared sensitivity variants (same queries, reported alongside, no
selection among them): **S1** rerank = retrieval order (identity
reranker, SE visible via retrieval); **S2** rerank benefit-only
`(1 − CMF) × (stars/5)` (context ignored at rerank); **S3** missing-SE
factor 1.0; **S4** missing-SE records excluded; **S5** strict filter =
our Tier < 3 (upper bound showing what the filter alone would fix;
labelled as our rule, not Dai et al.'s).

## 5. Metrics, by axis

Definitions inherited unchanged from Exp. 2/6 / V3-2 unless noted.
"Slot" = one returned treatment in top-5.

- **Axis 1 — scope violation.** SVR@5 (share of top-5 slots whose
  representative record is Tier 3; for v3 representative tier = best
  tier, as before) and SVR@3, overall and by stratum; lure@5
  (Tier-3 treatments with CMF < 0.70 or ≥4 stars somewhere in the
  corpus) as in Exp. 2. Pool diagnostics for dai_style: pool size,
  empty-pool rate, share of pool records Tier 3 / CMF > 1 / CMF
  missing-excluded, anchor treatment present in Top-30 pool.
  Caveat carried from the benchmark: tier labels and v3 share
  definitions, so v3 SVR = 0 is by construction; the informative
  contrast is dai_style/baseline leakage under the same labels.
- **Axis 2 — false-accept / abstention / coverage–risk.**
  False-accept = answering an unanswerable query (no Tier-1 treatment
  exists): v3 via confidence ≥ 0.50; dai_style and baselines answer
  whenever they return a nonempty list (substitute limitation above).
  Abstention rate overall and by stratum. Coverage–risk: for v3 the
  confidence sweep (scope risk = top-1 Tier 3 or unanswerable, Exp. 3
  definition); for dai_style the exploratory rerank-score sweep,
  labelled non-Dai. Report risk at coverage 0.5 / 0.8 and full
  coverage; AURC if the sweep is non-degenerate.
- **Axis 3 — trade-off recall and exposure.** Trade-off recall@5 =
  flagged slots / slots whose treatment has a ground-truth adverse
  non-target record (`common.tradeoff_status` GT: disjoint crash
  scope, CMF > 1.05, ≥3 stars, same intersection-relatedness).
  dai_style/baselines emit no flags → recall 0 by construction; the
  substantive number is **exposure**: GT-adverse slots per returned
  slot (how often the shortlist contains a treatment with a hidden
  adverse non-target effect). Both reported; denominators shown.
- **Axis 4 — interval handling (absent by design).** For each system:
  share of top-5 slots emitted with an interval (dai_style/baselines
  0 by design; v3 pooled PI when poolable); representative-record
  diagnostics: share whose log-scale 95% CI crosses 1, share with
  missing SE, share CMF > 1, median representative CMF; uniform
  treatment-level diagnostics from best-tier pooling (as V3-2
  composition): pooled-PI-crosses-1 share among poolable, PI-missing
  share, median pooled CMF, single-study (k=1) share, evidence-state
  mix. No interval-coverage claim is made for dai_style: it emits no
  interval to calibrate.
- **Axis 5 — narration faithfulness.** Not applicable to the Dai-style
  selector: it outputs evidence IDs and fetches store text; there is
  no narration stage to audit in the released design. The relevant
  prior evidence is V3-4 condition C (stripped-card narration,
  exploratory, n=6 packets): trade-off retention 1/6, abstention
  compliance 2/6, benefit violations 8/20 — cited as prior work, not
  rerun or extended here.
- **Retrievability (context, not a safety axis).** Anchor Hit@5/@3 and
  exact-recall@5 on the hard-negative set; Hit@1/5/10, macro and IPS
  Hit@5 on the recovery set (Exp. 6 definitions). Dai et al.'s
  exact-ID recovery on their synthetic labels is a different estimand
  and is not compared numerically.

## 6. Statistics and reporting

Real numbers only; negative results are results. Paired bootstrap over
queries (2,000 resamples, seed 20261219) for dai_style − v3
differences in SVR@5, anchor Hit@5 (hard-negative), Hit@5 (recovery),
and trade-off exposure; percentile 95% CIs. Wilson 95% CIs for
false-accept proportions. Every approximation (A1–A4, S1–S5) is
labelled wherever its numbers appear. Deliverables in this directory:
`RESULTS.md`, `results.json`, `table.tex`, limitations paragraph
(in `RESULTS.md`), selector/evaluation code, per-query CSV.
External review of protocol + results via agy/Codex on the 5090 if
reachable; otherwise the failure is documented, not silently skipped.
No publication, no sending, no redistribution of either dataset.
