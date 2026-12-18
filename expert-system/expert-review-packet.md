# HYB expert-system rules — expert review packet
## Provenance (read first)
These rules were **blind-authored by an external LLM agent** (Codex, xhigh) from a supplied schema and source whitelist (MUTCD Part 4; NCHRP Research Report 1111 Ch. 10 decision-tree *form*; HSM Part B process; PEDSAFE/BIKESAFE/STEP topic pointers; author mechanism reasoning). They are **not Maryland SHA design rules, not a transcription of CMF Clearinghouse decision trees, and not a published standard**. Exact predicates, mechanism-family compression, keyword mapping and conclusion strengths are own-words pilot encodings. Status in the source document is **DRAFT NOT FROZEN**; the SHA-256 freeze (`1a04a9c5…`) was an experimental byte-lock for non-circularity only, with zero engineering sign-off. 20/24 positive edges are unverified topic pointers and 4/24 are Tier A author reasoning: **0/24 independently verified**. No engineer or mapping audit has been done.
Preregistered result: catastrophic false exclusion **346/1,200 = 28.8%** (bar <1%), plain false exclusion 72.0%, Hit@5 0.1275 vs REF 0.1558, mapping coverage 33.3% of treatments. Attribution from recovery traces: of 346 catastrophic cases, 281 had an unmapped anchor treatment, 294 fired no rule, and dominant crash tokens were outside the 8-token vocabulary (cross median, head on, nighttime, wet road). Per-rule counts below therefore understate system-level exclusion; overlaps double-count.
## Independent LLM audits (not engineer review)
| Auditor | Reasonable | Questionable | Clearly-wrong | Clearly-wrong IDs |
|---|---:|---:|---:|---|
| agy (xhigh) | 8 | 17 | 7 | R16, R19, R20, R24, X02, X04, X05 |
| Codex (xhigh, adversarial) | 11 | 16 | 5 | R03, R19, R24, X04, X05 |
Agreement: both clearly-wrong on **R19, R24, X04, X05**; both reasonable on R08, R09, R12, X03, X06, X07. Disagreements: R03 (agy questionable / Codex clearly-wrong), R16, R20, X02 (agy clearly-wrong / Codex questionable-or-reasonable), R04, R10, R14, R15, R17 (agy questionable / Codex reasonable). Both found variant `06.Y` (right-turn restriction) unreachable dead code. Full audits: `audit-agy.md`, `audit-codex.md`.
## Rule table for expert review
| Rule | Antecedent → admitted family | Plain language EN | 中文 | Source tier | agy | Codex | Fired / anchor-candidate / anchor-excluded (recovery n=1,200) | Expert: agree / disagree / missing |
|---|---|---|---|---|---|---|---|---|
| R01 | vehicle/pedestrian + C=none-ish → MC-01 RRFB/PHB | Uncontrolled crossing: consider active warning/control | 无控制过街：考虑主动警示/控制 | G2U/G2P unverified | questionable | questionable | 0 / 11 / 11 | ☐ agree ☐ disagree ☐ missing: |
| R02 | ped + intersection + signal → MC-02 LPI/exclusive/turn separation | Signalized crossing: separate peds from turning vehicles in time | 信号口过街：行人与转弯车时间分离 | G2P unverified | questionable | questionable | 23 / 5 / 0 | ☐ agree ☐ disagree ☐ missing: |
| R03 | vehicle/pedestrian → MC-03 refuge/curb/markings/lighting | Any ped crash: crossing exposure/visibility | 任何行人事故：过街暴露/可见性 | G2P/G2U unverified | questionable | clearly-wrong | 59 / 2 / 0 | ☐ agree ☐ disagree ☐ missing: |
| R04 | rear end + signal → MC-04 signal recognition | Late signal recognition | 信号识别太晚 | Tier A | reasonable | questionable | 69 / 3 / 1 | ☐ agree ☐ disagree ☐ missing: |
| R05 | rear end + stop → MC-04 STOP recognition | Late STOP recognition | 停车标志识别太晚 | Tier A | questionable | questionable | 19 / 3 / 1 | ☐ agree ☐ disagree ☐ missing: |
| R06 | rear end + signal → MC-05 timing/progression/dilemma | Signal timing/queue/dilemma-zone | 信号配时/排队/两难区 | G1D unverified | reasonable | questionable | 69 / 31 / 16 | ☐ agree ☐ disagree ☐ missing: |
| R07 | rear end + intersection → MC-06 turn storage | Turning vehicles block through stream | 转弯车阻挡直行流 | G1D unverified | questionable | questionable | 120 / 6 / 3 | ☐ agree ☐ disagree ☐ missing: |
| R08 | angle + intersection + signal → MC-04 signal recognition | Missed signal indication | 未识别信号灯 | G1D unverified | reasonable | reasonable | 54 / 3 / 1 | ☐ agree ☐ disagree ☐ missing: |
| R09 | angle + intersection + stop → MC-04 STOP + sight distance | Missed STOP or cannot see cross traffic | 未识别停车标志或看不见横向交通 | G1D unverified | reasonable | reasonable | 30 / 3 / 1 | ☐ agree ☐ disagree ☐ missing: |
| R10 | angle + intersection + none-ish → MC-04 sight distance | Crossing-stream visibility | 横向交通可见性 | G1D unverified | questionable | reasonable | 0 / 3 / 1 | ☐ agree ☐ disagree ☐ missing: |
| R11 | angle + intersection → MC-07 roundabout/AWSC/signal | Reorganize crossing conflicts | 重组交叉冲突（环岛/全停/信号） | G1D unverified | questionable | questionable | 113 / 117 / 85 | ☐ agree ☐ disagree ☐ missing: |
| R12 | left turn + intersection + signal → MC-06 protected left turn | Protected left-turn phase | 左转保护相位 | G1D unverified | reasonable | reasonable | 28 / 6 / 3 | ☐ agree ☐ disagree ☐ missing: |
| R13 | left turn + intersection → MC-06 storage/restriction | Left-turn storage or restriction | 左转存储或限制 | G1D unverified | questionable | questionable | 35 / 6 / 3 | ☐ agree ☐ disagree ☐ missing: |
| R14 | left turn + intersection + stop → MC-04 sight distance | Left-turn sight restriction at STOP | 停车控制左转视距受限 | G1D unverified | questionable | reasonable | 6 / 3 / 1 | ☐ agree ☐ disagree ☐ missing: |
| R15 | left turn + intersection + none-ish → MC-04 sight distance | Left-turn sight restriction, residual control | 残余控制左转视距受限 | G1D unverified | questionable | reasonable | 0 / 3 / 1 | ☐ agree ☐ disagree ☐ missing: |
| R16 | left turn + intersection → MC-07 conversion | Reorganize left-turn conflicts by conversion | 以改造重组左转冲突 | G1D unverified | clearly-wrong | questionable | 35 / 117 / 85 | ☐ agree ☐ disagree ☐ missing: |
| R17 | run off road + non-intersection → MC-08 edge/rumble/shoulder | Departure prevention/initial recovery | 驶离预防/初始恢复 | G1D unverified | questionable | reasonable | 327 / 233 / 20 | ☐ agree ☐ disagree ☐ missing: |
| R18 | run off road + non-intersection → MC-09 roadside mitigation | Roadside hazard after departure | 驶离后路侧危害 | G1D unverified | questionable | questionable | 327 / 56 / 10 | ☐ agree ☐ disagree ☐ missing: |
| R19 | fixed object + non-intersection → MC-09 RC examination | Examine roadside object impact (sole RC) | 审查路侧物体碰撞（唯一RC） | G1D unverified | clearly-wrong | clearly-wrong | 137 / 56 / 10 | ☐ agree ☐ disagree ☐ missing: |
| R20 | sideswipe + non-intersection → MC-10 lane separation/merge | Segment lateral separation/merge | 路段横向分离/合流 | Tier A | clearly-wrong | questionable | 162 / 18 / 14 | ☐ agree ☐ disagree ☐ missing: |
| R21 | sideswipe + intersection → MC-10 path guidance | Intersection turning-path alignment | 路口转弯轨迹对齐 | Tier A | questionable | questionable | 22 / 18 / 14 | ☐ agree ☐ disagree ☐ missing: |
| R22 | bicycle + non-intersection → MC-11 bike lane separation | Longitudinal bicycle space | 纵向自行车空间分离 | G2B unverified | questionable | questionable | 31 / 19 / 5 | ☐ agree ☐ disagree ☐ missing: |
| R23 | bicycle + intersection + signal → MC-12 bike signal separation | Bicycle signal separation | 自行车信号分离 | G2B unverified | questionable | questionable | 6 / 0 / 0 | ☐ agree ☐ disagree ☐ missing: |
| R24 | bicycle + intersection → MC-12 geometry/markings/box | Bicycle crossing geometry/guidance | 自行车过街几何/引导 | G2B unverified | clearly-wrong | clearly-wrong | 30 / 0 / 0 | ☐ agree ☐ disagree ☐ missing: |
| X01 | C=signal → excludes MC-01/STOP/sight/AWSC/new signal | Existing-signal boundary | 已有信号边界 | Tier A | questionable | questionable | — (exclusion rule) | ☐ agree ☐ disagree ☐ missing: |
| X02 | C=stop → excludes MC-01/existing-signal | Existing-stop boundary | 已有停车控制边界 | Tier A | clearly-wrong | reasonable | — (exclusion rule) | ☐ agree ☐ disagree ☐ missing: |
| X03 | C=none-ish → excludes existing signal/STOP mechanisms | Residual-control boundary | 残余控制边界 | Tier A | reasonable | reasonable | — (exclusion rule) | ☐ agree ☐ disagree ☐ missing: |
| X04 | I=no → excludes intersection mechanisms + MC-06 | Non-intersection boundary | 非路口边界 | Tier A | clearly-wrong | clearly-wrong | — (exclusion rule) | ☐ agree ☐ disagree ☐ missing: |
| X05 | I=yes → excludes roadside/edge/lateral/longitudinal-bike | Intersection boundary | 路口边界 | Tier A | clearly-wrong | clearly-wrong | — (exclusion rule) | ☐ agree ☐ disagree ☐ missing: |
| X06 | vehicle/pedestrian → RRFB standard restriction review | RRFB restriction/exception review | RRFB限制/例外审查 | Tier S unverified | reasonable | reasonable | — (exclusion rule) | ☐ agree ☐ disagree ☐ missing: |
| X07 | every admission → inventory review | Existing-device inventory | 已有设施盘点 | Tier A | reasonable | reasonable | — (exclusion rule) | ☐ agree ☐ disagree ☐ missing: |
| X08 | non-pedestrian → excludes pedestrian families | Pedestrian diagnostic boundary | 行人诊断边界 | Tier A | questionable | questionable | — (exclusion rule) | ☐ agree ☐ disagree ☐ missing: |

