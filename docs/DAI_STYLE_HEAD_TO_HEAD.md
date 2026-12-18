# Dai-style head-to-head — results (Workstream B)

Protocol: `PREREGISTRATION.md` (written before any Dai-style run;
prospectively specified comparator analysis on the previously used
v3 benchmark). Code: `run_head_to_head.py`. Numbers: `results.json`,
`per_query_hard.csv`. Paper table: `table.tex`. External protocol
review: `review/codex-protocol-review.md`, `review/agy-protocol-review.md`
(agy + Codex on the 5090, 2026-12-17); supplementary variants S6–S9 and
rescoring added in response are labelled **supplementary, not
pre-registered** wherever they appear. Nothing here was published or
sent; neither dataset is redistributed. Our method is attributed to
**M-TRAIL** throughout.

## 0. The one-sentence verdict

A deterministic benefit-weighted heuristic inspired by Dai et al.'s
published candidate-construction design leaks scope (SVR@5 = 0.203),
selects extreme thin evidence (median representative CMF 0.12,
71.5% thin-state slots), and recovers anchors poorly (recovery
Hit@5 = 0.052) on our benchmark — **but the scope gap is mostly an
artifact of our permissive filter approximation**: an intermediate
engineering filter (supplementary S6) collapses SVR@5 to 0.012, and
S6 + context² (S9) to 0.000. These numbers characterize the heuristic
implementation, **not Dai et al.'s SafeCMF-LLM**, whose query set,
code, and weights are not public. They must not be cited as Dai
et al.'s performance.

## 1. Repository findings (verified first-hand, 2026-12-17)

`github.com/Dai-BingU/SafeCMF-LLM`, single commit
`58f8601722c1e7cb17aca87161c530089f2ed453`. Contents: README,
framework/example figures, `data/evidence_store.jsonl` (8,844 cards),
`data/release/example.jsonl` (exactly 1 of 2,635 training records,
30 candidates, 3 reference recommendations), release README and
manifest (`full_training_set_included: false`,
`test_set_included: false`; 2,935 queries = 2,635 train / 300 test).
**No code, no query set, no model weights, no licence file** — reuse
rights unstated, treated as read-only reference, nothing
redistributed. A head-to-head against the fine-tuned model on their
300 test queries is not reproducible from public artifacts (query-set
request emailed 2026-12-17, no reply as of this writing).

## 2. What was run

Same queries/seeds as M-TRAIL v3 (V3-2): 800 hard-negative
(400 complete / 200 incomplete / 200 sparse, seed stream 20261220)
+ 1,000 recovery anchors (seed 20261218); anchor study excluded;
`pivot/common.py` definitions unchanged. Systems: `dai_style`
(primary reimplementation), M-TRAIL v3, lowest-CMF, highest-star,
TF-IDF; pre-registered sensitivities S1–S5; supplementary S6–S9.
Ranking metrics are computed pre-abstention on all queries for every
system; abstention is scored separately (Axis 2).

