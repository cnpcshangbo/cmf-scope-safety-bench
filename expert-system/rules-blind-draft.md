# rules-blind-draft.md

**Highway-safety expert-system gate — L1 pilot rule base**

- **Date** — 2026-12-17
- **Version** — `v0.2-blind-draft`
- **Status** — **DRAFT NOT FROZEN**
- **Mapping version** — `map-v0.2-blind-draft`
- **Intended use** — Mechanism-based candidate screening for subsequent engineering and evidence review.

## 1. Scope and interpretation

### 1.1 Blind declaration

The initial draft was developed from the supplied schema, design semantics, source whitelist and mechanism knowledge.

**Revision note — v0.2.** This revision follows internal mechanism-coverage feedback only. The author read the preceding blind draft and the supplied revision instructions. No other files, datasets, test queries, per-query results, outcome data, Clearinghouse counts or treatment-frequency information were consulted. The revision remains blind.

The changes broaden mechanism families, improve diagnostic branching, distinguish family-level source provenance from authored implementation choices, and revise the logical coverage audit.

Source pointers identify proposed authorities for verification. No individual source passage, treatment-matrix entry or decision-tree branch has been independently verified during this revision.

All coverage counts in this document are deductive properties of the specified schema and rules.

### 1.2 Budget compliance

- 12 mechanism families.
- 6 diagnosis patterns.
- 24 positive rules.
- 8 exclusion or exclusion-review rules.
- At most 3 atomic schema conditions per positive or exclusion rule.
- No severity-dependent rules.
- No numerical crash modification factors, effect estimates, evidence ratings or popularity triggers.

A mechanism family groups interventions addressing a shared causal mechanism. Individual treatment variants retain their operational distinctions, eligibility requirements and mapping traces.

A rule can admit several variants within one family. It cannot implicitly admit every variant when its diagnostic scope supports only a subset.

### 1.3 How to read a firing

Admission means that a mechanism deserves consideration within the specified diagnostic scope. It carries no assertion that a particular installation is appropriate, feasible, lawful or effective at the site.

The four conclusion strengths are:

- `P` — **prohibited**. An applicable governing standard establishes a prohibition and all necessary applicability facts are established.
- `RC` — **recommended-candidate**. Include the mechanism in engineering review because the diagnosis directly identifies the relevant mechanism with unusually little additional interpretation.
- `PA` — **potentially-applicable**. The mechanism is plausible, with substantial diagnostic distinctions still unresolved.
- `II` — **insufficient-information**. Retain the conditional candidate and identify the information needed to resolve it.

`PA` is the default positive strength. The available schema describes crash categories, intersection relationship and broad control regimes. It generally cannot establish movement trajectories, existing installations, physical deficiencies or treatment eligibility.

Only R19 carries nominal `RC`. Its justification is limited to examination of the roadside object-impact mechanism. Individual interventions within that family require separate verification.

`RC` and `PA` describe candidate-screening conclusions. Neither constitutes an installation recommendation.

Strengths must never be converted into scores, sorting weights or evidence rankings.

Exclusions have three distinct types:

- `prohibited-by-standard` — a binding restriction supported by Tier S.
- `mechanism-inapplicable` — outside the mechanism or diagnostic scope represented by this rule base.
- `already-present-device unknown` — an inventory question that prevents assuming a new installation is needed.

A mechanism exclusion has no legal meaning. An unresolved inventory question has no exclusionary force by itself.

### 1.4 Input and matching contract

The following field aliases are used throughout.

- `T` — crash token.
- `I` — intersection-related status.
- `C` — traffic control.
- `V` — severity.

The crash-token vocabulary is:

- `vehicle/pedestrian`
- `rear end`
- `angle`
- `left turn`
- `run off road`
- `fixed object`
- `sideswipe`
- `vehicle/bicycle`

The intersection vocabulary is `yes`, `no` and `unknown`.

The control vocabulary is `signal`, `stop`, `none-ish` and `unknown`.

Severity retains the four values supplied in the original schema. No new severity category is introduced.

`C=none-ish` denotes the supplied residual non-signal category. It does not establish an uncontrolled crossing, the absence of a YIELD sign or the absence of other traffic-control devices.

`I=no` does not establish the absence of an upstream or downstream traffic-control device.

Control refers to the existing control relevant to the indexed conflict. A proposed conversion to another control regime is an intervention, never an assumed input condition.

Each condition is labelled `H` for hard or `S` for soft. All executable conditions in this draft are hard diagnostic boundaries.

For a hard equality condition:

1. Equality to the specified known value produces a match.
2. A different known value produces a mismatch.
3. An unknown value produces an unknown result and a verification item.

For a hard inequality condition, a known unequal value matches and a known equal value mismatches. An unknown input remains unknown. The sole inequality in this draft concerns the validated crash token in X08.

For a conjunction:

- Any mismatch prevents firing.
- With no mismatch, one or more unknown conditions produce conditional admission at `II`.
- With all conditions matched, the rule produces its stated nominal strength.
- A conditional record preserves the nominal strength it could attain following verification.

Record all applicable mismatch codes, including when another condition is unknown.

Verification items belonging solely to a blocked rule may remain in its diagnostic trace without entering the active checklist.

The crash-token vocabulary contains no unknown token. Missing or invalid tokens are input-validation failures and must be distinguished from genuine A1 cases.

When multiple tokens are explicitly supplied, evaluate each token independently and retain its individual trace. Never infer another crash token from the primary token.

Severity is accepted and preserved for subsequent review. No rule reads it. Unknown severity therefore creates no L1 verification requirement.

### 1.5 Reason and verification codes

The following codes are normative shorthand within this draft.

| Code | Meaning |
|---|---|
| `FT` | The supplied crash token differs from the required token. |
| `FP` | A non-pedestrian token was required and `vehicle/pedestrian` was supplied. |
| `FY` | `I=yes` was required and `I=no` was supplied. |
| `FN` | `I=no` was required and `I=yes` was supplied. |
| `FG` | `C=signal` was required and a different known control was supplied. |
| `FS` | `C=stop` was required and a different known control was supplied. |
| `FU` | `C=none-ish` was required and a different known control was supplied. |
| `VI` | Determine whether the crash is intersection-related. |
| `VC` | Establish the governing traffic control for the relevant conflict. |
| `VT` | Validate the submitted crash token when input validation fails. |
| `NO-ADMISSION` | No positive admission exists for an admission-dependent review. |

`VI` and `VC` must preserve the alternative values required by each conditional rule.

Every mismatch code must retain its originating rule identifier. A deduplicated checklist must retain links to every originating rule.

### 1.6 Off-schema verification items

The following items describe information unavailable to the L1 matcher. They are engineering-review questions, never additional executable antecedents.

| Code | Required review |
|---|---|
| `Q00` | Inventory existing devices, treatments, operating modes, condition and planned changes. |
| `Q01` | Identify the exact crossing, approach controls, markings, warning signs, beacon types, roundabout context and channelizing islands. |
| `Q02` | Establish crossing demand, lane count, crossing distance, operating speed, AADT, pedestrian exposure, lighting and sight distance. |
| `Q03` | Establish pedestrian phase operation, permitted turning movements, turning volumes, accessible indications and relevant conflict timing. |
| `Q04` | Examine signal-face visibility, approach alignment, detection distance, queue extent, existing backplates and signal conspicuity. |
| `Q05` | Examine STOP-sign placement, conspicuity, advance visibility, approach speed and evidence of late recognition. |
| `Q06` | Establish movement paths, conflicting volumes, turn permissions, phase sequence, storage, turning queues and available protected operation. |
| `Q07` | Inspect intersection sight triangles, obstructions, approach grades, operating speeds and available gap visibility. |
| `Q08` | Establish departure direction, vehicle path, shoulder width, pavement condition, bicycle use, noise constraints and recovery space. |
| `Q09` | Identify struck or reachable objects, their position and function, impact paths, roadside geometry, clear-zone conditions, slopes and shielding feasibility. |
| `Q10` | Determine sideswipe direction, lane-change involvement, lane geometry, pavement-marking condition and visibility. |
| `Q11` | Establish bicycle travel direction, motor-vehicle speeds and volumes, bicycle demand, available width, access points and facility continuity. |
| `Q12` | Reconstruct bicycle crossing paths, vehicle turns, signal permissions, detection, clearance needs and conflict overlap. |
| `Q13` | Examine signal timing, progression, arrivals, queue formation, spillback, approach speeds, detection and dilemma-zone operation. |
| `Q14` | Examine turning deceleration, available storage, through-lane blockage, access spacing, lane balance and downstream receiving capacity. |
| `Q15` | Establish existing intersection form, control extent, approach volumes, conflict paths, operating speeds, control warrants and conversion feasibility. |
| `Q16` | Examine pedestrian refuge dimensions, accessible routes, curb geometry, drainage, parking, turning paths and opportunities to shorten or stage a crossing. |
| `Q17` | Examine lane continuity, merge and weave geometry, lateral clearance, lane drops, turning radii, path guidance and receiving-lane alignment. |
| `Q18` | Assess roadside hazard severity, barrier need, offset, deflection space, terminals, transitions, recovery opportunities and consequences of introducing a barrier. |
| `Q19` | Assess bicycle crossing alignment, setbacks, visibility, intersection protection, refuge space, markings and continuity through conflict points. |

Every admitted family receives `Q00` and its rule-specific items.

Unresolved off-schema questions remain visible even when all schema conditions match. They cannot be treated as favourable findings.

### 1.7 Freeze procedure

Before evaluation, resolve reviewer comments and increment the version if any operational content changes.

Finalize the rule text and mapping specification together as a UTF-8 document with LF line endings.

Compute a SHA-256 digest over the exact frozen file bytes.

Record the digest, version, freeze date, source-version register and reviewer approval in a separate immutable freeze manifest.

Keep later revisions distinct and preserve their previous manifests.

**Freeze hash** — Pending freeze. No digest is asserted in this draft.

## 2. Mechanism treatment families

The 12 family identifiers are stable within this version. Their definitions supersede the narrower v0.1 class definitions.

Each family addresses one shared conflict mechanism or one stage of a conflict sequence. Variant identifiers preserve distinctions that affect applicability, exclusions and treatment-name mapping.

The keyword expressions use the deterministic grammar in Section 8. The listed expressions form the executable vocabulary for this draft. Examples discussed in explanatory prose do not independently extend that vocabulary.

### MC-01 — Active pedestrian crossing warning or control

**Shared mechanism.** An active indication draws approaching drivers' attention to pedestrian crossing demand or assigns a stopping requirement during pedestrian service.

**Grouping rationale.** RRFBs and pedestrian hybrid beacons both respond to a crossing demand that drivers might otherwise fail to recognize or accommodate. Their indications, driver obligations and standards requirements differ.

**Variants and positive mapping**

- `01.W` — Active warning. `ADD("rectangular rapid flashing beacon" | "rrfb")`
- `01.H` — Pedestrian hybrid control. `ADD("pedestrian hybrid beacon" | "phb" | "hawk beacon" | "high intensity activated crosswalk beacon")`

**Negative keywords**

- Family-wide — `"school zone beacon"`, `"emergency vehicle beacon"`, `"railroad crossing"`, `"speed feedback"`, `"traffic signal removal"`, `"deactivate"`.
- `01.W` — `"pedestrian hybrid beacon"`, `"phb"`, `"hawk"`, `"circular flashing beacon"`, `"conventional traffic signal"`.
- `01.H` — `"rectangular rapid flashing beacon"`, `"rrfb"`, `"flashing warning beacon"`, `"full traffic signal"`.

**Ambiguity.** A generic pedestrian beacon does not establish the technology or indication sequence. A hybrid beacon must retain its own eligibility review. The RRFB restriction in X06 applies exclusively to `01.W`.

### MC-02 — Pedestrian and turning-vehicle temporal separation

**Shared mechanism.** Modify pedestrian service relative to conflicting vehicle movements to reduce simultaneous occupation of the crossing.

**Grouping rationale.** A pedestrian head start, exclusive pedestrian service and a turn restriction during pedestrian service address the timing of the same crossing conflict. The amount of separation differs.

**Variants and positive mapping**

- `02.L` — Leading pedestrian service. `ADD("leading pedestrian interval" | "pedestrian leading interval" | "lpi")`
- `02.E` — Exclusive pedestrian service. `ADD("exclusive pedestrian phase" | "exclusive pedestrian signal phase" | "pedestrian scramble" | "all pedestrian phase")`
- `02.T` — Pedestrian-service turn separation. `ACT("prohibit turns during pedestrian phase" | "restrict turning movements during pedestrian phase" | "prohibit right turn on red during pedestrian service")`

**Negative keywords**

- Family-wide — `"leading bicycle interval"`, `"bicycle only"`, `"pedestrian detection only"`, `"countdown"`, `"pedestrian clearance only"`, `"remove pedestrian phase"`.
- `02.L` — `"exclusive pedestrian phase"`, `"scramble"`.
- `02.E` — `"concurrent"`, `"permissive turns"`, `"leading pedestrian interval"`.
- `02.T` — `"all day turn prohibition"`, `"unrestricted turns"`.

**Ambiguity.** Longer pedestrian clearance, accessible indications and countdown displays do not establish separation from a conflicting vehicle movement. A general turn prohibition belongs to MC-06 when its scope is independent of pedestrian service.

### MC-03 — Pedestrian crossing exposure and visibility

**Shared mechanism.** Reduce the distance or time pedestrians spend exposed to motor traffic, provide an intermediate refuge, or improve mutual recognition within the exposed crossing area.

**Grouping rationale.** Refuge, crossing geometry, markings and lighting address the pedestrian's exposure to an approaching vehicle at a crossing. Geometric treatments change the exposed path. Visibility treatments change the opportunity to recognize that exposure.

**Variants and positive mapping**

- `03.R` — Refuge or staged crossing. `ADD("pedestrian refuge island" | "pedestrian crossing island" | "raised pedestrian refuge median" | "raised median with pedestrian refuge" | "median refuge island")`
- `03.G` — Shortened crossing. `ADD("curb extension" | "pedestrian curb extension" | "crosswalk bulb out" | "pedestrian bulb out")` or `ACT("shorten pedestrian crossing distance")`
- `03.M` — Crossing markings. `ADD("marked crosswalk" | "high visibility crosswalk" | "high visibility crosswalk marking" | "continental crosswalk" | "ladder crosswalk" | "zebra crosswalk")`
- `03.L` — Crossing illumination. `ADD("crosswalk lighting" | "pedestrian crossing lighting" | "enhanced crosswalk illumination")` or `ACT("improve crosswalk lighting" | "improve pedestrian crossing illumination")`

