# HYB expert-system comparison — results

Preregistration `PREREGISTRATION.md` + amendment after external protocol
review (`protocol-review.md`, NO-GO salvageable). Rules blind-drafted by
external agent (Codex xhigh, 5090), frozen sha256
1a04a9c593f5cadab85596bc6e9fb9f4145544e5e0d23de7cddca6773f4a50fd:
6 patterns, 12 mechanism families, 24 rules, 8 exclusion/review rules.
Provisional provenance: 20/24 edges unverified, 4/24 Tier A, no engineer or
mapping audit — claims restricted to structured synthetic inputs.
Code `run_hyb.py`, numbers `results.json`, traces per_query_*.jsonl.
Fresh seeds hard 20261223 / recovery 20261224 / noise 20261225.
Hard n=1,563 (sparse stratum exhausted at 363, not 400), recovery n=1,200.

## Verdict: preregistered negative mechanism experiment

External results review (Codex xhigh): NO-GO as affirmative mechanism
evidence; GO only as preregistered negative experiment. Storyline B ceiling
unchanged; HYB does not support "Safe to Exclude" and must be firewalled
from the original exclusion claim (which rests on REF scope filtering).

| Bar | Result | Verdict |
|---|---|---|
| Catastrophic false exclusion upper <1% | 346/1,200 = 28.8%, upper 31.0% | FAIL |
| Plain false exclusion (anchor class excluded) | 864/1,200 = 72.0% | — |
| Recovery Hit@5 ≥0.130 | HYB 0.1275 vs REF 0.1558, Δ −2.83pp CI [−4.92,−0.75] | FAIL |
| False accept (point+CI) | HYB 0/235 hard (CI 0–1.61%), REF 31/235=13.2%; recovery HYB 0/99, REF 3/99 | estimation only |
| Coverage | HYB answered 31.7% hard / 36.2% recovery vs REF 85.7% / 92.0%; A1 45.7%/32.8%, A2 1.5%/1.8%, A3 20.9%/28.6% | collapse |
| Trade-off strict recall ≥0.65 | HYB 0.552 hard / 0.548 recovery; REF 0.611 / 0.651 | FAIL / not proven |
| Noise p=0.20 | noisy SVR vs clean scope HYB 0.151 vs REF 0.192; confident error on clean-unanswerable HYB 0 vs REF 0.396; answered 25.8% vs 89.4% | abstention surfaces, at coverage cost; robustness unestablished jointly |
| Mutation ≥300 | 0/300 safety-critical misses | PASS (tested mutations only) |
| Independent verifier | 0 violations / 2,763 traces (shared-artifact caveat) | gate pass |
| Audit burden p95 | HYB 43 ops vs REF 649 (units not commensurate; descriptive only) | — |
| Dai-S6/S9 SVR (reference) | hard S6 0.0111, S9 0.00013; recovery S6 0.0023 | strong baseline stands |
| Clean SVR HYB/REF | 0 by construction † | not a bar |

## Mechanism reading (attribution is plausible, not demonstrated)

Mapping coverage only 33.3% of 1,290 treatments; 55–58% of REF top-5
treatments unmapped; gate attrition ~89–91% of REF candidate order.
A ≤24-rule pilot with strict keyword mapping cannot cover the long tail:
false exclusion is the dominant failure, exactly the previously unmeasured
side. Zero false accepts is bought by abstaining on ~2/3 of queries.
Noise behaviour is the one directional positive: miscoding surfaces as
A1 abstention (49.8% under noise) rather than confident error — but at
coverage collapse, so no robustness claim jointly.

## What this does to the storyline

Verdict unchanged. Expert-system section enters as negative mechanism
evidence: "why not just rules" now has a measured answer — a guideline
rule gate at pilot scale excludes catastrophically often, mostly through
coverage/mapping gaps; scaling to ~100 verified rules + mapping audit is
the unpriced prerequisite (150–300 person-hours). No third claim.
