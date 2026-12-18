# HYB expert-system comparison — preregistration

Written 2026-12-17 (EST) BEFORE any HYB outcome was computed. Bo approved
2026-12-17 20:58 EST. Spec: `../expert-system-deep-research.md` (storyline B:
verdict unchanged, expert system as mechanism evidence). External protocol
review + blind rule-writing run in parallel (`protocol-review.md`,
`rules-blind-draft.md`); must-fixes from that review are incorporated as a
dated amendment BEFORE the confirmation run, or the run does not proceed.

## Arms

- **REF**: M-TRAIL v3 reference selector (`pivot/v3_exp23_ranking_noise.py`
  custom_pass v3 order; confidence `common.confidence`, answer iff ≥0.50).
- **HYB (primary contrast HYB vs REF)**: L1 forward-chaining rule gate
  (4–6 diagnosis patterns, ≤24 rules, blind-written, frozen hash, own-words
  encoding + source pointers, three-valued logic unknown≠pass, shallow ≤2
  steps) admits mechanism classes → L2 REF v3 ranking restricted to tier<3
  entries whose treatment maps to an admitted class (keyword taxonomy frozen
  with rules) → L3 trace rendering only (deterministic template in this
  experiment; LLM verbalization not scored here). Typed abstention:
  A1 no rule fires; A2 mutually exclusive mechanism lines admitted while the
  discriminating field (traffic control) is unknown; A3 top admitted entry
  evidence-state thin (candidates shown, recommendation withheld).
  HYB answers iff not A1/A2/A3 and REF confidence on HYB top-1 ≥0.50.
  Explicit exclusions + non-firing reasons + unknown checklist emitted per query.
- **Dai-S6 / Dai-S9**: strong baselines, deterministic reimplementation from
  `../head-to-head/run_head_to_head.py` dai_rank variants S6/S9 (SVR 0.012 /
  0.000 previously). Not Dai et al.'s model; never cited as such.
- ES-no-trace is an audit ablation only, not a performance arm.

## Confirmation sets (fresh seeds, never used for query sampling)

- Hard-negative: n=1,600 (800 complete / 400 incomplete / 400 sparse),
  Exp.2 construction, seed 20261223.
- Recovery anchors: n=1,200, Exp.6 eligibility (crash specific, ≥2 studies
  for treatment), seed 20261224.
- Noise: hard set with structured miscoding at p=0.20 (V3-3 family,
  seed 20261225): crash confusion / severity adjacent / intersection flip /
  one-of road-area-traffic modal replacement.
- Bootstrap seed 20261226. Anchor study excluded throughout.
- Achievable-size note: spec asked hard ≥1,600 with enriched unanswerable
  ≥600 and recovery ≥1,200. Unanswerable count is an outcome of construction
  (previously 114/800); enrichment beyond the registered construction would
  change the estimand, so FA is reported point+CI with honest sizing, not
  certified against 1.67% unless n_unanswerable ≥178 with 0 errors.

## Bars (confirmation set; negative results stay)

1. **SVR@5 HYB ≤0.02** and non-inferior to Dai-S6 (paired diff HYB−S6
   upper 95% CI ≤ +0.01). By-construction zeros labeled per cell.
2. **Catastrophic false exclusion** (highest priority, previously
   unmeasured): recovery queries where anchor treatment is tier-1 applicable
   under REF definitions but HYB gate excludes its class AND no admitted
   tier-1 treatment remains. One-sided 95% upper bound <1% required for a
   pass; also report plain false-exclusion (anchor class excluded),
   candidate/class attrition vs REF.
3. **False accept** on unanswerable hard queries: point + Wilson CI per arm;
   no certification claim unless sizing above met.
4. **Hit@5 recovery HYB ≥0.130** and NI vs REF −3pp (paired CI).
5. **Trade-off strict recall ≥0.65** dual-caliber reported (strict-disjoint
   primary), "not proven" language if CI crosses.
6. **Noise axis**: at p=0.20, HYB abstention escalation vs clean and
   confident-error rate (answered with top-1 tier-3 or unanswerable-answered)
   vs REF at matched coverage; win = miscoding surfaces as abstention.
7. **Decision verification**: completeness/replay = gates (100% required,
   not claims); independent verifier (separate code path, does not call HYB
   selector) proves excluded treatments cannot enter HYB top-5 on all hard
   queries; mutation testing ≥300 adversarial cases (field flips/unknowns/
   conflicts), zero safety-critical misses (answered while A1/A2 condition
   holds, or excluded class in top-5); audit burden = primitive ops to verify
   top-5 admission/exclusion, p95 HYB vs equally-instrumented REF.

## Falsification / storyline

Storyline B unless HYB passes all gates + trace necessity ≥90% + pilot human
evidence (not in this experiment) — so no third headline claim from this run
alone. Large A1 coverage gaps strengthen the negative result ("why not just
rules"). No difference anywhere → appendix demotion recommended.

## Circularity defenses

Rules blind-written without test queries/outcomes, frozen hash before run;
taxonomy keyword mapping frozen with rules; SVR tier labels shared with REF
(by-construction, labeled); false-exclusion anchor labels are the
non-circular-ish check (anchor from held-out study); Dai-S6/S9 are
reimplementations, numbers never attributed to Dai et al.

## Amendment 2026-12-17 (after external protocol review, before run)

External protocol review (`protocol-review.md`, agy xhigh) verdict NO-GO as
planned, salvageable. Incorporated before any outcome:
- Clean SVR@5 for HYB/REF is tautological (tier<3 inherited): reported with
  †by-construction badge, NOT a pass/fail bar. Non-tautological safety
  endpoints primary: (i) catastrophic + plain false exclusion on recovery
  anchors; (ii) noisy-input SVR scored against clean scope; (iii) Dai-S6/S9
  SVR as strong-baseline reference; (iv) gate attrition / A1 coverage gap.
- Sample arithmetic: hard 1,600 cannot certify FA≤1.67% nor Hit@5 NI at
  small true loss. All such bars downgraded to point+CI estimation with
  explicit power honesty; no certification language. Catastrophic <1%
  upper-bound bar retained as stated, power noted.
- A1/A2 score Hit@5=0; A3 carries full SVR/FA liability; catastrophic
  denominator includes A1 + unmapped-mapping drops; unmapped treatments
  recorded, never force-mapped, mapping attrition reported.
- Noise bar non-disjunctive: report abstention escalation AND confident
  error at matched coverage separately, no either/or pass.
- Claims restricted to structured synthetic inputs; no blind engineer audit
  or double-blind mapping audit was available tonight — rule provenance is
  provisional (20/24 edges unverified, 4/24 Tier A), stated in results.
  LLM blind drafting per Bo external-led approval; sufficiency for paper
  claims is Bo's call. Storyline B ceiling unchanged.
- Rules frozen as `rules-blind-draft.md` sha256 recorded in results;
  keyword mapping implemented from its Section 2 phrases (substring,
  normalized), variant-level where specified.
