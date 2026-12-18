# KE pilot preregistration (draft frozen before validation run)

Date: 2026-12-17. Author role: LLM editor/auditor; rules traceable to
authoritative sources or flagged elicited/simulation. Bo approved proper
5-step KE pilot.

## Design
- Patterns (6): vehicle/pedestrian; rear end; angle/left turn;
  run off road/fixed object; sideswipe; vehicle/bicycle.
- Admission semantics: candidate screening (potentially-applicable), NOT
  installation recommendation. Three-valued logic: unknown != pass;
  unknown generates verification item, conditional admission retained.
- Gate = KE rules admit mechanism families; downstream REF v3 order +
  scope/confidence abstention unchanged (comparability with blind HYB).
- Contamination disclosure: designers know aggregate blind-HYB failure
  (FE 28.8%, mapping 33.3%), not per-query outcomes. Same seeds for
  comparability = reanalysis; fresh-seed confirmation set also run.

## Primary bars (recovery set, catastrophic false exclusion primary)
1. Catastrophic FE rate < 5% point and one-sided 95% upper < 7%
   (blind HYB 28.8%/31.0%; scale-up target <1% NOT claimed at pilot).
2. Mapping coverage > 60% of 1,290 treatments (blind 33.3%).
3. Hit@5 >= 0.140 recovery (blind 0.1275, REF 0.1558).
4. False accept hard: point <= REF and coverage (answered rate) >= 60%
   hard (blind HYB 31.7% bought FA=0; joint criterion prevents
   abstention-buying).
5. Noise p=0.20: confident error on clean-unanswerable <= REF.
Kill: FE >=10% or coverage <50% => no scale-up, negative report.
Scale-up GO requires all bars + fresh-seed FE <5% + provenance >=80%
edges source-traced (locator verified or flagged unverified honestly).

## Metrics
Same definitions as expert/run_hyb.py: catastrophic FE (REF tier1>=1 and
admitted tier1=0), plain FE, Hit@5, FA|unanswerable, answered rate,
trade-off strict recall, noise SVR/confident error, mapping coverage,
attrition, audit ops. Paired bootstrap Hit@5 diff vs REF.

## Amendment after protocol review (before KE run)
Same-seed = developmental pilot, not confirmation. Pilot gate: FE<=5%
point, upper<=6.5%; coverage>=55%; Hit@5 paired diff vs REF lower>-0.02;
FA joint with coverage; mapping treatment coverage reported (query-mapped
also). Kill FE>10%/coverage<45%. Fresh-seed recovery+hard run same frozen
rules; scale-up requires fresh FE<=2% upper<=3%, coverage>=65% etc.
Unmapped = abstain/conditional, never hard exclude by mapping alone:
admission is family-level candidate screening per NCHRP1111/PEDSAFE/
BIKESAFE semantics (candidate set, non-exhaustive, not ranking).

## Iteration 2 (disclosed, after iteration-1 run)
Iteration1 FE 20.75% same-seed / 20.58% fresh: catastrophic cases are
context-token diagnoses (nighttime, wet road, head on, cross median,
speed related...) with no pattern rule firing -> empty gate = exclusion.
Per protocol anti-gaming (unmapped abstain, never exclude) and source
candidate-set semantics: unrecognized/context-only diagnosis admits all
families conditionally + verification flag (gate does not narrow).
Iteration1 seeds burned as dev; confirmation uses new fresh seeds
recovery 20270102 / hard 20270103. Iteration count = 2.