**Negative keywords**

- Family-wide — `"remove crosswalk"`, `"unmark crosswalk"`, `"remove pedestrian refuge"`, `"accessible signal"`, `"flashing beacon"`, `"pedestrian hybrid beacon"`.
- `03.R` — `"median barrier"`, `"median cable barrier"`, `"median opening closure"`, `"landscaped median only"`.
- `03.G` — `"curb ramp only"`, `"shoulder widening"`, `"increase crossing distance"`.
- `03.M` — `"stop line"`, `"lane line"`, `"advance yield line"`, `"unmarked"`.
- `03.L` — `"signal lighting"`, `"roadway lighting only"`, `"intersection lighting only"`.

**Ambiguity.** A generic median does not establish pedestrian refuge. A generic lighting project does not establish crossing illumination. Markings can improve recognition without shortening the crossing. Their presence alone cannot establish sufficiency for the roadway conditions.

### MC-04 — Recognition of intersection control and conflicting traffic

**Shared mechanism.** Improve the timely acquisition of visual information needed to recognize a control requirement or detect a conflicting traffic stream.

**Grouping rationale.** Signal enhancement, STOP-control enhancement and sight-triangle restoration improve different visual inputs to an approach decision. The rule must identify which visual input warrants investigation.

**Variants and positive mapping**

- `04.S` — Signal recognition. `ADD("signal backplate" | "traffic signal backplate" | "retroreflective signal backplate" | "retroreflective border on signal backplate" | "larger traffic signal lens" | "supplemental signal face" | "advance signal warning sign")` or `ACT("improve traffic signal visibility" | "increase traffic signal lens size")`
- `04.T` — STOP-control recognition. `ADD("oversized stop sign" | "larger stop sign" | "retroreflective strip on stop sign support" | "supplemental stop sign" | "stop ahead sign")` or `ACT("increase stop sign size" | "enhance stop sign visibility")`
- `04.G` — Visibility of conflicting traffic. `ACT("improve intersection sight distance" | "clear intersection sight triangle" | "remove intersection sight obstruction" | "restore intersection sight distance" | "clear vegetation from intersection sight triangle")`

**Negative keywords**

- Family-wide — `"signal coordination"`, `"signal timing"`, `"new traffic signal"`, `"all way stop conversion"`, `"traffic signal removal"`.
- `04.S` — `"stop sign"`, `"yellow interval"`, `"dilemma zone"`, `"pedestrian signal"`.
- `04.T` — `"new stop control"`, `"all way stop"`, `"remove stop"`, `"stop line"`, `"traffic signal"`.
- `04.G` — `"stopping sight distance"`, `"passing sight distance"`, `"signal visibility"`, `"sign visibility"`, `"horizontal curve"`.

**Ambiguity.** Improving the visibility of an existing control differs from changing right-of-way assignment. Sight-distance work requires explicit intersection or crossing-stream context. A failure to detect a conflicting vehicle can occur despite correct recognition of the governing sign.

### MC-05 — Signal approach timing, progression and stopping decisions

**Shared mechanism.** Modify the timing or detection of vehicle service to reduce abrupt stopping, unexpected queue encounters or unstable stop-or-proceed decisions on signal approaches.

**Grouping rationale.** Coordination, change-interval review and dilemma-zone detection address the relationship between approaching traffic and the timing of signal service.

**Variants and positive mapping**

- `05.C` — Progression and queue management. `ADD("traffic signal coordination" | "signal coordination" | "coordinated signal timing" | "adaptive signal control" | "queue responsive signal control")` or `ACT("coordinate traffic signals" | "optimize signal progression" | "retime traffic signals")`
- `05.Y` — Change and clearance intervals. `ACT("increase yellow change interval" | "adjust yellow change interval" | "adjust yellow clearance interval" | "adjust all red clearance interval" | "revise signal change interval")`
- `05.D` — Dilemma-zone management. `ADD("dilemma zone protection" | "dilemma zone detection" | "advance vehicle detection for dilemma zone protection" | "dilemma zone warning system")`

**Negative keywords**

- Family-wide — `"remove traffic signal"`, `"install new traffic signal"`, `"pedestrian timing"`, `"bicycle timing"`, `"protected left turn phase"`, `"signal backplate"`.
- `05.C` — `"uncoordinate"`, `"remove coordination"`, `"pedestrian coordination only"`.
- `05.Y` — `"pedestrian clearance"`, `"yellow arrow"`, `"flashing yellow"`.
- `05.D` — `"pedestrian detection"`, `"bicycle detection"`, `"railroad detection"`, `"detection removal"`.

**Ambiguity.** A generic detector or signal upgrade does not establish a stopping-decision mechanism. An interval adjustment is direction-sensitive and requires engineering review. A name indicating retiming does not establish which interval changed or whether the change is appropriate.

### MC-06 — Turning-movement separation, storage and restriction

**Shared mechanism.** Separate turning vehicles from conflicting through movements or remove their opportunity to obstruct or cross a conflicting traffic stream.

**Grouping rationale.** Protected service separates movements in time. Turn lanes and storage separate vehicles in space. Turn restrictions remove selected movements. Each addresses interference created by a turning movement.

**Variants and positive mapping**

- `06.P` — Protected left-turn service. `ADD("protected left turn phase" | "protected left turn phasing" | "protected only left turn phase" | "protected only left turn phasing" | "exclusive protected left turn phase")` or the directional conversion in Section 8.
- `06.L` — Left-turn lane or storage. `ADD("left turn lane" | "exclusive left turn lane" | "left turn storage lane" | "left turn bay" | "two way left turn lane")` or `ACT("extend left turn lane" | "lengthen left turn bay" | "increase left turn storage")`
- `06.R` — Right-turn lane or storage. `ADD("right turn lane" | "exclusive right turn lane" | "right turn deceleration lane" | "right turn bay")` or `ACT("extend right turn lane" | "lengthen right turn bay" | "increase right turn storage")`
- `06.X` — Left-turn restriction. `ADD("left turn restriction" | "left turn prohibition")` or `ACT("prohibit left turns" | "restrict left turns")`
- `06.Y` — Right-turn restriction. `ADD("right turn restriction" | "right turn prohibition")` or `ACT("prohibit right turns" | "restrict right turns" | "prohibit right turn on red")`

**Negative keywords**

- Family-wide — `"remove turn lane"`, `"remove left turn lane"`, `"remove right turn lane"`, `"eliminate turn restriction"`, `"permit previously prohibited"`, `"during pedestrian phase"`, `"during pedestrian service"`.
- `06.P` — `"protected permissive"`, `"permissive protected"`, `"permissive only"`, `"flashing yellow arrow"`, `"remove protection"`.
- `06.L` and `06.R` — `"through lane only"`, `"bicycle lane"`, `"parking lane"`, `"remove storage"`, `"shorten turn lane"`.
- `06.X` and `06.Y` — `"remove prohibition"`, `"allow turns"`, `"restore turning"`.

**Ambiguity.** A protected phase does not establish that permissive operation has been eliminated. Preserve the distinction between explicitly protected-only operation and protection of unspecified extent. A turn lane does not establish adequate length, and a restriction can transfer traffic to another conflict.

### MC-07 — Intersection conflict-geometry and control conversion

**Shared mechanism.** Restructure how crossing, merging or turning movements interact by changing intersection form or right-of-way assignment.

**Grouping rationale.** Roundabouts, all-way stop control and conventional signalization change the organization of conflicting movements. They are alternative forms of intersection operation with different prerequisites.

**Variants and positive mapping**

- `07.R` — Roundabout conversion. `ADD("roundabout" | "modern roundabout" | "single lane roundabout" | "multilane roundabout" | "mini roundabout")` or `ACT("convert intersection to roundabout" | "convert signalized intersection to roundabout" | "convert stop controlled intersection to roundabout")`
- `07.A` — All-way stop control. `ADD("all way stop control" | "four way stop control" | "multiway stop control")` or `ACT("convert two way stop control to all way stop control" | "convert two way stop to all way stop")`
- `07.S` — Conventional signalization. `ADD("traffic control signal" | "traffic signal" | "new traffic signal" | "intersection signalization")` or `ACT("signalize intersection" | "convert unsignalized intersection to signalized intersection" | "convert stop controlled intersection to signal control")`

**Negative keywords**

- Family-wide — `"backplate"`, `"signal retiming"`, `"signal coordination"`, `"stop sign visibility"`, `"pedestrian hybrid beacon"`, `"rrfb"`.
- `07.R` — `"traffic circle landscaping"`, `"roundabout removal"`, `"roundabout signing only"`, `"roundabout lighting only"`.
- `07.A` — `"remove all way stop"`, `"convert all way stop to two way stop"`, `"oversized stop sign"`.
- `07.S` — `"remove traffic signal"`, `"signal removal"`, `"pedestrian signal only"`, `"signal head replacement"`, `"replace existing signal"`.

**Ambiguity.** A generic signal improvement does not establish conversion. A STOP-sign enhancement does not establish all-way control. A stop-coded intersection may already operate under all-way control. Conversion requires independent evaluation of the existing form, applicable warrants, operating conditions and alternative conflict patterns.

### MC-08 — Roadway-edge departure prevention and initial recovery

**Shared mechanism.** Improve recognition of the roadway edge, warn of unintended outward drift or provide usable space for an initial recovery manoeuvre.

**Grouping rationale.** Edge delineation, rumble treatments and usable shoulders act before or during the initial departure. Their sensory and geometric functions differ, but each addresses loss of position at the roadway boundary.

**Variants and positive mapping**

- `08.R` — Audible or tactile edge warning. `ADD("shoulder rumble strip" | "edge line rumble strip" | "edge line rumble stripe" | "edgeline rumble strip" | "edge line rumble treatment")`
- `08.D` — Roadway-edge delineation. `ADD("wider edge line" | "wide edge line" | "raised pavement marker on edge line" | "roadside delineator" | "curve delineator" | "chevron alignment sign")` or `ACT("enhance edge line delineation" | "improve horizontal curve delineation")`
- `08.S` — Shoulder recovery space. `ADD("paved shoulder" | "wider paved shoulder" | "safety edge")` or `ACT("widen shoulder" | "pave shoulder" | "widen paved shoulder" | "reduce pavement edge drop off")`

**Negative keywords**

- Family-wide — `"intersection approach rumble"`, `"transverse rumble"`, `"speed hump"`, `"median barrier"`, `"guardrail"`.
- `08.R` — `"centerline"`, `"center line"`, `"transverse"`, `"combined centerline"`.
- `08.D` — `"same direction lane line"`, `"broken white lane line"`, `"intersection lane extension"`, `"centerline only"`.
- `08.S` — `"remove shoulder"`, `"narrow shoulder"`, `"shoulder closure"`, `"bicycle lane conversion"`.

**Ambiguity.** An unspecified rumble strip does not establish its location. Shoulder work requires confirmation of usable recovery width and the actual departure path. Edge guidance cannot independently address a hazard reached after recovery has failed.

### MC-09 — Roadside recovery and object-impact mitigation

**Shared mechanism.** Reduce the likelihood or consequences of contact with a reachable roadside hazard after a vehicle has departed its intended path.

**Grouping rationale.** Object removal, clear-zone improvement, breakaway design and shielding act on the post-departure environment. Some remove the impact opportunity, while others change the object or impact encountered.

**Variants and positive mapping**

- `09.O` — Hazard removal or relocation. `ACT("remove roadside fixed object" | "relocate roadside fixed object" | "remove roadside obstacle" | "relocate utility pole" | "remove roadside tree" | "relocate roadside utility pole")`
- `09.C` — Clear-zone and terrain improvement. `ADD("wider clear zone" | "recoverable roadside slope")` or `ACT("increase clear zone" | "widen clear zone" | "flatten roadside slope" | "improve roadside clear zone" | "flatten foreslope")`
- `09.B` — Breakaway or yielding support. `ADD("breakaway sign support" | "breakaway utility pole" | "breakaway roadside support")` or `ACT("replace rigid sign support with breakaway support")`
- `09.S` — Shielding or impact attenuation. `ADD("roadside guardrail" | "guardrail" | "roadside barrier" | "roadside cable barrier" | "crash cushion" | "impact attenuator" | "energy absorbing guardrail terminal")` or `ACT("shield roadside obstacle" | "shield roadside fixed object")`

**Negative keywords**

- Family-wide — `"median crossover"`, `"median barrier"`, `"work zone barrier"`, `"pedestrian barrier"`, `"bicycle barrier"`, `"tree planting"`.
- `09.O` — `"install utility pole"`, `"replace removed obstacle"`, `"remove guardrail"`, `"remove crash cushion"`.
- `09.C` — `"reduce clear zone"`, `"steepen roadside slope"`, `"clear intersection sight triangle"`.
- `09.B` — `"rigid replacement"`, `"non breakaway"`.
- `09.S` — `"barrier removal"`, `"remove barrier"`, `"guardrail removal"`, `"remove guardrail"`, `"bridge rail only"`.

**Ambiguity.** Shielding introduces another object into the roadside environment. It requires comparison with the unshielded hazard and other available measures. A median barrier intended for opposing-direction crossover prevention falls outside this roadside family. A fixed-object token does not identify the object's function or confirm that it lies outside the travelled way.

### MC-10 — Lateral vehicle-path separation and continuity

**Shared mechanism.** Reduce unintended overlap between adjacent vehicle paths by clarifying boundaries, providing lateral clearance or improving continuity through lane changes, merges and turning movements.

**Grouping rationale.** Lane delineation, lateral separation, merge geometry and intersection path guidance address distinct sources of adjacent-path encroachment.

**Variants and positive mapping**

- `10.D` — Same-direction lane delineation. `ADD("wider white lane line" | "wide broken white lane line" | "same direction lane line" | "raised pavement marker on lane line")` or `ACT("widen white lane line" | "refresh broken white lane line")`
- `10.L` — Lateral clearance and lane separation. `ADD("wider travel lane" | "painted buffer between traffic lanes" | "lane separation buffer")` or `ACT("widen travel lane" | "increase lateral separation between traffic lanes")`
- `10.M` — Merge and weave continuity. `ADD("auxiliary lane between ramps" | "extended acceleration lane" | "longer merge lane")` or `ACT("extend acceleration lane" | "lengthen merge lane" | "improve lane continuity")`
- `10.I` — Intersection path guidance. `ADD("intersection lane extension" | "dotted lane extension through intersection" | "turn path marking" | "turning guide line" | "intersection lane channelization")` or `ACT("improve receiving lane alignment" | "realign intersection lanes")`