## Georgia Ave worked trace (illustrative, constructed from demo diagnosis)
Demo corridor MD 97 Georgia Ave: 791 crashes (2024–25), 30 pedestrian, 11 at marked crosswalks, 8 of those signal-controlled. Illustrative HYB trace for a signal-controlled marked-crosswalk pedestrian crash (`T=vehicle/pedestrian, I=yes, C=signal`): R02 fires (MC-02 temporal separation: LPI / exclusive phase / turn separation — check turning-vehicle conflict, Q03/Q06), R03 fires (MC-03 refuge/curb/markings/lighting — check exposure, Q01/Q02/Q16), R01 does not fire (C≠none-ish; RRFB/PHB not admitted at a signalized crossing), X01 boundary applies, X06/X07 reviews attach (RRFB restriction not triggered; inventory existing devices). Output is a candidate set with verification checklist, **not a ranking and not an installation recommendation**; if turning conflict is absent, R02 mechanism is falsified at the site. For an uncontrolled marked-crosswalk crash (`C=none-ish`), R01+R03 fire instead and PHB/RRFB eligibility (lanes, speed, AADT) must be verified — the schema cannot establish it.
## Questions for transportation experts
1. Which clearly-wrong rules (R19/R24/X04/X05 consensus; R03/R16/R20/X02 disputed) should be rewritten, split, or retired first?
2. Is X02 wrong at two-way-stop intersections where the major-road crossing is uncontrolled (RRFB/PHB site), as agy argues?
3. Should any rule carry RC (recommended-candidate) on this schema, or should all be PA/II until movement/geometry fields exist?
4. Which missing mechanism families are mandatory before any exclusion use: speed management, friction/drainage, opposing-direction/median, general lighting, access management/RCUT, sidewalk continuity, queue-end warning?
5. What schema fields are minimum viable: crossing involvement, movement/turning, departure direction, approach-level control (TWSC vs AWSC), lanes/speed/AADT, existing devices, dark/wet?
6. Are MC family groupings readable/common-sense (esp. MC-07 roundabout=AWSC=signal, MC-10 lateral, MC-01 RRFB vs PHB), or must variants be gated separately?
7. Which source edges can you verify at branch/cell level (NCHRP 1111 Ch.10, PEDSAFE, BIKESAFE, STEP, MUTCD Part 4), and which pointers are wrong?
8. What false-exclusion rate would be acceptable for engineer-supervised screening, and on what validation set (real agency records vs synthetic anchors)?

## Review form
Use `review-form.csv` (one row per rule: agree/disagree/missing, severity, comment, suggested rewrite, source citation). Please return with reviewer role/affiliation and date; disagreements with both LLM audits are especially valuable.
