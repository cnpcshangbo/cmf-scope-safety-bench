# Shortlist experiment — results (quasi-confirmatory)

Protocol: `PREREGISTRATION.md` + Amendment v2 after agy/Codex protocol
review (both FIX-FIRST). Manifest frozen pre-run (`MANIFEST.json`).
Confirm: 193 fresh anchors (110 studies), 192 answerable; Q_U census
189. Cap assumption: cap 8 primary display, Set@5 between-arm parity.
Author attribution: M-TRAIL. Dai-style numbers are our reimplementation,
never Dai et al.'s performance. No engineer adjudication (nobody
contacted) — claim caliber is procedural/quasi-confirmatory only.

## Per-bar verdicts

| Bar | Result | Verdict |
|---|---|---|
| Invariants I1/I2 | 0 / 0 violations | PASS (constructional check) |
| H1 resolvability | R1 = 0.555 (860 pairs, 100 queries, 71 studies); study CI [0.519, 0.587], scenario CI [0.498, 0.598] (wider governs); macro 0.516 | **INCONCLUSIVE, support decisively rejected** — UB ≫ 0.30; wider-CI LB 0.498 misses falsification 0.50 by 0.002 (study CI LB 0.519 crosses it); point estimate strongly against low-resolvability premise. Shared-study exclusion 349/1209 = 28.9% |
| H2 miscoding | FA_noise gate 0.285 → S0 0.0038, Δ = 0.281 [0.252, 0.312]; coverage cost 0.404 (gate 0.995 → S0 0.591 on corrupted answerable); matched-random FA 0.169 | Bar met as operating-point quantity; selectivity beyond base-rate shrinkage (0.0038 ≪ 0.169) but bought with 40pp coverage cost. Nested quantity, not noise detection |
| H3 trade-off (descriptive) | TDR loose 0.779 [0.732, 0.826] (229/294), strict 0.727 (187 slots); demoted GT slots 0 | Above 0.65 reference line both definitions; internal-linkage estimation only, no validated-detection claim |
| H4 framing | NE = 0.698 [0.623, 0.772]; choice coverage 0.557; single-item 0.141; overflow 0.031; ABSTAIN-EVIDENCE 58/193, ABSTAIN-SCOPE 1/193 | **Shortlist framing supported** (NE ≥ 0.40 and choice ≥ 0.25) |
| H5 held-out (support-gated, point) | F: S0 0.215 = gate+v3 0.215 (29/135 both); H: S0 0.034 (1/29) vs gate+v3 0.207 (6/29), ratio 0.17; held studies 102; S6/S9 F 0.089, H 0/29 | INCONCLUSIVE-BY-DESIGN: point ratios pass (retention 1.0; adverse ratio 0.17; linear contrasts F +0.000, H −0.172 vs gate+v3) but adverse stratum 29, comparator surfaced adverse 6, no paired CI, neutral/missing Y 28 anchors — exploratory only |
| Classifier | Δskill −0.64 [−1.69, −0.19], slope 0.139, n=104 pairs/42 units | **KILLED** (calibration slope; also Δskill UB < +0.02). S0 stands |
| Tier2-mixed ablation | Clean Q_U nonempty 189/189 | Predicted falsification check confirms tier gate load-bearing on this census |

## Arms (answerable, Set@5 parity unless noted)

| Arm | Anchor recovery | Thin share | SVR | TD recall (loose) | Nonempty | Mean size |
|---|---:|---:|---:|---:|---:|---:|
| S0 cap8 | 0.161 | 0.000† | 0.000† | 0.779 | 0.698 | 2.79 |
| S0 Set@5 | 0.156 | 0.000† | 0.000† | 0.829 | 0.698 | 2.30 |
| gate+v3 top5 | 0.182 | 0.363 | 0.000† | 0.735 | 1.000 | 5.00 |
| S6 Dai-style top5 | 0.063 | 0.813 | 0.000 | 0.512‡ | 1.000 | 4.94 |
| S9 Dai-style top5 | 0.063 | 0.772 | 0.000 | 0.519‡ | 1.000 | 4.99 |
| Random-thinning (matched) | 0.113 | 0.128 | — | — | — | 2.30 |
| S0-PI gate cap8 | 0.146 | 0.000† | 0.000† | 0.773 | 0.698 | 2.74 |
| S0 PI_hi<1 cap8 | 0.099 | 0.000† | 0.000† | 0.716 | 0.693 | 2.17 |
| Tier2-mixed cap8 | 0.073 | 0.271 | 0.000 | 0.484 | 1.000 | 7.74 |

† by construction. ‡ S6/S9 emit no flags; number is join-flag share
computed externally for exposure context, not a system output.
k=3 sensitivity: S0 recovery 0.130 vs gate+v3 0.125 vs S9 0.057 —
sign reversal vs Set@5 ordering (S0−gate+v3: −2.6pp at Set@5, +0.5pp at k=3) — downgrade per amendment.

## Reading

Operating characteristics: S0 answers 70% of
answerable fresh-anchor queries with a replicated-benefit set
(mean 2.79 cards per answerable query (3.99 per answered), 56% ≥2 options), abstains with stated reason
otherwise, discloses trade-offs above the reference line under both
definitions, retains held-out favorable surfacing equal to gated v3
while surfacing far fewer held-out adverse anchors, and beats matched
random thinning on anchor recovery (0.156 vs 0.113) — filtering, not
merely returning less. Against S6/S9 steelman reimplementations
(descriptive): higher anchor recovery (0.156 vs 0.063), far lower
thin-evidence share (0 vs 0.77–0.81 by construction of eligibility).

The negative that matters: **H1 fails to support unresolvability
inside S0**. Once restricted to replicated pooled benefit, 55% of
displayed pairs are statistically separable at 1.96 SE — the
"not yet safe to rank" claim cannot rest on within-shortlist pair
unresolvability; it rests on interval calibration against later
studies (67% / 124×), diagnosis dependence, and absent engineer/
prospective validation. Unranked display remains a conservative design choice, not an established necessity; full ranking still is not certified (no ground truth, H1 macro 0.516, k≥3 stratum empty).

This classifier is killed on current labels (both criteria); no general claim about learned heads. Miscoding false-accept is low at this operating point, at a 40pp coverage cost under corruption — field echo-back remains the untested lever. S0-PI_hi<1 did not collapse NE (0.693 vs 0.698), contradicting the design prediction on this population.

Claim caliber: procedural, quasi-confirmatory, retrospective.
"Safe to shortlist" still not licensed (no engineer endpoint, no
prospective holdout, erroneous-exclusion unmeasured by humans).

## Files

`PREREGISTRATION.md`, `MANIFEST.json`, `run_shortlist.py`,
`results-confirm.json`, `per_query-confirm.csv`, `confirm.log`,
`review/` (protocol + results reviews), patch notes EN/ZH.
Deviations: exact-cmName family counting (noted pre-run); dev split
run pre-amendment for debugging; H5 paired CI not computed
(point + support only, per Amendment v2 descriptive label).