**Negative keywords**

- Family-wide — `"bicycle lane"`, `"pedestrian crossing"`, `"parking space"`, `"opposing traffic"`, `"median barrier"`, `"roadside guardrail"`.
- `10.D` — `"edge line"`, `"edgeline"`, `"centerline"`, `"center line"`, `"yellow line"`, `"lane extension"`.
- `10.L` — `"shoulder widening"`, `"road diet"`, `"narrow travel lane"`, `"remove buffer"`.
- `10.M` — `"turn lane"`, `"remove auxiliary lane"`, `"shorten acceleration lane"`.
- `10.I` — `"crosswalk marking"`, `"stop line"`, `"bicycle crossing"`, `"turn prohibition"`.

**Ambiguity.** A sideswipe token cannot establish travel direction, drift, intentional lane changing or merge involvement. Generic pavement marking and generic widening are insufficient. Opposing-direction sideswipes remain outside the represented mechanism unless a subsequent version introduces an appropriate diagnosis.

### MC-11 — Longitudinal bicycle travel-space separation

**Shared mechanism.** Allocate identifiable bicycle travel space to reduce routine overlap with motor vehicles moving alongside bicyclists.

**Grouping rationale.** Marked, buffered and physically separated bicycle facilities represent different degrees of longitudinal separation. The distinctions remain material at driveways, intersections and parking interfaces.

**Variants and positive mapping**

- `11.M` — Marked bicycle lane. `ADD("bicycle lane" | "bike lane" | "marked bicycle lane" | "conventional bicycle lane" | "striped bike lane" | "painted bicycle lane")`
- `11.B` — Buffered bicycle lane. `ADD("buffered bicycle lane" | "buffered bike lane" | "paint buffered bicycle lane" | "painted buffer bicycle lane")`
- `11.P` — Physically separated bicycle space. `ADD("physically separated bicycle lane" | "separated bicycle lane" | "separated bike lane" | "protected bike lane" | "protected bicycle lane" | "cycle track" | "raised cycle track" | "parking protected bicycle lane")`

**Negative keywords**

- Family-wide — `"shared lane"`, `"sharrow"`, `"advisory"`, `"bike route"`, `"remove bicycle lane"`, `"remove bike lane"`, `"bicycle lane removal"`, `"intersection crossing only"`.
- `11.M` — `"buffered"`, `"protected"`, `"separated"`, `"cycle track"`.
- `11.B` — `"physical barrier"`, `"protected"`, `"raised separator"`, `"protected intersection"`.
- `11.P` — `"painted buffer only"`, `"paint only"`, `"unprotected"`, `"shared use path"`.

**Ambiguity.** A marked lane does not establish physical separation. A bicycle route designation does not establish allocated travel space. A separated facility can introduce or preserve crossing conflicts at driveways and intersections. The variant must remain visible throughout subsequent review.

### MC-12 — Bicycle intersection-conflict separation and guidance

**Shared mechanism.** Reduce overlapping bicycle and motor-vehicle paths at a crossing or turning conflict through temporal separation, spatial separation or explicit path guidance.

**Grouping rationale.** Signal service, protected intersection geometry, crossing setbacks and bicycle crossing markings address the same localized interaction between bicycle through movements and entering or turning motor vehicles.

**Variants and positive mapping**

- `12.P` — Bicycle signal separation. `ADD("exclusive bicycle signal phase" | "exclusive bike phase" | "bicycle only signal phase" | "exclusive bicycle phase" | "leading bicycle interval" | "leading bike interval" | "protected bicycle signal phase")`
- `12.G` — Spatial conflict separation. `ADD("protected bicycle intersection" | "protected intersection for bicycles" | "bicycle crossing setback" | "setback bicycle crossing" | "bicycle refuge island" | "bicycle corner protection island")` or `ACT("set back bicycle crossing" | "separate bicycle crossing from vehicle turn path")`
- `12.M` — Crossing guidance and positioning. `ADD("bicycle crossing marking" | "bike crossing marking" | "green bicycle crossing" | "bicycle conflict zone marking" | "bicycle box" | "bike box" | "two stage bicycle turn box")`

**Negative keywords**

- Family-wide — `"pedestrian only"`, `"shared lane marking"`, `"remove bicycle crossing"`, `"bicycle route sign"`, `"bicycle parking"`.
- `12.P` — `"bicycle detection only"`, `"signal head only"`, `"concurrent bicycle phase"`, `"permissive bicycle phase"`, `"remove bicycle phase"`.
- `12.G` — `"cycle track only"`, `"roadway segment"`, `"pedestrian refuge only"`, `"remove protection"`.
- `12.M` — `"longitudinal bicycle lane"`, `"bike lane only"`, `"crosswalk only"`, `"parking marking"`.

**Ambiguity.** A leading interval and an exclusive phase provide different degrees of temporal separation. A bicycle signal face alone does not establish conflict separation. Bicycle boxes and crossing markings require movement-specific checks. A longitudinal facility cannot stand in for an intersection-conflict treatment.

## 3. Diagnosis patterns

### DP-01 — Pedestrian crossing conflict

**Signature** — `T=vehicle/pedestrian`, any `I`, any `C`.

The working mechanisms are insufficient crossing recognition, inadequate response to pedestrian demand, prolonged exposure and overlapping pedestrian and vehicle movement permissions.

The schema cannot distinguish crossing from walking-along-roadway events, pedestrian movements from driveway conflicts, or delayed yielding from inadequate visibility.

It cannot establish whether an existing crossing is marked, controlled or eligible for a particular beacon.

### DP-02 — Rear-end stopping or queue conflict

**Signature** — `T=rear end`, any `I`, any `C`.

The working mechanisms are delayed recognition of a stopping requirement, unexpected deceleration associated with signal service, queue formation and blockage of through traffic by turning vehicles.

The schema cannot distinguish these mechanisms from following behaviour, pavement conditions, unrelated downstream obstructions or congestion outside the represented intersection context.

An intersection-related rear-end diagnosis can reach turning storage independently of control. An approach-control diagnosis can remain relevant when the crash is coded as non-intersection-related.

### DP-03 — Crossing-path or left-turn conflict

**Signature** — `T=angle` or `T=left turn`, evaluated separately, with any `I` and `C`.

The working mechanisms are missed control indications, inadequate visibility of conflicting traffic, overlapping movement permissions, turning interference and intersection designs that repeatedly expose crossing paths to one another.

Angle and left-turn diagnoses share a crossing-path framework. They retain separate rules because a left-turn token provides movement information that an angle token does not.

The schema cannot identify vehicle trajectories, priority violations, left-turn direction, opposing traffic, phase permissions or the responsible approach.

### DP-04 — Roadway departure or roadside object impact

**Signature** — `T=run off road` or `T=fixed object`, evaluated separately, with any `I` and `C`.

The first mechanism concerns maintaining position and recovering at the roadway edge. The second concerns the roadside environment encountered following a departure.

A run-off-road diagnosis can justify examining both stages. A fixed-object diagnosis directly identifies an impact opportunity but does not independently establish an antecedent drift mechanism.

The schema cannot distinguish departure direction, intentional manoeuvres, loss of control, roadside hazards or impacts occurring within the roadway.

### DP-05 — Lateral vehicle conflict

**Signature** — `T=sideswipe`, any `I`, any `C`.

The working mechanisms are adjacent-lane encroachment, inadequate lateral clearance, changing lanes in constrained merge or weave areas, and overlapping intersection movement paths.

The schema cannot distinguish opposing-direction sideswipes, merges, intentional lane changes, turning conflicts, parked-vehicle contact or lane-boundary drift.

Intersection relationship provides a provisional distinction between segment and intersection path mechanisms.

### DP-06 — Bicycle and motor-vehicle conflict

**Signature** — `T=vehicle/bicycle`, any `I`, any `C`.

The working mechanisms are longitudinal exposure to adjacent motor vehicles and localized overlap of bicycle and motor-vehicle paths at intersections.

The schema cannot distinguish overtaking, dooring, turning, wrong-way travel, driveway entry, bicycle travel direction or existing facility continuity.

Intersection relationship provides a provisional branch distinction. Signal control permits consideration of a temporal-separation mechanism in addition to spatial conflict treatment.

## 4. Positive rules

### 4.1 Provenance and rule notation

The following pointers are expanded in Section 9.

- `S4` — Tier S, MUTCD Part 4.
- `G1D` — Tier G1, NCHRP Research Report 1111 (2024), Chapter 10, diagnosis-to-countermeasure decision-tree form.
- `G1P` — Tier G1, HSM Part B, Chapters 5–6, diagnosis and selection process.
- `G2P` — Tier G2, PEDSAFE pedestrian crash-group and treatment matrix.
- `G2B` — Tier G2, BIKESAFE bicycle crash-group and treatment matrix.
- `G2U` — Tier G2, FHWA STEP uncontrolled-crossing selection guide.
- `A` — Tier A, author mechanism reasoning.

Each rule identifies the proposed provenance of its **diagnosis-to-family edge**.

A `G1D`, `G2P`, `G2B` or `G2U` edge identifies a specific diagnosis and treatment topic for which the designated whitelist source plausibly carries the substantive connection. These are provisional attributions awaiting verification at the stated pointer granularity.

`G1P` supplies process context and cannot independently support a substantive edge.

`A` identifies an edge for which the author is relying on mechanism reasoning beyond the proposed source attribution.

The exact schema predicates, compression into families, variant boundaries and conclusion strengths are authored pilot encodings. Their provenance is tracked separately from the substantive edge.

All rule descriptions and rationales are original interpretations.

A *falsifier* identifies a field observation that would refute the proposed mechanism at the site. Falsifiers are review instructions outside the executable schema.

Every positive rule invokes X07. All admissions receive `Q00`. Additional checklist items are specified below.

A variant list limits the scope of admission. No unlisted variant inherits admission from its parent family.

### 4.2 Pedestrian crossing rules

#### R01 — Active warning or control at a potentially uncontrolled crossing

- **Pattern** — DP-01.
- **Antecedent** — `H(T=vehicle/pedestrian)` AND `H(C=none-ish)`.
- **Admission** — MC-01 `PA`, variants `01.W`, `01.H`.
- **Mechanism** — Active indications may improve driver response to crossing demand or provide a controlled stopping opportunity.
- **Exclusions and reviews** — X03, X06, X07. X06 applies only to `01.W`.
- **Non-firing** — `FT`, `FU`.
- **Unknowns** — Unknown `C` generates `VC`.
- **Checklist** — `Q01`, `Q02`. Establish separate RRFB and hybrid-beacon eligibility.
- **Mutually exclusive with** — R02 for the same crossing and existing control assignment.
- **Falsifier** — The event involved pedestrian travel alongside the roadway without a crossing interaction, or the proposed devices would not serve the relevant crossing.
- **Edge provenance** — `G2U`, STEP uncontrolled-crossing selection framework, active warning and pedestrian hybrid control topics. `G2P` supplies crossing-treatment context. Verify both device entries and selection conditions. `S4` separately governs applicable device restrictions.

#### R02 — Pedestrian separation from turning traffic at a signal

- **Pattern** — DP-01.
- **Antecedent** — `H(T=vehicle/pedestrian)` AND `H(I=yes)` AND `H(C=signal)`.
- **Admission** — MC-02 `PA`, variants `02.L`, `02.E`, `02.T`.
- **Mechanism** — Altering movement permissions can reduce pedestrian exposure to a conflicting vehicle turn.
- **Exclusions and reviews** — X01, X05, X06, X07.
- **Non-firing** — `FT`, `FY`, `FG`.
- **Unknowns** — Unknown `I` generates `VI`. Unknown `C` generates `VC`.
- **Checklist** — `Q02`, `Q03`, `Q06`.
- **Mutually exclusive with** — R01 for the same crossing and existing control assignment.
- **Falsifier** — No relevant vehicle movement can conflict with pedestrians during pedestrian service and the event is unrelated to phase sequencing.
- **Edge provenance** — `G2P`, PEDSAFE crossing and turning-conflict matrix, pedestrian signal service and turn-control treatment topics. Verify the entries supporting leading, exclusive and movement-restriction variants.

#### R03 — Crossing exposure and visibility

- **Pattern** — DP-01.
- **Antecedent** — `H(T=vehicle/pedestrian)`.
- **Admission** — MC-03 `PA`, variants `03.R`, `03.G`, `03.M`, `03.L`.
- **Mechanism** — Shortening, staging or making an exposed crossing more visible may address the relevant pedestrian interaction.
- **Exclusions and reviews** — X07, X08. Apply control-specific restrictions to other families independently.
- **Non-firing** — `FT`.
- **Unknowns** — No unknown executable antecedent is possible for a valid token.
- **Checklist** — `Q01`, `Q02`, `Q16`.
- **Mutually exclusive with** — None. Crossing exposure can be examined alongside either control-specific branch.
- **Falsifier** — The event occurred outside any crossing path that the proposed geometry, refuge, markings or illumination could address.
- **Edge provenance** — `G2P`, PEDSAFE crossing-exposure and visibility treatment matrix. `G2U` additionally supplies uncontrolled-crossing selection context. Verify the refuge, curb-extension, marking and lighting entries and their applicable roadway conditions.

### 4.3 Rear-end rules

#### R04 — Late recognition of a signal

- **Pattern** — DP-02.
- **Antecedent** — `H(T=rear end)` AND `H(C=signal)`.
- **Admission** — MC-04 `PA`, variant `04.S`.
- **Mechanism** — Delayed recognition of the signal indication may contribute to abrupt deceleration.
- **Exclusions and reviews** — X01, X07.
- **Non-firing** — `FT`, `FG`.
- **Unknowns** — Unknown `C` generates `VC`.
- **Checklist** — `Q04`, `Q13`.
- **Mutually exclusive with** — R05 for the same governing approach.
- **Falsifier** — Drivers recognized the signal well in advance and the relevant impacts occurred beyond the influence of signal-display visibility.
- **Edge provenance** — `A`, author inference from rear-end coding and existing signal control to the specific late-recognition hypothesis. `G1D` supplies the intersection diagnosis form. Verify whether its signal-visibility branch directly supports this association before promoting the edge.

#### R05 — Late recognition of a stop requirement

