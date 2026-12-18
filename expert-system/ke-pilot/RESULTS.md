# KE pilot results (iteration 2, disclosed)

5 steps: (1) source extraction per-edge (NCHRP1111 Ch.10 Table 16;
HSM Part B/D — Part C is predictive, not selection; PEDSAFE/BIKESAFE;
PSC2021 28 with 2026-07 23 version flag; STEP) own-words, locators
flagged where unverified. (2) SME substitute = LLM panel simulation,
NOT real engineers; real-expert packet in EXPERT-PACKET.md.
(3) Formalization: 22 families, 8 pattern admission edges, three-valued
unknown=verification trigger. (4) Bench validation below.
(5) Versioning: CHANGELOG.md, maintenance triggers in RULES.md.

## Iteration 1 (burned as dev)
FE 249/1200=20.75% same-seed, 247/1200=20.58% fresh. Catastrophic cases
were context-token diagnoses (nighttime/wet/head-on/cross-median...)
with no rule firing: empty gate acted as exclusion, violating source
candidate-set semantics + protocol (unmapped abstain, never exclude).

## Iteration 2 (unknown/context diagnosis -> conditional all-family admission)
| Metric | KE same-seed | KE fresh | Blind HYB | REF |
|---|---|---|---|---|
| Catastrophic FE recovery | 4/1200=0.33% upper0.74% | 5/1200=0.42% upper0.85% | 28.8% upper31% | — |
| Mapping coverage treatments | 82.2% | 82.2% | 33.3% | — |
| Hit@5 recovery | 0.1508 | 0.1592 | 0.1275 | 0.1558/0.1633 |
| Hit diff vs REF | -0.50pp CI[-1.08,0.08] | -0.42pp CI[-1.17,0.25] | -2.83pp | — |
| Answered hard / recovery | 55.2% / 62.8% | 54.6% / 63.3% | 31.7%/36.2% | 85.7%/92% |
| FA hard | 31/235=13.2% | 32/236=13.6% | 0/235 | 13.2% |
| Noise confident error | 12.8% | — | 0% (cov collapse) | 39.6% |
| Anchor excluded plain | 10.6% | 10.7% | 72.0% | — |

Pilot bars: FE<=5% PASS, coverage>=55% hard borderline PASS (55.2%),
Hit diff lower>-2pp PASS, mapping>60% PASS. Scale bars NOT met:
coverage<65%, FA hard 13.2% (downstream confidence, gate no longer
buys FA by abstention), provenance per-node locators incomplete,
no real SME review. A2 slice top5 reconstruction conservative approx.

## Honest reading
FE collapse is mostly semantics fix (candidate-set admission +
unknown-diagnosis abstention) + mapping expansion 33->82%, not proof
rules are correct. Gate now narrows little (attrition ~45-55%);
value is traceable candidate generation + verification checklist.
Claim: developmental pilot, hypothesis-generating. NOT deployment
performance, NOT safe-to-exclude.