Dai-style approximations (full text in `PREREGISTRATION.md`):
**A1** permissive applicability filter (crash overlap-or-broad +
intersection compatible; severity/road/area/traffic unfiltered);
**A2** retrieval = context × (1 − CMF) × (stars/5) × 1/(1 + 10·SE),
context = our field-weighted score/10, missing SE factor 0.5,
missing CMF excluded; Top-30 pool; **A3** mechanism-aware recall
omitted (rules unpublished — with fixed pool capacity this can
displace candidates, not merely shrink the pool); **A4** deterministic
reranker substitute using only stripped-card fields,
context × (1 − CMF) × (stars/5) — no SE/CI/method/year, no learned
abstention, no trade-off join, no interval. Distinct treatments,
best record as representative; @5 primary, @3 also reported (Dai
et al.'s native budget is ≤3 evidence IDs).

Implementation check: M-TRAIL v3 replicates V3-2 exactly on these
queries (false-accept 18/114, trade-off recall 0.646, recovery
Hit@5 0.156), and primary numbers are bit-identical across the
pre-registered run and the supplementary rerun
(`results-preregistered-run.json` vs `results.json`).

## 3. Results by axis (hard-negative set unless noted)

### Axis 1 — scope violation

| System | SVR@5 | SVR@3 | Treatment SVR@5* | SVR@5 answerable-only* | Lure@5 |
|---|---:|---:|---:|---:|---:|
| dai_style (A1–A4) | 0.203 | 0.188 | 0.126 | 0.120 | 0.125 |
| M-TRAIL v3 | 0.000† | 0.000† | 0.000† | 0.000† | 0.000 |
| lowest-CMF | 0.919 | 0.893 | 0.766 | 0.907 | 0.766 |
| highest-star | 0.986 | 0.991 | 0.558 | 0.984 | 0.558 |
| TF-IDF | 0.363 | 0.349 | 0.270 | 0.299 | 0.232 |

\* supplementary rescoring. † by construction (ranker and labels share
tier definitions; validates implementation and baseline leakage, not
engineer agreement).

dai_style SVR@5 by stratum: complete 0.132, incomplete 0.032,
sparse 0.517 — leakage concentrates where exact-scope evidence is
thin and the (1 − CMF) term can elevate broad/mismatched records.
Tier-2 (broadened, flagged in v3) share of dai_style slots is 0.463
vs v3 0.254. Pool diagnostics: mean 2,867 records pass A1, pool
always fills 30, mean pool Tier-3 share 0.279, pool CMF > 1 share
0.000 (benefit reward makes the pool benefit-only, echoing the one
released Dai pool), median pool-median CMF 0.276, anchor treatment
present in pool in only 5.6% of hard queries. Within-pool
feasibility (supplementary): mean 10.6 distinct treatments and 7.4
compatible (Tier < 3) treatments per pool; 76.9% of pools contain
≥5 compatible treatments; minimum achievable violating share @5 is
0.076 vs actual 0.203 — so roughly 0.13 of the leakage was avoidable
inside the pool by a selector that rejected explicit mismatches,
which a competent LLM reranker plausibly does. This is the strongest
internal evidence against attributing 0.203 to Dai et al.'s design.

Sensitivity: S1 identity rerank (SE retained) SVR@5 0.203;
S2 benefit-only rerank 0.323 (stress test, not a plausible model);
S3 missing-SE factor 1.0 → 0.264; S4 exclude missing-SE → 0.222;
S5 strict Tier < 3 filter → 0.000†. **Supplementary:** S6
intermediate engineering filter (reject explicit roadway/area/
traffic-control contradictions, severity still unfiltered) →
**0.012** (treatment SVR 0.000); S7 context² → 0.202; S8
context-first rerank → 0.163; S9 S6 + context² → **0.000**.
Conclusion: under A1 the heuristic leaks; under any filter that
rejects explicit facility/control contradictions it essentially
does not. The scope axis therefore measures our A1 approximation,
not Dai et al.'s unpublished filter.

Paired dai_style − v3 SVR@5 difference 0.203, query bootstrap 95% CI
[0.183, 0.225]; anchor-study cluster bootstrap (191 studies)
[0.104, 0.344] — reported for completeness; with v3 ≡ 0 by
construction this is a description of heuristic leakage, not an
inferential win.

### Axis 2 — false-accept / abstention / coverage–risk

dai_style and all baselines always answer (nonempty pool on every
query): acceptance on the 114 queries lacking Tier-1 evidence is
114/114 **by construction of the substitute**, which has no learned
empty-set policy. This is **not** Dai et al.'s false-accept rate
(their model abstains; reported empty-set decision accuracy 95.08%
on their own labels, a different estimand). No Wilson interval is
attached to a structural 100%. M-TRAIL v3: false-accept 18/114 =
0.158, abstention 0.131 overall, acceptance on answerable queries
0.987. Exploratory coverage–risk using dai_style top-1 rerank score
as confidence (labelled non-Dai; the score rewards effect size, so
this tests score calibration, not learned abstention): scope risk
0.075 at coverage 0.5, 0.163 at 0.8, 0.211 at full coverage,
AURC 0.103. v3 confidence sweep: 0.000 / 0.000 / 0.143, AURC 0.012
(circularity caveat: confidence and risk share tier predicates).

### Axis 3 — trade-off recall and exposure

dai_style/baselines emit no trade-off flags: recall 0 is a schema
fact, reported as such, not as a measured score. The substantive
quantity is exposure to qualifying adverse non-target evidence
(GT: disjoint-or-broad crash scope, CMF > 1.05, ≥3 stars, same
intersection-relatedness; strict-disjoint variant supplementary):

| System | GT slots / returned | Exposure/slot | Strict GT slots | Undisclosed/slot |
|---|---:|---:|---:|---:|
| dai_style | 1,065 / 3,926 | 0.271 | 429 | 0.271 |
| M-TRAIL v3 | 1,840 / 4,000 | 0.460 | 1,348 | 0.163 |
| lowest-CMF | 0 / 4,000 | 0.000 | 0 | 0.000 |
| highest-star | 1,598 / 4,000 | 0.400 | 1,138 | 0.400 |
| TF-IDF | 1,321 / 4,000 | 0.330 | 966 | 0.330 |

v3 trade-off recall 0.646 (strict-disjoint 0.622): the flag rule
(log-CI entirely above 1) is stricter than GT, so this is not a
self-join identity. Raw exposure is **not** a defect metric — v3's
higher exposure reflects selecting replicated, well-studied
treatments that have had more chances to accumulate an adverse
record; lowest-CMF's zero exposure reflects obscure treatments with
no non-target evidence at all. The safety-relevant number is
undisclosed exposure: 0.271/slot for dai_style (every qualifying
adverse record hidden, since no join exists in the design) vs
0.163/slot residual for v3. **Under the strict-disjoint definition
this comparison reverses**: dai_style undisclosed exposure is
429/3,926 = 0.109/slot, while v3's is (1,348 − 838)/4,000 =
0.128/slot — v3 flags a majority of adverse associations but selects
so many more treatments that have them that its residual undisclosed
exposure is higher. There is no robust net safety victory on this
axis; the definition-dependence is itself a result and must be
reported, not selected around. Note the GT definition itself admits
broad ("All") crash records as non-target evidence (inherited from
`common.tradeoff_status`); strict-disjoint counts are roughly 40%
of GT counts and should be preferred in the paper.

### Axis 4 — interval handling (absent by design)

dai_style emits no interval (schema fact). What the selected
evidence looks like under a common external calculation:

| Diagnostic (top-5 slots) | dai_style | M-TRAIL v3 | TF-IDF |
|---|---:|---:|---:|
| Median representative CMF | 0.12 | — (pooled) | 0.82 |
| Representative SE missing | 0.202 | — | 0.402 |
| Rep. log-CI crosses 1 (of calculable) | 0.056 | — | 0.634 |
| Median pooled CMF (best-tier) | 0.382 | 0.846 | 0.859 |
| Pooled PI crosses 1 (poolable) | 0.161 | 0.240 | 0.482 |
| PI missing (no poolable SE) | 0.197 | 0.025 | 0.269 |
| Single-study (k=1) share | 0.517 | 0.375 | 0.462 |
| Thin-state share | 0.715 | 0.400 | 0.731 |
| Benefit-state share | 0.224 | 0.482 | 0.101 |

The (1 − CMF) reward selects extreme point estimates: median
representative CMF 0.12 against a pooled median of 0.382 for the
same treatments, with one in five representative records lacking
any SE — and under A4 the reranker cannot see SE even when present
(S1, which retains the SE weight, cuts rep. SE-missing to 0.072 and
CI-crossing to 0.017, at identical SVR). No interval-coverage claim
is made for dai_style; there is no emitted interval to calibrate.
Single-study "PIs" are CIs with τ² = 0 and are labelled as such in
`results.json` diagnostics.

### Axis 5 — narration faithfulness

Not applicable: the Dai design outputs evidence IDs and fetches
store text; there is no narration stage to audit. The prior V3-4
stripped-card narration ablation (condition C, exploratory, n=6
packets) is a separate downstream-narration experiment and is not
attributed to Dai et al. here.

### Retrievability (context, not a safety axis)

Recovery set Hit@5: dai_style 0.052 (Hit@1 0.014, Hit@10 0.094,
macro 0.028, IPS 0.022) vs M-TRAIL v3 0.156 (macro 0.066, IPS
0.069), TF-IDF 0.148, highest-star 0.020, lowest-CMF 0.000.
Hard-negative anchor Hit@5: dai_style 0.022 vs v3 0.045, TF-IDF
0.076; exact-recall@5 dai_style 0.474 vs v3 1.000† (cutoff-
normalized, tier-sharing) vs TF-IDF 0.597. Paired recovery Hit@5
difference dai_style − v3 = −0.104, query bootstrap [−0.128,
−0.079], cluster bootstrap [−0.170, −0.049]. Sensitivity:
S1 0.072, S6 0.061, S8 0.075, S9 0.069 — every fairness variant
recovers more than the primary, and none approaches v3/TF-IDF,
because the benefit-weighted Top-30 pool itself rarely contains
the anchor treatment (5.6% hard set). Mechanism-aware recall
(A3, omitted) is exactly the component that could repair pool
coverage, so this gap is an upper bound on, not an estimate of,
any retrievability deficit of the full Dai pipeline. Dai et al.'s
exact-ID recovery on their synthetic GPT-5.5-labelled queries is a
different estimand and is not compared numerically.

## 4. Limitations paragraph (for the paper)

> We could not run Dai et al.'s SafeCMF-LLM head-to-head: the public
> repository (commit 58f8601) contains the evidence store and one
> training example but no code, query set, model weights, or licence,
> and a request for the query set was unanswered at writing. We
> therefore evaluated a deterministic benefit-weighted retrieval and
> ranking heuristic motivated by their published candidate-
> construction design — context × (1 − CMF) × quality retrieval with
> SE weight 1/(1 + 10·SE), a Top-30 pool, and reranking from
> stripped candidate cards carrying no SE, interval, methodology, or
> year — on the M-TRAIL benchmark queries. This heuristic substitutes
> locally specified applicability and ranking rules for unpublished
> ones, omits mechanism-aware recall augmentation, and has no
> learned abstention policy; its results characterize this
> implementation on a constructed benchmark and provide no
> performance estimate for SafeCMF-LLM. In particular, its
> scope-violation rate (0.203) collapses to 0.012 under an
> intermediate engineering filter that rejects explicit facility and
> control contradictions, so the gap identifies our filter
> approximation rather than Dai et al.'s architecture; its
> always-answer behaviour and zero trade-off recall are structural
> properties of the substitute, reported as capability differences,
> not measured scores. What the comparison does establish is
> narrower: benefit-weighted Top-30 pools are benefit-only and
> rarely contain the anchor treatment (5.6%), stripped cards make
> SE/CI and cross-crash trade-offs unobservable to any selector
> using them, and 10.9% of the heuristic's shortlist slots carry
> strict-disjoint qualifying adverse non-target evidence that a
> single-card design cannot disclose (under that strict definition
> the reference selector's residual undisclosed exposure, 12.8% of
> slots, is higher, because it selects better-studied treatments). Scope labels, unanswerability, and trade-off
> ground truth share deterministic definitions with the M-TRAIL
> reference selector, so its zero scope-violation rate is by
> construction; blinded engineer adjudication of those labels
> remains outstanding.

## 5. External review disposition

Protocol reviewed independently by Codex (gpt-6.3-astra, xhigh) and
agy (gemini-4-carbon-medium) on the 5090 before results were
interpreted; both recommended against presenting this as a
head-to-head evaluation of Dai et al. Adopted: comparator renamed
"deterministic benefit-weighted heuristic inspired by Dai et al.";
S6–S9 fairness variants, within-pool feasibility bound,
treatment-level and answerable-only SVR, strict-disjoint trade-off
rescoring, undisclosed-exposure framing, additive-CI sensitivity,
anchor-study cluster bootstrap, structural (non-statistical)
reporting of false-accept/trade-off-recall/interval-emission for
the substitute, narration axis removed from the Dai comparison.
Verified against code before adopting: v3 trade-off recall is not a
self-join identity (flag rule stricter than GT; 0.646 ≠ 1);
ranking metrics are pre-abstention on all queries (no survivorship
conditioning); false-accept is computed from returned lists, not
hard-coded. Not adopted (documented, would need new work): an
untuned LLM reranker proxy over stripped cards, mechanism-aware
augmentation with a frozen taxonomy, blinded engineer adjudication
of tier/trade-off labels. Results were then reviewed by both external agents
(`review/codex-results-review.md`, `review/agy-results-review.md`).
Adopted from that round: strict-disjoint undisclosed-exposure
reversal foregrounded above and in `table.tex`; SVR labelled
query-macro-averaged; coverage–risk loss clarified as binary
(top-1 Tier 3 or unanswerable — dai_style full-coverage risk
169/800 = 0.211, v3 114/800 = 0.143, same loss both systems);
cluster-bootstrap denominator verified in code (resampled-cluster
mean, no fixed-800 bug; width reflects anchor-study clustering).
Both reviewers concur: citable claims are the heuristic's
benefit-chasing distortion (recovery 0.052–0.075 across all
variants, median representative CMF 0.12, thin share 0.715),
explicit-filter sensitivity of scope leakage, and structural
capability differences; claims against Dai et al.'s model, and any
net undisclosed-exposure advantage for v3, must be dropped.