- **Pattern** — DP-02.
- **Antecedent** — `H(T=rear end)` AND `H(C=stop)`.
- **Admission** — MC-04 `PA`, variant `04.T`.
- **Mechanism** — Delayed recognition of an existing stop requirement may produce unexpected braking.
- **Exclusions and reviews** — X02, X07.
- **Non-firing** — `FT`, `FS`.
- **Unknowns** — Unknown `C` generates `VC`.
- **Checklist** — `Q05`, `Q14`.
- **Mutually exclusive with** — R04 and R06 for the same existing approach control.
- **Falsifier** — The stop requirement was recognized normally and the rear-end event followed an unrelated obstruction or queue.
- **Edge provenance** — `A`, author inference connecting the broad rear-end token to late STOP-control recognition. `G1D` and `G1P` supply diagnostic and selection context. Verify whether a more specific whitelist edge exists.

#### R06 — Signal timing, progression and dilemma-zone operation

- **Pattern** — DP-02.
- **Antecedent** — `H(T=rear end)` AND `H(C=signal)`.
- **Admission** — MC-05 `PA`, variants `05.C`, `05.Y`, `05.D`.
- **Mechanism** — Signal arrivals, queue formation and stop-or-proceed decisions may create unexpected differences in deceleration between successive vehicles.
- **Exclusions and reviews** — X01, X07.
- **Non-firing** — `FT`, `FG`.
- **Unknowns** — Unknown `C` generates `VC`.
- **Checklist** — `Q04`, `Q13`, `Q14`.
- **Mutually exclusive with** — R05 for the same existing approach control.
- **Falsifier** — The signal's timing, detection and queue behaviour have no plausible relationship to the observed stopping sequence.
- **Edge provenance** — `G1D`, Chapter 10 signalized-intersection rear-end diagnosis and signal-operation treatment branch. Verify the timing, coordination and approach-detection topics individually. The interval or detection change requires a separate engineering diagnosis.

#### R07 — Turning deceleration and storage in a through stream

- **Pattern** — DP-02.
- **Antecedent** — `H(T=rear end)` AND `H(I=yes)`.
- **Admission** — MC-06 `PA`, variants `06.L`, `06.R`.
- **Mechanism** — Vehicles slowing or queuing to turn may unexpectedly obstruct following through traffic.
- **Exclusions and reviews** — X05, X07. Control-specific restrictions on protected phasing do not remove this storage branch.
- **Non-firing** — `FT`, `FY`.
- **Unknowns** — Unknown `I` generates `VI`.
- **Checklist** — `Q06`, `Q14`.
- **Mutually exclusive with** — None. Storage can be examined alongside signal or STOP-control recognition.
- **Falsifier** — No relevant turning vehicle decelerated or queued within the affected stream and storage would leave the stopping sequence unchanged.
- **Edge provenance** — `G1D`, Chapter 10 intersection rear-end diagnosis, turning-vehicle interference and turn-lane or storage treatment topic. Verify the applicable approach and movement branches.

### 4.4 Angle and left-turn rules

#### R08 — Signal recognition in an angle conflict

- **Pattern** — DP-03.
- **Antecedent** — `H(T=angle)` AND `H(I=yes)` AND `H(C=signal)`.
- **Admission** — MC-04 `PA`, variant `04.S`.
- **Mechanism** — Failure to recognize a governing signal may permit entry into an occupied crossing path.
- **Exclusions and reviews** — X01, X05, X07.
- **Non-firing** — `FT`, `FY`, `FG`.
- **Unknowns** — Unknown `I` generates `VI`. Unknown `C` generates `VC`.
- **Checklist** — `Q04`, `Q06`, `Q07`.
- **Mutually exclusive with** — R09 and R10 as control-specific diagnostic lines.
- **Falsifier** — Both involved movements followed visible permissive indications and the conflict arose from an unrelated gap-selection error.
- **Edge provenance** — `G1D`, Chapter 10 signalized-intersection angle-conflict diagnosis and control-visibility treatment topic. Verify the applicable indication-recognition branch.

#### R09 — Stop recognition and conflicting-stream visibility

- **Pattern** — DP-03.
- **Antecedent** — `H(T=angle)` AND `H(I=yes)` AND `H(C=stop)`.
- **Admission** — MC-04 `PA`, variants `04.T`, `04.G`.
- **Mechanism** — A driver may miss the stop requirement or be unable to observe the crossing stream adequately after stopping.
- **Exclusions and reviews** — X02, X05, X07.
- **Non-firing** — `FT`, `FY`, `FS`.
- **Unknowns** — Unknown `I` generates `VI`. Unknown `C` generates `VC`.
- **Checklist** — `Q05`, `Q07`, `Q15`.
- **Mutually exclusive with** — R08 for the governing control. The STOP-recognition component competes with R10's residual-control diagnosis. The shared sight-distance component retains its own trace.
- **Falsifier** — The driver recognized and complied with the stop requirement, had an unobstructed view of the crossing stream and encountered an unrelated movement conflict.
- **Edge provenance** — `G1D`, Chapter 10 stop-controlled angle diagnosis, control recognition and intersection sight-distance treatment topics. Verify both branches separately.

#### R10 — Crossing-stream visibility under residual control

- **Pattern** — DP-03.
- **Antecedent** — `H(T=angle)` AND `H(I=yes)` AND `H(C=none-ish)`.
- **Admission** — MC-04 `PA`, variant `04.G`.
- **Mechanism** — Restricted visibility of an approaching conflicting stream may impair gap selection or timely avoidance.
- **Exclusions and reviews** — X03, X05, X07.
- **Non-firing** — `FT`, `FY`, `FU`.
- **Unknowns** — Unknown `I` generates `VI`. Unknown `C` generates `VC`.
- **Checklist** — `Q07`, `Q15`.
- **Mutually exclusive with** — R08 and the STOP-recognition line of R09.
- **Falsifier** — Conflicting traffic was continuously visible over the relevant approach and no sight obstruction constrained the decision.
- **Edge provenance** — `G1D`, Chapter 10 unsignalized crossing-path diagnosis and intersection sight-distance treatment topic. Verify the source's control categories before equating them with the residual schema category.

#### R11 — Reorganize crossing conflicts at an intersection

- **Pattern** — DP-03.
- **Antecedent** — `H(T=angle)` AND `H(I=yes)`.
- **Admission** — MC-07 `PA`, variants `07.R`, `07.A`, `07.S`, subject to existing-control exclusions.
- **Mechanism** — Changing intersection form or right-of-way assignment may reorganize the crossing movements underlying the angle conflict.
- **Exclusions and reviews** — X01, X02, X03, X05, X07 as applicable.
- **Non-firing** — `FT`, `FY`.
- **Unknowns** — Unknown `I` generates `VI`. Unknown `C` generates `VC` for conversion-specific restrictions.
- **Checklist** — `Q06`, `Q07`, `Q15`.
- **Mutually exclusive with** — None at the family level. Alternative conversion designs require separate evaluation.
- **Falsifier** — The conflict was unrelated to the organization of the intersection's crossing movements and would persist under every represented conversion.
- **Edge provenance** — `G1D`, Chapter 10 intersection angle-conflict diagnosis and intersection-form or control-conversion treatment topic. Verify the roundabout, all-way stop and signalization branches separately, including existing-control limits.

#### R12 — Protected left-turn operation at a signal

- **Pattern** — DP-03.
- **Antecedent** — `H(T=left turn)` AND `H(I=yes)` AND `H(C=signal)`.
- **Admission** — MC-06 `PA`, variant `06.P`.
- **Mechanism** — Protected service can separate a left turn from conflicting traffic during the protected movement.
- **Exclusions and reviews** — X01, X05, X07.
- **Non-firing** — `FT`, `FY`, `FG`.
- **Unknowns** — Unknown `I` generates `VI`. Unknown `C` generates `VC`.
- **Checklist** — `Q03`, `Q06`, `Q13`.
- **Mutually exclusive with** — R14 and R15 for the same existing control assignment.
- **Falsifier** — The affected turn already has appropriate conflict-separated service and the event arose outside the represented permission conflict.
- **Edge provenance** — `G1D`, Chapter 10 signalized left-turn conflict diagnosis and protected-turn operation topic. Verify the distinction between introducing protection and eliminating permissive operation.

#### R13 — Left-turn storage or movement restriction

- **Pattern** — DP-03.
- **Antecedent** — `H(T=left turn)` AND `H(I=yes)`.
- **Admission** — MC-06 `PA`, variants `06.L`, `06.X`.
- **Mechanism** — Separating waiting left-turn vehicles or removing a selected left-turn movement can reduce interference with conflicting traffic.
- **Exclusions and reviews** — X05, X07.
- **Non-firing** — `FT`, `FY`.
- **Unknowns** — Unknown `I` generates `VI`.
- **Checklist** — `Q06`, `Q14`, `Q15`.
- **Mutually exclusive with** — None. The physical and movement-management alternatives can be examined under different existing controls.
- **Falsifier** — The affected turn has adequate separation and storage, and restricting it would leave the diagnosed conflict unchanged.
- **Edge provenance** — `G1D`, Chapter 10 left-turn diagnosis and turn-lane, storage or movement-restriction treatment topics. Verify the scope of each intervention and any movement-specific limitations.

#### R14 — Left-turn sight restriction at stop control

- **Pattern** — DP-03.
- **Antecedent** — `H(T=left turn)` AND `H(I=yes)` AND `H(C=stop)`.
- **Admission** — MC-04 `PA`, variant `04.G`.
- **Mechanism** — Restricted visibility can impair selection of a gap for an entering or crossing left turn.
- **Exclusions and reviews** — X02, X05, X07.
- **Non-firing** — `FT`, `FY`, `FS`.
- **Unknowns** — Unknown `I` generates `VI`. Unknown `C` generates `VC`.
- **Checklist** — `Q06`, `Q07`.
- **Mutually exclusive with** — R12. R15 supports the same visibility mechanism under another control category.
- **Falsifier** — The turning driver had an unobstructed view of the conflicting stream and the event arose from another mechanism.
- **Edge provenance** — `G1D`, Chapter 10 stop-controlled turning-conflict diagnosis and intersection sight-distance treatment topic. Verify the affected approach and turning movement.

#### R15 — Left-turn sight restriction under residual control

- **Pattern** — DP-03.
- **Antecedent** — `H(T=left turn)` AND `H(I=yes)` AND `H(C=none-ish)`.
- **Admission** — MC-04 `PA`, variant `04.G`.
- **Mechanism** — A left-turning vehicle may encounter an obscured opposing or crossing traffic stream.
- **Exclusions and reviews** — X03, X05, X07.
- **Non-firing** — `FT`, `FY`, `FU`.
- **Unknowns** — Unknown `I` generates `VI`. Unknown `C` generates `VC`.
- **Checklist** — `Q06`, `Q07`, `Q15`.
- **Mutually exclusive with** — R12. R14 is an alternative route to the same visibility mechanism.
- **Falsifier** — The event involved no conflict affected by crossing-stream or opposing-stream visibility.
- **Edge provenance** — `G1D`, Chapter 10 unsignalized left-turn diagnosis and sight-distance treatment topic. Verify the applicable source control categories and movement paths.

#### R16 — Reorganize intersection left-turn conflicts

- **Pattern** — DP-03.
- **Antecedent** — `H(T=left turn)` AND `H(I=yes)`.
- **Admission** — MC-07 `PA`, variants `07.R`, `07.A`, `07.S`, subject to existing-control exclusions.
- **Mechanism** — Intersection conversion may reorganize crossing, yielding or priority relationships that create a left-turn conflict.
- **Exclusions and reviews** — X01, X02, X03, X05, X07 as applicable.
- **Non-firing** — `FT`, `FY`.
- **Unknowns** — Unknown `I` generates `VI`. Unknown `C` generates `VC` for conversion-specific restrictions.
- **Checklist** — `Q06`, `Q14`, `Q15`.
- **Mutually exclusive with** — None at the family level.
- **Falsifier** — Reconstructing the event shows that intersection form and right-of-way assignment had no material role in the left-turn interaction.
- **Edge provenance** — `G1D`, Chapter 10 intersection turning-conflict diagnosis and intersection-conversion treatment topic. Verify the alternatives associated with each existing control regime.

### 4.5 Roadway departure and fixed-object rules

#### R17 — Prevent outward departure or support initial recovery

- **Pattern** — DP-04.
- **Antecedent** — `H(T=run off road)` AND `H(I=no)`.
- **Admission** — MC-08 `PA`, variants `08.R`, `08.D`, `08.S`.
- **Mechanism** — Edge guidance, drift warning or usable shoulder space may interrupt an unintended departure or support recovery.
- **Exclusions and reviews** — X04, X07.
- **Non-firing** — `FT`, `FN`.
- **Unknowns** — Unknown `I` generates `VI`.
- **Checklist** — `Q08`, `Q09`.
- **Mutually exclusive with** — None. R18 addresses a later stage of the same possible sequence.
- **Falsifier** — The event followed a path that did not cross a treatable roadway edge, or the proposed warning and recovery measures could not affect the manoeuvre.
- **Edge provenance** — `G1D`, Chapter 10 roadway-departure diagnosis and edge warning, delineation or shoulder treatment topics. Verify each variant's link to the diagnosed departure sequence.

#### R18 — Reduce roadside hazard exposure after departure

- **Pattern** — DP-04.
- **Antecedent** — `H(T=run off road)` AND `H(I=no)`.
- **Admission** — MC-09 `PA`, variants `09.O`, `09.C`, `09.B`, `09.S`.
- **Mechanism** — A departing vehicle may encounter a rigid object, constrained recovery area or hazardous roadside terrain.
- **Exclusions and reviews** — X04, X07.
- **Non-firing** — `FT`, `FN`.
- **Unknowns** — Unknown `I` generates `VI`.
- **Checklist** — `Q08`, `Q09`, `Q18`.
- **Mutually exclusive with** — None. R17 can address the same sequence before the roadside impact stage.
- **Falsifier** — The relevant departure path contains no reachable hazard or recovery deficiency addressed by any represented variant.
- **Edge provenance** — `G1D`, Chapter 10 roadway-departure diagnosis and roadside recovery or hazard-mitigation treatment topics. Verify the clear-zone, object-treatment and shielding branches. No fixed-object impact is inferred from the token.

#### R19 — Examine the roadside object-impact mechanism

- **Pattern** — DP-04.
- **Antecedent** — `H(T=fixed object)` AND `H(I=no)`.
- **Admission** — MC-09 `RC` for family-level examination, variants `09.O`, `09.C`, `09.B`, `09.S` for subsequent applicability review.
- **Mechanism** — The recorded collision identifies an object-impact opportunity. Examining the object's role, accessibility and surrounding recovery environment directly addresses that recorded interaction.
- **Strength justification** — The token identifies the impact mechanism more directly than the other available crash categories identify their proposed treatment mechanisms. `RC` applies to examining the object-impact problem. Particular removal, relocation, breakaway or shielding interventions retain unresolved eligibility and cannot inherit an installation endorsement.
- **Exclusions and reviews** — X04, X07.
- **Non-firing** — `FT`, `FN`.
- **Unknowns** — Unknown `I` generates `VI`.
- **Checklist** — `Q08`, `Q09`, `Q18`.
- **Mutually exclusive with** — None. A separately established departure-prevention mechanism could coexist.
- **Falsifier** — The struck object lies outside the represented roadside environment, or its role and impact path establish that none of the represented object or recovery treatments addresses the event.
- **Edge provenance** — `G1D`, Chapter 10 fixed-object or roadside-impact diagnosis and hazard-treatment topic. Verify the relevant object and recovery branches. The narrow family-level `RC` designation is an authored strength decision.

### 4.6 Sideswipe rules

#### R20 — Segment lane separation and merge continuity

- **Pattern** — DP-05.
- **Antecedent** — `H(T=sideswipe)` AND `H(I=no)`.
- **Admission** — MC-10 `PA`, variants `10.D`, `10.L`, `10.M`.
- **Mechanism** — Unclear lane boundaries, inadequate clearance or constrained merging may produce unwanted overlap between adjacent vehicle paths.
- **Exclusions and reviews** — X04, X07.
- **Non-firing** — `FT`, `FN`.
- **Unknowns** — Unknown `I` generates `VI`.
- **Checklist** — `Q10`, `Q17`.
- **Mutually exclusive with** — R21 as the alternative location-specific diagnosis of the indexed conflict.
- **Falsifier** — The event involved opposing vehicles, parked-vehicle contact or another movement unrelated to adjacent-lane position and merge continuity.
- **Edge provenance** — `A`, author inference from a direction-unspecified sideswipe to a segment lane-position or merging mechanism. `G1D` supplies roadway diagnostic form. Verify whether its treatment branches substantiate the distinct delineation, width and continuity edges.

#### R21 — Intersection turning-path and receiving-lane alignment

- **Pattern** — DP-05.
- **Antecedent** — `H(T=sideswipe)` AND `H(I=yes)`.
- **Admission** — MC-10 `PA`, variant `10.I`.
- **Mechanism** — Adjacent vehicles may follow overlapping turning paths or enter misaligned receiving lanes through an intersection.
- **Exclusions and reviews** — X05, X07.
- **Non-firing** — `FT`, `FY`.
- **Unknowns** — Unknown `I` generates `VI`.
- **Checklist** — `Q06`, `Q10`, `Q17`.
- **Mutually exclusive with** — R20 for the same event location.
- **Falsifier** — Reconstructed paths show no intersection movement, lane assignment or receiving-lane alignment relevant to the contact.
- **Edge provenance** — `A`, author inference connecting intersection-related sideswipe coding to adjacent turning paths. `G1D` supplies intersection diagnosis form. Verify the path-guidance and lane-alignment treatment topics before promoting this edge.

### 4.7 Bicycle rules

#### R22 — Longitudinal bicycle travel-space separation

- **Pattern** — DP-06.
- **Antecedent** — `H(T=vehicle/bicycle)` AND `H(I=no)`.
- **Admission** — MC-11 `PA`, variants `11.M`, `11.B`, `11.P`.
- **Mechanism** — Allocated bicycle space may reduce exposure to adjacent motor-vehicle travel and routine encroachment.
- **Exclusions and reviews** — X04, X07.
- **Non-firing** — `FT`, `FN`.
- **Unknowns** — Unknown `I` generates `VI`.
- **Checklist** — `Q11`, `Q19`.
- **Mutually exclusive with** — R23 and R24 as alternative intersection diagnoses.
- **Falsifier** — The entire conflict occurred within a localized crossing movement that longitudinal separation would leave unchanged.
- **Edge provenance** — `G2B`, BIKESAFE bicycle crash-group and facility-treatment matrix, longitudinal motor-vehicle interaction and bicycle travel-space topic. Verify the marked, buffered and separated facility entries individually.

#### R23 — Bicycle signal separation

- **Pattern** — DP-06.
- **Antecedent** — `H(T=vehicle/bicycle)` AND `H(I=yes)` AND `H(C=signal)`.
- **Admission** — MC-12 `PA`, variant `12.P`.
- **Mechanism** — Reordering or separating movement permissions may reduce bicycle conflict with entering or turning vehicles.
- **Exclusions and reviews** — X01, X05, X07.
- **Non-firing** — `FT`, `FY`, `FG`.
- **Unknowns** — Unknown `I` generates `VI`. Unknown `C` generates `VC`.
- **Checklist** — `Q06`, `Q11`, `Q12`.
- **Mutually exclusive with** — R22 as an alternative location diagnosis. Compatible with R24.
- **Falsifier** — Existing operation already separates the relevant movements and the event arose from a different exposure mechanism.
- **Edge provenance** — `G2B`, BIKESAFE intersection crash-group and bicycle signal-operation treatment matrix. Verify the leading-service and exclusive-service entries separately.

#### R24 — Bicycle crossing geometry and path guidance

- **Pattern** — DP-06.
- **Antecedent** — `H(T=vehicle/bicycle)` AND `H(I=yes)`.
- **Admission** — MC-12 `PA`, variants `12.G`, `12.M`.
- **Mechanism** — Crossing alignment, protected geometry or explicit guidance may reduce overlap or improve recognition of intersecting bicycle and vehicle paths.
- **Exclusions and reviews** — X05, X07. Existing-control exclusions on bicycle phasing do not remove these variants.
- **Non-firing** — `FT`, `FY`.
- **Unknowns** — Unknown `I` generates `VI`.
- **Checklist** — `Q06`, `Q11`, `Q12`, `Q19`.
- **Mutually exclusive with** — R22 as an alternative location diagnosis. Compatible with R23.
- **Falsifier** — The conflict has no relevant bicycle crossing or intersection movement that spatial separation or path guidance could address.
- **Edge provenance** — `G2B`, BIKESAFE intersection and turning-conflict matrix, bicycle crossing geometry, channelization and positioning treatment topics. Verify the represented control contexts and the individual treatment entries.

## 5. Explicit exclusion and review rules

### 5.1 Evaluation principles

Evaluate exclusions alongside positive rules.

Maintain separate records for actual exclusions, unresolved restrictions and inventory checks.

A known matching mechanism exclusion blocks only the stated family or variant within its stated scope.

An unknown exclusion antecedent produces a pending restriction and its verification item. It cannot cancel a conditional candidate belonging to a different possible field assignment.

Exclusions must be evaluated consistently within each alternative assignment of unknown fields. An exclusion from one assignment cannot suppress admission in another.

Where an exclusion affects only part of an admitted family:

1. Preserve all unaffected variants.
2. Record the excluded variants and their reasons.
3. Preserve the family admission while at least one eligible variant survives.
4. Remove the admission only when its entire permitted variant set is excluded in the applicable assignment.

A pending restriction that concerns one variant does not automatically downgrade an independently eligible variant.

### X01 — Existing signal-control boundary

- **Antecedent** — `H(C=signal)`.
- **Excluded scope** — MC-01 ordinary uncontrolled-crossing admission, `04.T`, `04.G` within its represented non-signalized diagnosis, `07.A` and `07.S`.
- **Type** — `mechanism-inapplicable`.
- **Authority** — `G2U` uncontrolled-crossing scope and `G1D` control-specific diagnostic form. `A` for the pilot's existing-control boundaries.
- **Exceptions** — Preserve X06 review for movement-specific RRFB exceptions. Retain `07.R` for evaluation of a signalized-intersection conversion. A separately controlled crossing or movement requires its own indexed diagnosis.
- **Non-firing** — `FG`. Unknown `C` generates `VC` and a pending restriction.
- **Scope caution** — Sight-distance work and removal of existing control can have legitimate applications at signalized sites outside these represented branches. This exclusion does not establish a general physical or legal prohibition.

### X02 — Existing stop-control boundary

- **Antecedent** — `H(C=stop)`.
- **Excluded scope** — MC-01 ordinary uncontrolled-crossing admission, MC-02, `04.S`, MC-05, `06.P`, `12.P`.
- **Type** — `mechanism-inapplicable`.
- **Authority** — `G1D` control-specific diagnostic form and `G2P` and `G2B` signal-operation context. `A` for local variant boundaries.
- **Exceptions** — Preserve X06 review of the actual crossing approach. Keep sight-distance, turn storage, movement restrictions and intersection conversion available where independently admitted.
- **Non-firing** — `FS`. Unknown `C` generates `VC` and a pending restriction.
- **Scope caution** — The stop category does not distinguish two-way from all-way control. `07.A` requires verification of the existing extent of STOP control through `Q00` and `Q15`.

### X03 — Residual non-signal control boundary

- **Antecedent** — `H(C=none-ish)`.
- **Excluded scope** — MC-02, `04.S`, `04.T`, MC-05, `06.P`, `12.P` under their existing-control mechanisms.
- **Type** — `mechanism-inapplicable`.
- **Authority** — `G1D` control-specific diagnostic form, `G2P` and `G2B` signal-operation context. `A` for the residual-category interpretation.
- **Exceptions** — R01 remains subject to X06 and separate hybrid-beacon requirements. Conversion to a new control regime remains available through MC-07.
- **Non-firing** — `FU`. Unknown `C` generates `VC` and a pending restriction.
- **Scope caution** — Record an input inconsistency if subsequent verification establishes existing STOP or signal control. Do not equate the residual category with absence of all controls.

### X04 — Non-intersection diagnostic boundary

- **Antecedent** — `H(I=no)`.
- **Excluded scope** — MC-02, `04.G`, MC-06, MC-07, `10.I`, MC-12 within the represented intersection-specific diagnoses.
- **Type** — `mechanism-inapplicable`.
- **Authority** — `G1D` intersection diagnostic form, `G2P` and `G2B` intersection-treatment context. `A` for the pilot's location boundary.
- **Exceptions** — `04.S`, `04.T` and MC-05 remain available for rear-end events associated with an approach control away from the coded intersection location. MC-01 and MC-03 can serve a non-intersection crossing.
- **Non-firing** — `FN`. Unknown `I` generates `VI` and a pending restriction.
- **Scope caution** — Midblock turning conflicts, driveway conflicts and signalized crossings requiring different diagnoses are outside the corresponding intersection-specific branches.

### X05 — Intersection-related diagnostic boundary

- **Antecedent** — `H(I=yes)`.
- **Excluded scope** — MC-08, MC-09, `10.D`, `10.L`, `10.M`, MC-11 within their represented roadway-segment diagnoses.
- **Type** — `mechanism-inapplicable`.
- **Authority** — `G1D` location-specific diagnostic form and `G2B` facility-treatment context. `A` for restricting these pilot branches to segment events.
- **Exceptions** — A separate, explicitly diagnosed approach-segment event can be evaluated independently. `10.I` and MC-12 remain available for intersection-specific conflicts.
- **Non-firing** — `FY`. Unknown `I` generates `VI` and a pending restriction.
- **Scope caution** — Roadside, shoulder and longitudinal bicycle treatments can have legitimate intersection-area applications beyond the current rule base.

### X06 — RRFB standard restriction and exception review

- **Antecedent** — `H(T=vehicle/pedestrian)`.
- **Affected scope** — MC-01, variant `01.W` exclusively.
- **Type** — `prohibited-by-standard` when the governing restriction is fully established. Otherwise record `authority-review-pending`.
- **Authority** — `S4`, MUTCD Part 4, RRFB application and crossing-control restrictions. Exact adopted edition and provision require verification before freeze.
- **Non-firing** — `FT`. A non-pedestrian token does not invoke this variant review.
- **Required checklist** — `Q01`, plus `VC` when control is unknown.

The standard review must distinguish the actual crossing approach from the surrounding intersection.

The governing restriction concerns RRFB use at crossings across approaches controlled by devices such as a YIELD sign, STOP sign, traffic control signal or pedestrian hybrid beacon.

The review must explicitly preserve the exception structure for:

- Crossings on qualifying roundabout approaches or departures.
- Crossings of qualifying free-flow turn lanes separated from adjacent through traffic by a channelizing island.

The reviewer must establish the precise scope of each exception under the adopted standard.

An exception removes the corresponding control-based barrier only to the extent authorized by that standard. It does not establish compliance with other requirements concerning the crossing, signs, placement or operation.

The following authority-review dispositions operate outside the executable L1 antecedent language.

1. **Verified restricted approach, no applicable exception** — Record `01.W` at `P` with the verified Tier S citation.
2. **Verified qualifying exception** — Clear this particular restriction and retain all other applicable reviews.
3. **Verified approach outside the restriction** — Continue the remaining RRFB eligibility review.
4. **Unresolved approach control or exception status** — Retain the restriction as pending and withhold a definitive legal conclusion.

The supplied schema cannot distinguish all four dispositions.

Consequently, **X06 cannot independently emit a final `P` from the present schema**.

At signal or stop control, X01 or X02 closes the ordinary R01 route while X06 preserves the exception referral.

A verified exception requires subsequent engineering disposition or a future schema revision before automatic admission through an exception-specific rule.

A restriction on `01.W` cannot automatically suppress `01.H`. The hybrid-beacon variant requires its own standards review, including applicable operating and control requirements. No hybrid-beacon prohibition is asserted from the RRFB provision.

### X07 — Existing-device and treatment inventory

- **Antecedent** — `TRUE` within the scope of each positive admission record. Zero atomic schema conditions.
- **Affected scope** — MC-01 through MC-12 and every admitted variant.
- **Type** — `already-present-device unknown`.
- **Authority** — `G1P`, existing-condition diagnosis and countermeasure selection process. `A` for the inventory-state protocol.
- **Exceptions** — An existing installation may still warrant a separately diagnosed modification, repair or operational change.
- **Non-firing** — `NO-ADMISSION` when no positive record exists to annotate.
- **Required checklist** — `Q00`.

The gate never presumes a treatment is absent.

An inventory finding of an equivalent existing installation requires review of whether the proposed intervention would constitute a meaningful change.

For intersection conversion, establish the existing control form before treating a conversion name as an actionable alternative.

For bicycle separation, record the existing degree of separation.

For roadside mitigation, establish whether the object already serves a protective function.

No automatic duplicate-installation recommendation is permitted.

### X08 — Pedestrian crossing diagnostic boundary

- **Antecedent** — `H(T≠vehicle/pedestrian)`.
- **Excluded scope** — MC-01, MC-02 and MC-03 within this pilot's pedestrian-specific diagnoses.
- **Type** — `mechanism-inapplicable`.
- **Authority** — `G2P` pedestrian crash-group matrix and `G2U` pedestrian-crossing selection scope. `A` for limiting automatic admission to the explicit pedestrian token.
- **Exceptions** — An independently supplied `vehicle/pedestrian` token receives its own evaluation. A bicycle crossing diagnosis can reach MC-12 without inheriting pedestrian treatment eligibility.
- **Non-firing** — `FP`. Invalid crash tokens generate `VT` during validation and do not enter X08.
- **Scope caution** — Other road users may benefit from pedestrian crossing improvements. Such benefits cannot be inferred from an unrelated primary crash token.

## 6. Abstention wiring

### 6.1 Intermediate output sets

For each independently evaluated crash-token diagnosis, construct:

- `D` — matched positive admissions surviving applicable exclusions.
- `K` — conditional positive admissions having no known mismatch and at least one unknown antecedent.
- `B` — blocked positive rules with their mismatch codes and applicable exclusions.
- `E` — explicit exclusions and pending authority restrictions, each retaining its type and variant scope.
- `U` — deduplicated verification items with originating rule references.
- `M` — mapping dispositions for treatment records, when records are supplied.

Each admission record retains:

- Rule and pattern identifiers.
- Family identifier.
- Admitted variant set.
- Current and nominal strength.
- Required assignments to unknown fields.
- Applicable exclusions, pending restrictions and inventory state.
- Verification items.
- Falsifier.
- Edge provenance and verification status.

A matched rule requiring off-schema review stays in `D` with its review flags. Membership in `D` establishes diagnostic matching only.

Where a family has both matched and conditional variants, preserve each variant's status. An unconditional family admission cannot upgrade a conditional variant.

Where existing-control restrictions affect an otherwise matched family, retain the unconditional variants and attach the necessary control assignments to the dependent variants. These restrictions do not create an independent A2 pair unless the diagnostic lines are explicitly declared in Section 7.5.

Within a family, retain every supporting rule. Deduplicate the displayed family without erasing variant scope, distinct conditional assignments or falsifiers.

Never use the number of supporting rules as a score.

### 6.2 A1 — No rule fires

**Condition** — `D` and `K` are both empty after applying known exclusions.

An input-validation failure is handled separately. An empty set of mapped treatment records alone does not create A1.

**Show**

- The valid diagnosis and input field values.
- Applicable non-firing reasons and explicit exclusions.
- The uncovered diagnostic distinction where identifiable.
- A blind-spot registry identifier.

**Withhold**

- All candidate mechanisms.
- All treatment recommendations.
- Any inferred substitute treatment or broader crash family.

There is no fallback rule, default candidate list, nearest-pattern expansion or popularity-based recovery.

The blind-spot registry shall contain:

- Registry identifier and observation timestamp.
- Rule-base version and mapping version.
- Original validated schema values.
- Primary token and any additional explicitly supplied tokens.
- Evaluated pattern and rule identifiers.
- Mismatch codes by rule.
- Applied exclusions, including variant scope.
- Unresolved authority restrictions.
- Unknown fields and relevant off-schema gaps.
- Provisional blind-spot category.
- Reviewer, disposition, proposed change and subsequent version, when available.

### 6.3 A2 — Competing conditional mechanism lines

**Condition** — At least one declared conflict pair satisfies all of the following.

1. Both rules produce relevant records in `K`.
2. Their required assignments conflict on at least one unknown schema field.
3. Each alternative has a consistent assignment under which its own rule can fire.
4. The alternatives represent distinct diagnostic lines for the same indexed conflict.
5. No established fact or applicable prohibition has already eliminated either alternative.

A pair of rules supporting the same mechanism under different control categories does not independently create A2.

Different variants within one broad family can form an A2 pair when they represent explicitly declared, mutually exclusive diagnoses of the indexed event. Merely having different variant identifiers is insufficient.

Multiple plausible mechanisms capable of coexisting also do not independently create A2.

The required conditional-set format is:

    abstention = A2
    diagnosis_key = <token and indexed conflict>
    conflict_group = <group identifier>
    distinguishing_fields = <unknown schema fields>
    alternatives =
      - required_assignments = <field-value conjunction>
        supporting_rules = <rule identifiers>
        candidate_families = <family identifiers>
        candidate_variants = <variant identifiers by family>
        current_strength = II
        nominal_strengths = <strength by rule and family>
        applicable_exclusions = <exclusion identifiers and scope>
        verification_items = <item identifiers>
    independent_candidates = <compatible admissions outside the group>
    recommendation = WITHHELD

Represent every surviving alternative without ordering by preference.

An alternative may contain multiple compatible candidates. When one control assignment supports several rules, preserve those rules together where possible.

Repeated family outputs across alternatives must retain their differing variant scopes and activation conditions.

An alternative lacking a dedicated control-specific treatment is not filled with a substitute. Preserve that assignment as unresolved coverage information where relevant.

**Show** the competing conditional set, independent candidates, exclusion reasons and distinguishing verification items.

**Withhold** any choice between branches and any overall recommendation for the unresolved diagnosis.

### 6.4 A3 — Thin top evidence

**Condition** — The evidence layer explicitly returns its established `top_evidence_thin=true` flag for a nonempty surviving candidate set.

L1 must not derive this flag from record counts, effect values, ratings, source popularity, missing mappings or the number of rules fired.

The definition of thin evidence belongs entirely to the evidence layer.

**Show** the candidate families, variants, supporting rules, conditional status, exclusions, evidence-layer flag and verification checklist.

**Withhold** recommendation semantics, including publication of an `RC` label as an actionable endorsement.

Preserve the original nominal rule strength in the audit trace.

An unavailable evidence assessment remains `unassessed` and must not be silently labelled adequate or thin.

### 6.5 Composition and precedence

- A1 ends candidate processing for that diagnosis.
- A2 is evaluated whenever conditional candidates survive.
- A3 can coexist with A2 when the evidence layer supplies the relevant flag.
- A standard prohibition overrides a positive admission within the same verified scope.
- A variant-specific prohibition leaves independently admitted variants intact.
- A pending authority restriction prevents a definitive compliance conclusion.
- A single conditional mechanism without a conflicting alternative remains `II` without automatically becoming A2.
- An unresolved device inventory remains visible regardless of abstention type.

No abstention route authorizes an automatic recommendation.

## 7. Coverage self-audit

### 7.1 Basis of the audit

This section is deductive reasoning over the supplied schema.

It contains no observations of queries, treatment inventories, evidence availability or outcomes. The counts describe logical combinations, never measured coverage.

The audit assumes valid single-token input, the stated three-valued matching semantics and the schema-only exclusions in Section 5.

Off-schema findings, later standards dispositions, treatment-name mapping and evidence availability are outside these logical counts.

### 7.2 Pattern-by-family matrix

`X` denotes a reachable positive mechanism edge for some assignment of the pattern's schema fields.

A dot denotes no authored positive edge.

| Pattern | 01 | 02 | 03 | 04 | 05 | 06 | 07 | 08 | 09 | 10 | 11 | 12 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| DP-01 Pedestrian | X | X | X | . | . | . | . | . | . | . | . | . |
| DP-02 Rear end | . | . | . | X | X | X | . | . | . | . | . | . |
| DP-03 Angle / left turn | . | . | . | X | . | X | X | . | . | . | . | . |
| DP-04 Departure / object | . | . | . | . | . | . | . | X | X | . | . | . |
| DP-05 Sideswipe | . | . | . | . | . | . | . | . | . | X | . | . |
| DP-06 Bicycle | . | . | . | . | . | . | . | . | . | . | X | X |

Family numbers refer to the corresponding `MC-` identifiers.

The matrix contains 14 distinct pattern-to-family connections. Rule-level distinctions preserve additional movement, control, location and variant information.

### 7.3 Reachability and exclusion audit

Every family has at least one complete known-field assignment satisfying a positive rule.

Every family also has at least one known-input assignment that excludes it within the represented diagnostic scope. Variant-specific exclusions are combined where necessary to establish a complete family boundary.

| Family | Positive rules | Explicit exclusion boundary |
|---|---|---|
| MC-01 | R01 | X01, X02 or X08 |
| MC-02 | R02 | X02, X03, X04 or X08 |
| MC-03 | R03 | X08 |
| MC-04 | R04, R05, R08, R09, R10, R14, R15 | X03 with X04 removes all represented variants |
| MC-05 | R06 | X02 or X03 |
| MC-06 | R07, R12, R13 | X04 |
| MC-07 | R11, R16 | X04 |
| MC-08 | R17 | X05 |
| MC-09 | R18, R19 | X05 |
| MC-10 | R20, R21 | X04 removes the intersection line, X05 removes the segment line, and non-sideswipe tokens block all positive routes |
| MC-11 | R22 | X05 |
| MC-12 | R23, R24 | X04 |

MC-10 has complementary location-specific branches. No single known intersection value excludes both branches because the family deliberately represents both segment and intersection lateral conflicts. Its complete exclusion follows from the hard sideswipe-token boundary. The two explicit location exclusions prevent variant leakage.

Every positive rule can be blocked by a known token mismatch.

All variants listed in Section 2 occur in at least one positive admission scope. No family depends exclusively on an unknown input to become reachable.

Every family participates in X07.

### 7.4 Schema-grid coverage and expected A1 zones

For a single valid crash token, the schema contains 8 token values, 3 intersection values, 4 control values and 4 severity values.

There are 96 token-by-intersection-by-control assignments before severity replication and 384 assignments after including severity.

The following grid uses these symbols:

- `D` — At least one matched positive admission survives. Conditional admissions may coexist.
- `K` — Only conditional positive admissions survive.
- `A1` — No matched or conditional positive admission survives.
- `*` — A declared A2 conflict is present before external review removes an alternative.

The four entries in each grid cell correspond, in order, to `signal`, `stop`, `none-ish`, `unknown`.

| Crash token | `I=yes` | `I=no` | `I=unknown` |
|---|---|---|---|
| `vehicle/pedestrian` | D / D / D / D* | D / D / D / D | D / D / D / D* |
| `rear end` | D / D / D / D* | D / D / A1 / K* | D / D / K / K* |
| `angle` | D / D / D / D* | A1 / A1 / A1 / A1 | K / K / K / K* |
| `left turn` | D / D / D / D* | A1 / A1 / A1 / A1 | K / K / K / K* |
| `run off road` | A1 / A1 / A1 / A1 | D / D / D / D | K / K / K / K |
| `fixed object` | A1 / A1 / A1 / A1 | D / D / D / D | K / K / K / K |
| `sideswipe` | D / D / D / D | D / D / D / D | K* / K* / K* / K* |
| `vehicle/bicycle` | D / D / D / D | D / D / D / D | K* / K* / K* / K* |

The following list exhausts expected A1 zones under the stated matching semantics.

| Crash token | Intersection | Control | Severity | Assignments before severity |
|---|---|---|---|---:|
| vehicle/pedestrian | — | — | — | 0 |
| rear end | no | none-ish | Any | 1 |
| angle | no | Any | Any | 4 |
| left turn | no | Any | Any | 4 |
| run off road | yes | Any | Any | 4 |
| fixed object | yes | Any | Any | 4 |
| sideswipe | — | — | — | 0 |
| vehicle/bicycle | — | — | — | 0 |
| **Total** | | | | **17** |

`Any` includes unknown.

The complete logical partition is:

| Diagnostic disposition | Before severity replication | Including severity |
|---|---:|---:|
| At least one matched admission | 52 | 208 |
| Conditional admissions only | 27 | 108 |
| A1 | 17 | 68 |
| **Total** | **96** | **384** |

The 79 assignments with at least one admission include 17 assignments with a declared A2 conflict. A2 overlaps the matched and conditional categories and is excluded from the partition sum.

These counts establish neither treatment availability nor engineering applicability.

Important consequences of three-valued matching include:

- Unknown intersection status permits conditional roadway-segment branches where `I=yes` would block them.
- Unknown control preserves signal, stop and residual-control alternatives where the token and location support them.
- A pedestrian token always reaches R03, even when crossing involvement is unverified.
- An intersection-related rear-end token reaches R07 under residual control.
- Intersection conversion can remain available while existing-control recognition is unresolved.
- A bicycle token with known intersection involvement reaches R24 under every control category.
- A bicycle token with unknown intersection involvement preserves longitudinal and intersection alternatives.
- A sideswipe token with unknown intersection involvement preserves two distinct location-specific lines.
- A run-off-road token can reach prevention and post-departure mitigation without requiring a separately supplied fixed-object token.

### 7.5 Declared conflict groups

The following declarations identify mutually exclusive diagnostic lines for the same indexed conflict.

They concern alternative assignments of unknown schema fields. They do not establish that the corresponding treatments are physically incompatible throughout a corridor.

| Group | Rules or variant lines | Distinguishing unknown | Alternative diagnostic lines |
|---|---|---|---|
| CG-01 | R01 / R02 | `C` | Active warning or hybrid control / existing-signal pedestrian separation |
| CG-02 | R04 / R05 | `C` | Signal recognition / STOP recognition |
| CG-02 | R06 / R05 | `C` | Signal timing or stopping decisions / STOP recognition |
| CG-03 | R08 / R09 | `C` | Signal recognition / stop-controlled recognition or gap visibility |
| CG-03 | R08 / R10 | `C` | Signal recognition / residual-control gap visibility |
| CG-03 | R09 `04.T` / R10 | `C` | STOP recognition / residual-control gap visibility |
| CG-04 | R12 / R14 | `C` | Protected turn service / stop-controlled gap visibility |
| CG-04 | R12 / R15 | `C` | Protected turn service / residual-control gap visibility |
| CG-05 | R20 / R21 | `I` | Segment lane or merge conflict / intersection path conflict |
| CG-06 | R22 / R23 | `I` | Longitudinal bicycle exposure / signalized bicycle crossing conflict |
| CG-06 | R22 / R24 | `I` | Longitudinal bicycle exposure / intersection crossing geometry |

The following grouping rules prevent artificial conflicts.

- R03 remains independent of CG-01.
- R04 and R06 belong together within the signal assignment of CG-02.
- R07 remains independent of CG-02 when its location requirement is satisfied.
- The `04.G` component of R09 and R10 represents the same visibility mechanism under different controls. These two visibility records alone cannot trigger A2.
- R11 remains independent of CG-03. Existing-control restrictions still determine its eligible conversion variants.
- R13 and R16 remain independent of CG-04.
- R14 and R15 share `04.G` and do not independently create an A2 pair.
- R17 and R18 can address different stages of one departure sequence.
- R20 and R21 share MC-10 but identify distinct segment and intersection movement mechanisms.
- R23 and R24 belong together within the signalized intersection assignment of CG-06.
- R24 remains available under stop and residual control.
- A signal-dependent bicycle variant alongside a location-matched geometry variant cannot independently trigger A2 when only `C` is unknown.

A conflict group may contain both a matched independent family and conditional alternatives. Preserve the independent candidate without using it to resolve the alternatives.

### 7.6 Expected A2 zones

The following conditions exhaust the declared schema-only A2 zones before external restrictions eliminate an alternative.

| Pattern or token | Required uncertainty | Other required field state | Assignments before severity |
|---|---|---|---:|
| DP-01 pedestrian | `C=unknown` | `I=yes` or `I=unknown` | 2 |
| DP-02 rear end | `C=unknown` | Any `I` | 3 |
| DP-03 angle | `C=unknown` | `I=yes` or `I=unknown` | 2 |
| DP-03 left turn | `C=unknown` | `I=yes` or `I=unknown` | 2 |
| DP-05 sideswipe | `I=unknown` | Any `C` | 4 |
| DP-06 bicycle | `I=unknown` | Any `C` | 4 |
| **Total** | | | **17** |

These 17 assignments expand to 68 severity-inclusive combinations.

If more than one field is unknown, preserve the full assignment required by each rule. The distinguishing field listed for a conflict pair need not be the only field requiring verification.

A2 occurrence is determined from surviving conditional diagnostic lines. An external review that removes a competing alternative requires recomputation of A2.

A3 cannot be enumerated from this grid because its activation depends on a separately supplied evidence-layer flag.

### 7.7 Dead-rule and overreach risks

- **R01** — Residual control may conceal a restrictive device. The two active devices have distinct prerequisites and must never inherit each other's standards disposition.
- **R02** — A signalized pedestrian conflict need not involve a turn susceptible to temporal separation.
- **R03** — Its single-token breadth can conceal a genuine pedestrian-mechanism blind spot. Geometry and visibility require separate review.
- **R04–R05** — Rear-end crashes have many explanations unrelated to control recognition. These remain authored diagnostic hypotheses.
- **R06** — A signal-associated rear-end event does not establish a timing deficiency. A change to an interval or detector can affect other conflicts.
- **R07** — Intersection involvement does not establish turning blockage or inadequate storage.
- **R08–R10** — Angle coding alone cannot identify priority violations or inadequate sight distance. R09 deliberately preserves both STOP recognition and gap visibility.
- **R11 and R16** — The broad conversion family must preserve existing-control exclusions and inventory checks. A conversion requires independent operational and standards evaluation.
- **R12–R13** — Existing protection, opposing traffic and the effect of diverting turning movements are invisible to the schema.
- **R14–R15** — Shared visibility outputs require trace-preserving deduplication.
- **R17** — Departure direction and treatable pavement-edge conditions are unknown.
- **R18–R19** — A barrier can introduce a new impact opportunity. `RC` in R19 must remain confined to examination of the object-impact mechanism.
- **R20–R21** — Direction and movement intention are absent. These authored branches can admit the wrong lateral-conflict subtype.
- **R22–R24** — Intersection status is an imperfect substitute for bicycle conflict geometry. A longitudinal lane does not establish adequate protection through a crossing.
- **X06** — A final standards-based prohibition is intentionally unreachable from the current schema alone.

Routing a treatment record to a family also requires a successful mapping.

A restrictive mapper can leave a logically reachable family without any admitted records. A permissive mapper can introduce irrelevant variants into a supported family.

Neither risk is quantified in this blind draft.

## 8. Clearinghouse treatment-name mapping specification

### 8.1 Scope

The mapper operates solely on a record's `cmName` for family and variant assignment.

It must not inspect outcome values, ratings, study conclusions, record frequencies or popularity.

A record can receive at most one mechanism-family assignment and one operational variant assignment in this pilot.

Compound treatments remain unmapped unless a later version explicitly introduces an appropriate composite mechanism.

A family-level name that fails to identify an eligible variant remains unmapped when that distinction is necessary to apply a rule or exclusion.

### 8.2 Deterministic normalization

Apply the following steps in order.

1. Preserve the original string unchanged for traceability.
2. Reject a missing, non-string or empty input as invalid.
3. Apply Unicode NFKC normalization.
4. Convert to lowercase using locale-independent case conversion.
5. Preserve a trace of potential conjunction and alternative delimiters, including `&`, `+` and `/`, before punctuation replacement.
6. Replace punctuation, including hyphens and slashes, with spaces.
7. Collapse consecutive whitespace and trim the result.
8. Apply only the explicit token substitutions below.
9. Reject an empty normalized result as invalid.
10. Match complete tokens or contiguous token sequences.

Apply the same normalization to mapping expressions before comparison.

Permitted plural normalization:

- `beacons` → `beacon`, `rrfbs` → `rrfb`, `phbs` → `phb`, `intervals` → `interval`.
- `crosswalks` → `crosswalk`, `crossings` → `crossing`, `markings` → `marking`, `backplates` → `backplate`.
- `signs` → `sign`, `supports` → `support`, `phases` → `phase`, `signals` → `signal`.
- `triangles` → `triangle`, `obstructions` → `obstruction`, `objects` → `object`.
- `obstacles` → `obstacle`, `trees` → `tree`, `poles` → `pole`.
- `strips` → `strip`, `stripes` → `stripe`, `lines` → `line`.
- `lanes` → `lane`, `tracks` → `track`, `borders` → `border`.
- `islands` → `island`, `medians` → `median`, `extensions` → `extension`.
- `turns` → `turn`, `movements` → `movement`, `restrictions` → `restriction`.
- `bays` → `bay`, `roundabouts` → `roundabout`, `intersections` → `intersection`.
- `shoulders` → `shoulder`, `delineators` → `delineator`, `markers` → `marker`.
- `barriers` → `barrier`, `guardrails` → `guardrail`, `terminals` → `terminal`.
- `cushions` → `cushion`, `attenuators` → `attenuator`, `slopes` → `slope`.
- `buffers` → `buffer`, `boxes` → `box`, `ramps` → `ramp`.
- `faces` → `face`, `lenses` → `lens`, `zones` → `zone`.

No general stemming, fuzzy matching, embedding similarity or automatic synonym expansion is allowed.

A substitution applies only to an entire token. The matcher performs one pass over the original normalized token stream.

### 8.3 Keyword grammar

A quoted expression denotes a normalized contiguous token sequence.

The operator `|` denotes alternatives.

`ADD(p)` accepts a target phrase `p` appearing as a complete treatment name or immediately following one of these prefixes:

- `install`
- `add`
- `provide`
- `introduce`
- `implement`
- `construct`
- `convert to`
- `change to`
- `upgrade to`

The optional article `a`, `an` or `the` may occur between the prefix and target.

`ACT(p)` requires the complete explicit action phrase `p`. The action verb is part of the mechanism.

For either expression, accept the specified phrase as the entire normalized treatment description. Also permit one terminal location qualifier from this closed list:

- `at intersection`
- `at intersection approach`
- `at signalized intersection`
- `at stop controlled intersection`
- `at unsignalized intersection`
- `at pedestrian crossing`
- `at marked crosswalk`
- `at midblock crossing`
- `on roadway segment`
- `on rural roadway`
- `on urban roadway`
- `on horizontal curve`

Remove a permitted terminal qualifier only after testing for negative keywords and compound-treatment indicators.

Preserve the qualifier in the mapping trace. A qualifier that contradicts the variant's stated location or existing-control scope results in `UNMAPPED_AMBIGUOUS`. It cannot be discarded to obtain a match.

Apply no other deletion of descriptive words.

#### Directional conversion templates

The following additional MC-06 template is permitted:

    convert permissive left turn phasing to protected only left turn phasing

Accept the singular `phase` in place of either occurrence of `phasing`.

The MC-07 conversion phrases listed in Section 2 are also directional templates.

For these templates:

1. Identify the exact authorized source state and target state.
2. Require a complete match to the specified conversion direction.
3. Apply source-state exceptions only to terms explicitly contained within the authorized source state.
4. Determine the variant from the target state.
5. Reject reversed, incomplete or combined conversions.

The source-state term `permissive` in the authorized MC-06 conversion does not disqualify its protected-only target.

Similarly, a source-state reference to existing signal or stop control in an authorized roundabout conversion does not create a second MC-07 assignment.

No other directional interpretation is permitted.

### 8.4 Variant resolution and negative-keyword logic

Evaluate each family's and variant's negative keywords against the full normalized name.

A negative expression matches complete tokens or contiguous token sequences. A negative match disqualifies the affected family or variant except for an explicitly authorized directional conversion.

A family-wide negative expression applies to every variant in that family.

A variant-specific negative expression removes only that variant from consideration.

Use the following procedure.

1. Identify all positive expressions satisfied under Section 8.3.
2. Preserve any recognizable target phrase that appears in a rejected or directionally reversed description for the rejection trace.
3. Apply family-wide negatives.
4. Apply variant-specific negatives.
5. Apply the exact conversion exceptions.
6. Check for contradictory qualifiers, competing mechanisms and compound actions.
7. Assign a family and variant only when exactly one unambiguous eligible interpretation remains.

A complete, more specific approved expression is evaluated as its own target phrase. An embedded shorter expression does not generate a second mapping under the whole-name grammar.

The following distinctions are mandatory.

- RRFB warning and pedestrian hybrid control retain separate variants.
- Ordinary bicycle lanes, buffered lanes and protected facilities retain separate variants.
- Pedestrian, bicycle and general motor-vehicle phase changes retain separate scopes.
- Roadway-edge markings, adjacent-lane markings and intersection path markings retain separate scopes.
- Existing-control conspicuity and conversion to a new control retain separate scopes.
- Turn storage, through-lane continuity and shoulder recovery retain separate scopes.
- Roadside hazard removal, shielding and sight-triangle clearance retain separate scopes.
- A crossing-specific treatment must identify the relevant road user where its crosswalk, bicycle or signal terminology would otherwise be ambiguous.

### 8.5 Compound and ambiguity safeguards

Apply these global safeguards.

- Reject names containing `combined`, `combination`, `package`, `bundle` or `multiple treatment`.
- Reject descriptions joining multiple independent interventions with `and`, `plus`, `&` or `+`.
- Reject a slash or alternative expression that joins distinct plausible treatments unless the complete normalized name is an explicitly approved single target.
- Reject a directional reversal of the intervention.
- Reject unspecified technology when device-specific eligibility is necessary.
- Reject claims of exclusivity when the title permits conflicting concurrent operation.
- Reject a name that independently satisfies more than one family or variant after authorized directional resolution.
- Reject an unqualified generic intervention when multiple variant interpretations remain necessary for rule eligibility.

The mere presence of two words associated with different mechanisms does not authorize a compound classification. The compound rule requires distinct intervention components or an explicit combination indicator.

The removal actions in MC-04 and MC-09 are intentional positive operations.

The restriction actions in MC-02 and MC-06 are also intentional positive operations.

A generic action-direction safeguard must preserve these explicit templates.

Classify the final result using one of the following states.

| State | Meaning |
|---|---|
| `MAPPED` | Exactly one eligible family, one variant and one unambiguous intervention direction remain. |
| `UNMAPPED_NO_MATCH` | No approved positive template matches and no more specific rejection applies. |
| `UNMAPPED_NEGATIVE` | A recognizable candidate is disqualified by a negative expression or reversed intervention direction. |
| `UNMAPPED_AMBIGUOUS` | More than one interpretation remains plausible, a required variant is unspecified, or a location or control qualifier contradicts the target. |
| `UNMAPPED_COMPOUND` | The title identifies a treatment combination. |
| `UNMAPPED_INVALID` | The name is absent, empty or unusable. |

When several rejection reasons apply, retain them all and use the following primary-reason precedence:

`INVALID` → `COMPOUND` → `AMBIGUOUS` → `NEGATIVE` → `NO_MATCH`.

A recognizable candidate for rejection purposes is a name containing an approved target phrase or an explicit negative expression that identifies the affected device or intervention. Generic unrelated words alone cannot establish a candidate family.

### 8.6 Mapping trace and gate behaviour

For each processed name retain:

- Record identifier as supplied, without inventing an identifier.
- Original and normalized `cmName`.
- Mapping version.
- Preserved delimiter and location-qualifier information.
- Matching positive templates.
- Matching negative expressions and their scopes.
- Candidate family and variant sets before rejection.
- Applied conversion exception, if any.
- Final mapping state.
- Assigned family and variant, if any.
- Rejection reasons or review notes.

A record can enter a candidate set only when all of the following hold.

1. Its mapping state is `MAPPED`.
2. Its assigned family has a surviving positive admission.
3. Its assigned variant belongs to that admission's permitted variant set.
4. Applicable exclusions have not removed the variant within the relevant assignment.
5. Any conditional requirements remain attached to the record.

A family match alone is insufficient.

In particular:

- A signal-recognition admission cannot recover a sight-distance record solely through MC-04.
- A rear-end turning-storage admission cannot recover protected phasing or a general turn restriction solely through MC-06.
- A longitudinal bicycle admission cannot recover an intersection-only bicycle record.
- A segment sideswipe admission cannot recover intersection path guidance.
- An RRFB prohibition cannot remove a hybrid-beacon record through family membership alone.

Conditional admission remains conditional after mapping.

Unmapped records must be recorded and exposed for mapping review. They cannot be admitted through approximate matching, family resemblance or a manual assumption hidden from the rule trace.

An empty family-to-record result is a mapping or inventory condition. It does not retroactively erase the mechanism-level firing or create A1.

### 8.7 Version control

Any modification to normalization, positive templates, negative expressions, ambiguity handling, family boundaries, variant boundaries or permitted conversions changes the rule-base version.

Freeze the mapper and rule base together.

Preserve historical mappings with the version that produced them.

A change prompted by later inspection of treatment names must be identified as a subsequent mapping revision. The present blind vocabulary must remain recoverable.

## 9. Provenance and maintenance

### 9.1 Source register

#### S4 — Tier S

MUTCD, Part 4, traffic-control signals and beacon provisions, particularly RRFB application and crossing-control restrictions.

Pointer granularity is part and device topic.

Confirm the adopted edition, revisions, precise provision, exceptions and jurisdictional applicability before operational use.

This pointer governs the authority-review route for X06. Other device and conversion requirements must receive their own appropriate standards review.

#### G1D — Tier G1

NCHRP Research Report 1111 (2024), Chapter 10, decision-tree form connecting diagnostic findings to candidate countermeasures.

Pointer granularity is chapter, diagnosis and treatment topic.

Proposed substantive edge topics include:

- Signalized-intersection rear-end conflicts and signal operation.
- Turning interference and storage.
- Angle conflicts and recognition of governing controls.
- Crossing-path and turning conflicts involving sight distance.
- Protected movement operation and turn restrictions.
- Intersection-form and control conversion.
- Roadway-edge warning, delineation and recovery.
- Roadside hazard and fixed-object mitigation.

These are proposed diagnosis-to-family pointers for verification. No specific decision-tree node, treatment entry or wording is asserted as independently confirmed.

Where the draft relies on the decision-tree form for organization alone, its positive rule retains explicit Tier A edge provenance.

#### G1P — Tier G1

Highway Safety Manual, Part B, Chapters 5–6, diagnosis and countermeasure-selection process.

Pointer granularity is chapter and process.

This source supports the requirement to investigate existing conditions and establish an engineering diagnosis before intervention selection.

No individual treatment eligibility criterion is attributed to this process pointer alone.

#### G2P — Tier G2

PEDSAFE pedestrian crash-group and treatment-selection matrix.

Pointer granularity is crash group, matrix form and treatment topic.

Proposed edge topics include crossing visibility, pedestrian exposure, refuge, crossing geometry, active crossing treatments, pedestrian signal service and turning conflicts.

Verify the individual matrix cells and their movement or roadway limitations.

#### G2B — Tier G2

BIKESAFE bicycle crash-group and treatment-selection matrix.

Pointer granularity is crash group, matrix form and treatment topic.

Proposed edge topics include longitudinal bicycle exposure, marked and separated bicycle space, intersection geometry, bicycle positioning, crossing guidance and bicycle signal operation.

Verify the individual matrix cells and their distinctions among facility types and movement conflicts.

#### G2U — Tier G2

FHWA STEP guide for selecting treatments at uncontrolled pedestrian crossings.

Pointer granularity is guide, selection framework and crossing-treatment topic.

The selection framework considers roadway configuration, speed and traffic volume in combination.

The pilot requests these facts through `Q02` and supplies no invented numerical thresholds.

Verify the RRFB, pedestrian hybrid beacon, refuge, geometric and visibility treatment entries and their applicable conditions.

#### A — Tier A

Author mechanism reasoning.

This is the weakest substantive provenance tier.

It identifies a diagnosis-to-treatment hypothesis that the draft cannot presently attribute with sufficient specificity to a whitelist treatment source.

Authored schema compression, local exclusion boundaries, conclusion-strength choices and mapping grammar are also disclosed as implementation decisions. They are recorded separately from the primary positive-edge classification.

A form-level or process-level citation cannot elevate an unsupported substantive inference above Tier A.

### 9.2 Tier E vocabulary snapshot

**Source** — FHWA Proven Safety Countermeasures list.

**Vocabulary version date** — `2026-07`, month precision, post-change 23-item list as described in the supplied blind context.

**Pilot register date** — 2026-12-17.

**Version warning.** The supplied source history reports a silent change in July 2026 from 28 to 23 countermeasures.

The removed entries were:

- Bicycle lanes.
- Speed cameras.
- Variable speed limits.
- Appropriate speed limits.
- Road diets.

This version history is supplied context and has not been independently checked in this blind draft.

PSC membership is permitted only as versioned vocabulary or priority context.

It must never become a firing condition, exclusion condition, substitute for diagnosis, evidence-strength determination or proof of applicability.

Removal from the PSC list does not establish mechanism inapplicability. Continued membership does not establish the suitability of a treatment for a particular site.

The inclusion of marked bicycle lanes in MC-11 follows the longitudinal separation mechanism and proposed BIKESAFE edge. It does not depend on historical or current PSC membership.

### 9.3 Provenance completeness audit

All 24 positive rules and all 8 exclusion or review rules contain a provenance pointer and an explanation of their intended mechanism or boundary.

The following audit counts each positive rule once by its primary proposed diagnosis-to-family edge provenance.

| Primary edge provenance | Rules | Count |
|---|---|---:|
| Tier G1 — provisional Chapter 10 treatment edge | R06–R19 | 14 |
| Tier G2 — provisional pedestrian matrix or STEP edge | R01–R03 | 3 |
| Tier G2 — provisional bicycle matrix edge | R22–R24 | 3 |
| Tier A — author-inferred edge | R04, R05, R20, R21 | 4 |
| **Total** | | **24** |

The proposed guidance-backed edges comprise 20 of 24 positive rules. All 20 require source verification.

The four Tier A positive edges concern:

- Rear-end conflict to signal recognition.
- Rear-end conflict to STOP recognition.
- Segment sideswipe to adjacent-lane or merge treatment.
- Intersection sideswipe to turning-path or receiving-lane treatment.

R19 additionally contains an authored `RC` strength decision. This decision is recorded independently of its proposed Tier G1 object-impact edge.

The following counts apply to exclusion and review rules.

- Rules with authored scope or implementation boundaries — **7 of 8**, comprising X01–X05, X07 and X08.
- Standards-restriction review grounded directly in Tier S — **1 of 8**, comprising X06.
- Rules lacking both a whitelist pointer and an explicit Tier A identification — **0**.

These counts distinguish intended substantive provenance from verified source support.

No positive edge in this blind revision is marked independently verified.

No formal process pointer is counted as an independently substantiated treatment edge.

During source review, each proposed guidance-backed rule must receive one of the following dispositions:

1. **Verified edge** — The designated source supports the diagnosis and family at the documented granularity.
2. **Verified narrower edge** — The source supports only specified variants or a narrower diagnostic context.
3. **Process support only** — The source supports the decision structure without establishing the treatment connection. Reclassify the edge as Tier A unless another whitelist source supplies it.
4. **Unsupported or conflicting** — Remove, narrow or replace the edge through a versioned revision.

A family containing several intervention variants may require different source dispositions for its members. Preserve that distinction in the source register.

### 9.4 Maintenance responsibilities

- **Rule owner** — `[highway-safety engineering lead]`.
- **Standards reviewer** — `[traffic-control standards specialist]`.
- **Source register owner** — `[research or guidance librarian]`.
- **Mapping owner** — `[treatment taxonomy maintainer]`.
- **Evidence-interface owner** — `[evidence-layer maintainer]`.
- **Independent approval** — `[designated pilot reviewer]`.

Proposed review cadence:

- Quarterly review of standards revisions, source availability and PSC vocabulary changes.
- Immediate impact assessment following an applicable governing-standard change.
- Review of accumulated blind spots and unmapped names at each formally authorized revision.
- Full mechanism, variant, provenance, conflict and grid audit before each freeze.

The source register must preserve, for each verified edge:

- Source identifier and tier.
- Edition, publication date or captured version.
- Exact verified pointer.
- Supported diagnostic scope.
- Supported family and variants.
- Applicable limitations and exceptions.
- Reviewer and verification date.
- Resulting rule-base version.

Preserve the blind version intact after exposure to evaluation results.

Any subsequent outcome-informed revision must be explicitly labelled and independently versioned.

### 9.5 Change log

| Version | Date | Status | Change | Approval |
|---|---|---|---|---|
| `v0.1-blind-draft` | 2026-12-17 | Draft | Initial blind mechanism rules, exclusions, abstention wiring and mapping vocabulary | Pending |
| `v0.2-blind-draft` | 2026-12-17 | Draft | Mechanism-coverage revision only. Broadened 12 families, expanded to 24 positive rules, added variant-sensitive mapping and exclusions, revised edge provenance, strength justification and schema-grid audit. Blind status preserved. | Pending |
| `[next version]` | `[date]` | `[status]` | `[reviewed changes and rationale]` | `[reviewer]` |

## 10. Open questions for human review

### 10.1 Source authority and pointer granularity

1. Which MUTCD edition and amendments govern the intended deployment jurisdiction?
2. What is the exact adopted RRFB restriction, including roundabout entry and departure coverage and the qualifying free-flow turn-lane configuration?
3. Which additional RRFB crossing, warning-sign, placement and operating requirements must accompany X06?
4. Which separate pedestrian hybrid beacon provisions must be recorded for `01.H`?
5. Which Chapter 10 branches in NCHRP Research Report 1111 substantiate each proposed edge in R06–R19?
6. Does that source directly support either rear-end control-recognition hypothesis or either sideswipe hypothesis currently designated Tier A?
7. Which proposed vehicle-mechanism edges require narrower variant scope or continued Tier A designation?
8. Do the PEDSAFE matrix entries support the pedestrian service, turn-restriction, refuge, curb-extension and visibility variants at the indicated level of specificity?
9. Does the BIKESAFE matrix distinguish marked, buffered and physically separated bicycle space, as well as signal separation, intersection geometry and crossing guidance?
10. Which STEP guide edition and selection framework should be recorded for the pilot?
11. Can the July 2026 PSC version change be documented with a dated source snapshot and an archive of the preceding vocabulary?

### 10.2 Mechanism and conclusion-strength decisions

1. Should R03 require explicit evidence of crossing involvement before displaying the family?
2. Does the combined pedestrian exposure and visibility family preserve enough distinction between geometric treatment and recognition treatment?
3. Is the signal or STOP-recognition hypothesis sufficiently plausible from rear-end coding and existing control alone?
4. Should R06 distinguish queue-related rear-end conflicts from dilemma-zone stopping decisions through an additional schema field?
5. Should R07 require explicit turning-vehicle involvement before admitting storage variants?
6. Do R11 and R16 need additional controls on the automatic display of intersection conversion alternatives?
7. Should the signalized-intersection conversion branch admit an independently diagnosed change to all-way stop control?
8. Does protected left-turn service require explicit confirmation of conflicting permissive operation before admission?
9. Does the object-impact diagnosis in R19 justify the sole family-level `RC` designation, or should it remain `PA` until the object's position and function are known?
10. Should the sideswipe branches remain active without travel direction and lane-change information?
11. Is intersection relationship sufficiently informative to distinguish segment and intersection bicycle or sideswipe mechanisms for A2?
12. Are the declared A2 groups precise enough about the indexed movement at intersections with different controls on different approaches?
13. Which mechanism exclusions reflect pilot scope rather than reliable physical incompatibility?
14. Is an explicit exception-only RRFB admission branch justified once the relevant geometric fields become available?

### 10.3 Mapping decisions requiring verification

1. Which permitted treatment-name expressions are too broad to establish the intended variant without additional wording?
2. Does the whole-name grammar exclude legitimate single-mechanism descriptions containing additional technical qualifiers?
3. Which negative expressions could accidentally suppress an authorized directional conversion?
4. Should a subsequent version allow multiple variants within one family for explicitly identifiable single-mechanism packages?
5. How should the mapper distinguish protected-only operation from partial protection when the title omits the permissive state?
6. Which intersection-related bicycle treatments require control-specific variant subdivision?
7. Should ordinary marked crosswalks and generic signal retiming require a more explicit description before record admission?
8. Which additional treatment-name distinctions are necessary to separate roadside shielding from median or crossover protection?

These decisions must be made through a versioned mapping review. No treatment-name frequency information has been used to resolve them in this revision.

### 10.4 Schema gaps most threatening validity

The highest-priority unresolved distinctions are:

- Exact crash movement and conflict geometry, including pedestrian crossing involvement.
- Governing control for the specific approach or crossing.
- Existing devices, phase permissions and treatment condition.
- Roadway lane configuration, operating speed, AADT and crossing exposure.
- Turning movement paths, intersection approach assignments, turning volumes and available storage.
- Signal arrivals, queue formation, detection and stopping decisions.
- Sight distance, lighting and visibility of the relevant control or road user.
- Existing intersection form, control extent and conversion prerequisites.
- Departure direction, shoulder width, recovery area and roadside object function.
- Barrier need, object accessibility and the relative consequences of alternative roadside treatments.
- Sideswipe direction, lane-change involvement, merge configuration and receiving-lane alignment.
- Bicycle travel direction, degree of existing separation, facility continuity, access conflicts and signal overlap.
- Roundabout geometry and channelizing-island separation for standards applicability.

The reviewer should distinguish information required for diagnosis from information required for design, compliance and evidence assessment.

Any new executable field requires an explicit schema change, a revised rule-base version and a repeat of the logical coverage audit.

**End of draft — v0.2-blind-draft — DRAFT NOT FROZEN**

---

## Internal verification note (added after external drafting, 2026-12-17)

- Drafted externally on the 5090 by Codex CLI (gpt-6.3-astra, xhigh, read-only sandbox), two blind rounds: v0.1 (12 singleton classes, 16 rules) revised to this v0.2 after mechanism-coverage feedback only. Neither round received test queries, per-query results, outcome data, or Clearinghouse counts; the revision feedback named missing guideline mechanism families, nothing empirical.
- Counts verified internally: 6 patterns (DP-01..06), 12 mechanism families (MC-01..12), 24 positive rules (R01..R24, each <=3 atomic conditions, no severity condition), 8 exclusion/review rules (X01..X08), typed abstention A1/A2/A3, PSC version-date warning present (2026-07, 28 -> 23), no CMF IDs / effect sizes / star ratings present.
- Provenance honesty check: 20/24 positive edges are *provisional* guideline edges requiring source verification before freeze; 4/24 are Tier A author-inferred (R04, R05, R20, R21); 0 edges independently verified yet. This draft is NOT frozen and must not be hashed/run until the Section 10 open questions and per-edge source verification are dispositioned by a human reviewer.
- Known soft spots flagged internally: R03 is a single-condition broad admission (token only); R11/R16 admit control-conversion family at any existing control subject to exclusions; variant-level admission (e.g. 01.W vs 01.H) adds mapping complexity the gate implementation must honour, or family-level admission will be broader than authored.
