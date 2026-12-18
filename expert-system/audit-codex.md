# HYB expert rules — independent Codex audit

**Auditor** — Codex CLI, `gpt-6.3-astra`, reasoning effort `xhigh`  
**Date context** — 2026-12-17, America/New_York  
**Files audited** — `rules-blind-draft.md` (`v0.2-blind-draft`, `map-v0.2-blind-draft`), `RESULTS.md`, `PREREGISTRATION.md` including its dated amendment. All three read in full.  
**Independence** — Separate audit from the original blind drafting. The original author and auditor belong to the same model family. This creates a material self-consistency and self-preference bias risk. I countered it by independently checking public guidance, constructing counterexamples, enumerating executable predicates, tracing variant reachability, and distinguishing plausible physical mechanisms from defensible treatment-selection rules. I did not treat the draft's explanations, falsifiers or provenance declarations as evidence of correctness.  
**Scope limits** — This is an adversarial LLM audit, not a transportation engineer's review, standards certification, mapping validation or independent replication of the experiment. I inspected selected primary-source passages and decision-tree figures, identified below. I did not verify every individual source branch, every applicable jurisdictional standard, the treatment inventory, implementation code or per-query traces. All remaining source attributions are unverified. Engineering judgments below are my assessments, including where I identify a plausible mechanism without a specific verified source passage.

**Overall disposition — NO-GO for operational exclusion, NO-GO as a validated guideline-derived expert system, GO for presentation as a negative experiment involving a self-designed mechanism-screening prototype.**

The fundamental problem is that HYB frequently turns a plausible question an engineer might investigate into an executable admission boundary that determines which treatments can survive. Those two decisions require very different levels of information.

## 0. Provenance verdict (SHA open design vs self-designed; are such decision-tree rules public?)

**Bo's direct answer — HYB is self-designed, blind-authored by an LLM. It is neither an SHA open design nor a transcription of CMF Clearinghouse decision trees.** The supplied record describes an original implementation inspired by public safety-engineering resources, with a locally authored mapping into Clearinghouse treatment names.

**Yes, actual public decision trees of this general kind exist.** The strongest example is [NCHRP Research Report 1111, Chapter 10, Decision Trees to Support Countermeasure Selection](https://www.nationalacademies.org/read/27890/chapter/12). It contains substantially more than a diagram format. It provides specific diagnostic scenarios and countermeasure branches, drawing on Safety Analyst and other resources, including the CMF Clearinghouse. Its distinction between crash type, facility context and contributing factor is precisely what HYB compresses away. The chapter also expressly treats its candidate lists as non-exhaustive.

| Component | Public source exists? | This artifact's status |
|---|---|---|
| Rule antecedents | Yes. NCHRP 1111 Chapter 10 contains diagnostic decision trees. [HSM Part B](https://www.highwaysafetymanual.org/Pages/hsm_parts.aspx) describes diagnosis and countermeasure selection. | The exact `T/I/C` predicates, three-condition ceiling, 24 positive rules and six patterns are authored HYB choices. No SHA adoption or public equivalence established. |
| Mechanism families | Yes. [PEDSAFE](https://pedbikesafe.org/PEDSAFE/matrix_crash.cfm), [BIKESAFE](https://pedbikesafe.org/BIKESAFE/matrix.cfm), [FHWA STEP](https://highways.dot.gov/sites/fhwa.dot.gov/files/2022-07/STEP_Guide_for_Improving_Ped_Safety_at_Unsig_Loc_3-2018_07_17-508compliant.pdf) and NCHRP identify related countermeasures. | MC-01–MC-12, their compression, boundaries and permitted combinations are local inventions. Similar public treatment names do not establish identical grouping or eligibility. |
| Keyword mapping | Yes. The [CMF Clearinghouse](https://cmfclearinghouse.fhwa.dot.gov/) publishes searchable countermeasures, CMFs and applicability information. | The `cmName` grammar, positive and negative phrases, one-variant restriction and resulting mapping are self-designed. No public Clearinghouse endorsement or audited crosswalk established. |
| Conclusion strengths | Public guidance distinguishes standards, guidance, options, engineering judgment and evidence. | `P/RC/PA/II`, their propagation, the PA default and R19's exceptional RC are authored semantics. They are not official HSM, SHA, FHWA or CMF rating categories. |
| Exclusion types | Yes. The [MUTCD](https://mutcd.fhwa.dot.gov/kno_11th_Editionr1.htm) contains enforceable device provisions subject to adoption and applicability. Public guidance also discusses treatment applicability and existing conditions. | The three-type exclusion taxonomy and seven authored boundaries are HYB constructs. X06 has genuine federal standards support for a narrower RRFB restriction. Its executable implementation and jurisdictional applicability remain separate questions. |

The HSM is an established published professional resource. Its public descriptions and implementation materials should not be confused with unrestricted availability of every edition's complete text. Likewise, the public availability of PEDSAFE/BIKESAFE selection tools does not establish that HYB reproduces their underlying software or complete decision logic.

**What may properly be attributed externally**

- FHWA for the applicable MUTCD provisions, STEP guidance and associated public safety resources.
- NCHRP for published diagnostic decision trees and their actual, verified treatment branches.
- AASHTO's HSM for the established safety-management process.
- The CMF Clearinghouse for its countermeasure and effectiveness-information inventory.
- The HYB authors for the particular rule base, abstraction, mapper, strength decisions, abstention logic and measured experimental result.

I found no evidence in the supplied files that any State Highway Administration designed, approved, validated or deployed HYB. Neither the authorship declaration nor the source references establish SHA provenance.

**Important correction to the provenance discussion.** Some edges called purely author-inferred have genuine public analogues. For example, NCHRP 1111 Figures 78 and 94 explicitly address rear-end crashes and control visibility. That strengthens the plausibility of investigating R04 and R05. It does not substantiate the abbreviated HYB predicates that bypass the diagnostic questions in those figures.

## 1. Summary counts (MUST sum to 32)

| Rule set | reasonable | questionable | clearly-wrong | Total |
|---|---:|---:|---:|---:|
| R01–R24 | 7 | 14 | 3 | 24 |
| X01–X08 | 4 | 2 | 2 | 8 |
| **Total** | **11** | **16** | **5** | **32** |

- **reasonable** — A sound mechanism with an antecedent that provides a defensible, non-misleading reason to screen for that mechanism. Additional engineering checks remain necessary.
- **questionable** — A plausible mechanism with an antecedent, treatment variant, scope or provenance defect capable of materially over-admitting or under-admitting candidates.
- **clearly-wrong** — An inapplicable, directionally inappropriate, internally contradictory or materially misleading rule as written, including a categorical exclusion contradicted by ordinary valid applications.

These verdicts evaluate the actual screening contract. I have allowed substantial latitude for exploratory PA admissions. I have applied a higher burden to RC, categorical exclusion and known control incompatibility.

## 2. Verdict table (all 32, one row each)

Abbreviations used below include RRFB for rectangular rapid flashing beacon, PHB for pedestrian hybrid beacon, LPI for leading pedestrian interval, AWSC for all-way stop control, and ROR for run-off-road.

| ID | Antecedent (short) | Admits/excludes (short) | Verdict | One-line reason |
|---|---|---|---|---|
| R01 | Pedestrian + none-ish | RRFB, PHB | questionable | Neither an actual crossing nor its uncontrolled status is established. |
| R02 | Pedestrian + intersection + signal | LPI, exclusive phase, turn separation | questionable | Signal presence does not establish a concurrent turning conflict. |
| R03 | Pedestrian alone | Refuge, curb extension, markings, lighting | clearly-wrong | Every pedestrian crash is effectively treated as a crossing-treatment opportunity. |
| R04 | Rear-end + signal | Signal recognition | questionable | Real diagnostic branch, but no evidence of late recognition or display deficiency. |
| R05 | Rear-end + stop | STOP recognition | questionable | A normal stop followed by a distracted-driver collision fits equally well. |
| R06 | Rear-end + signal | Coordination, intervals, dilemma-zone measures | questionable | Several operationally distinct mechanisms are opened by one undifferentiated token. |
| R07 | Rear-end + intersection | Left/right turn storage | questionable | No turning interference established, and relevant driveway cases are lost. |
| R08 | Angle + intersection + signal | Signal recognition | reasonable | Missed signal indications are a credible crossing-conflict investigation. |
| R09 | Angle + intersection + stop | STOP recognition, sight distance | reasonable | Missing the sign and failing to see cross traffic are established alternative mechanisms. |
| R10 | Angle + intersection + none-ish | Conflicting-stream sight distance | reasonable | Visibility is a defensible initial check across several residual-control situations. |
| R11 | Angle + intersection | Roundabout, AWSC, signal conversion | questionable | Conflict reorganization is plausible, but conversion alternatives lack prerequisite diagnosis. |
| R12 | Left turn + intersection + signal | Protected left-turn operation | reasonable | The movement and control identify a credible opportunity for temporal separation. |
| R13 | Left turn + intersection | Left-turn storage, restriction | questionable | Storage deficiency and movement elimination have materially different indications. |
| R14 | Left turn + intersection + stop | Sight distance | reasonable | Observing conflicting traffic is a direct requirement for many stop-controlled left turns. |
| R15 | Left turn + intersection + none-ish | Sight distance | reasonable | Gap visibility is directly relevant to many unsignalized left-turn maneuvers. |
| R16 | Left turn + intersection | Roundabout, AWSC, signal conversion | questionable | The left-turn label alone does not identify a control-conversion problem. |
| R17 | ROR + non-intersection | Edge warning, guidance, shoulder recovery | reasonable | Edge departure and initial recovery are directly connected physical mechanisms. |
| R18 | ROR + non-intersection | Roadside hazard mitigation | questionable | A departure warrants roadside inspection but establishes neither a hazard nor a barrier need. |
| R19 | Fixed object + non-intersection | Roadside mitigation at RC | clearly-wrong | Object impact does not establish a roadside hazard, so the exceptional RC is unsupported. |
| R20 | Sideswipe + non-intersection | Same-direction guidance, width, merges | questionable | Direction-blind routing misses opposite-direction conflicts and assumes adjacent-lane problems. |
| R21 | Sideswipe + intersection | Turning-path guidance, lane alignment | questionable | Intersection relationship does not establish overlapping turns or receiving-lane misalignment. |
| R22 | Bicycle + non-intersection | Marked, buffered, separated facilities | questionable | Midblock bicycle crashes include crossing, driveway and parking conflicts. |
| R23 | Bicycle + intersection + signal | Bicycle phase separation | questionable | The relevant overlap, signal permissions and bicycle path are unknown. |
| R24 | Bicycle + intersection | Crossing geometry, markings, bicycle boxes | clearly-wrong | Control-independent admission includes ordinary bicycle boxes on nonsignalized approaches. |
| X01 | Signal | Ordinary MC-01, STOP, sight, AWSC, new signal | questionable | Some valid boundaries are mixed with an unsupported exclusion of signalized sight-distance diagnosis. |
| X02 | Stop | Ordinary MC-01 and existing-signal treatments | reasonable | Existing-signal operations require the applicable signal to exist. |
| X03 | None-ish | Existing signal/STOP mechanisms | reasonable | Defensible for a validated residual category, with no inference that all controls are absent. |
| X04 | Non-intersection | Intersection mechanisms and all MC-06 | clearly-wrong | Excludes ordinary driveway, midblock turn and crossing applications categorically. |
| X05 | Intersection | Roadside, edge, segment lateral and longitudinal bicycle mechanisms | clearly-wrong | Intersection-related crashes can directly involve all these features. |
| X06 | Pedestrian | RRFB restriction review | reasonable | Real device-specific restriction and exceptions, with no schema-only final prohibition. |
| X07 | Every admission | Inventory review | reasonable | Existing installations must be checked, and unknown inventory has no exclusionary force. |
| X08 | Non-pedestrian | All pedestrian families | questionable | Useful routing boundary, but it blocks legitimate shared crossing and bicycle applications. |

## 3. Per-rule audit (R01-R24, then X01-X08)

### Interpretation of the source checks

The provenance assessments below reference the following independently inspected material.

- **G1D** — [NCHRP 1111 Chapter 10](https://www.nationalacademies.org/read/27890/chapter/12), including its explanation, Table 16 and selected original decision-tree figures. A figure addressing a topic verifies substantially less than an unconditional HYB admission.
- **G1P** — [HSM Part B description](https://www.highwaysafetymanual.org/Pages/hsm_parts.aspx), establishing the diagnostic and selection process. No treatment-specific edge is inferred from this alone.
- **G2P** — [PEDSAFE crash-type analysis](https://pedbikesafe.org/PEDSAFE/guide_analysis_CrashTypeAnalysis.cfm), its crash matrix and selected treatment information.
- **G2B** — [BIKESAFE crash-type analysis](https://pedbikesafe.org/BIKESAFE/guide_analysis_CrashTypeAnalysis.cfm) and its matrix description. The interactive bicycle crash matrix itself returned an error during review. Its individual cells remain unverified.
- **G2U** — [FHWA STEP uncontrolled crossing selection guide](https://highways.dot.gov/sites/fhwa.dot.gov/files/2022-07/STEP_Guide_for_Improving_Ped_Safety_at_Unsig_Loc_3-2018_07_17-508compliant.pdf), including its roadway-condition selection framework.
- **S4** — [MUTCD 11th Edition with Revision 1, Part 4](https://mutcd.fhwa.dot.gov/pdfs/11th_Editionr1/part4r1.pdf), especially §§4C.01, 4J.01–02 and 4L.01. Other MUTCD parts are identified where separately checked.

The recorded experimental provenance remains **20 provisional edges and four Tier A edges, with zero independently verified at the time of drafting**. The source checks in this audit are subsequent, selective corroborations and challenges. They do not retrospectively certify the frozen experiment.

References to false-exclusion risk describe mechanisms by which loss can occur. The supplied aggregate results do not identify each rule's empirical contribution.

### R01 — Active warning or control at a potentially uncontrolled crossing

- **Verdict** — questionable
- **Plausibility** — RRFBs can increase crossing conspicuity and yielding. PHBs can provide controlled pedestrian service where ordinary gaps are inadequate. Both are real crossing interventions.
- **Antecedent logic** — `pedestrian + none-ish` establishes neither crossing involvement nor an uncontrolled approach. A pedestrian walking along the road or a crossing subject to a YIELD sign is an immediate counterexample. Speed, lanes, volume, gaps and crossing demand are absent.
- **Mechanism mapping readability/common sense** — Both are obvious names once an appropriate crossing is established. Their indications, obligations and engineering requirements differ substantially. Opening them together without that diagnosis is premature.
- **Provenance tier** — G2U/G2P support narrower applications. STEP uses roadway conditions, and MUTCD §§4J.01 and 4L.01 distinguish the two devices. The HYB predicate remains authored.
- **False-exclusion risk** — False admissions at non-crossing or controlled locations. Conversely, X01/X02 and the absence of an exception-specific admission can lose legitimate crossings near other controls.
- **Concrete fix** — Require `crossing_involved=yes` and approach-level control classification. Split `01.W` and `01.H`. Keep both at II until their distinct control, crosswalk and engineering-study questions are resolved.

### R02 — Pedestrian separation from turning traffic at a signal

- **Verdict** — questionable
- **Plausibility** — A pedestrian head start can improve conspicuity before turns begin. Exclusive service or turn restrictions can remove concurrent conflicts.
- **Antecedent logic** — A through vehicle running a red light, a pedestrian crossing against the indication and inadequate pedestrian clearance can all satisfy R02 without a turning conflict.
- **Mechanism mapping readability/common sense** — LPI is a natural exploratory candidate. Exclusive pedestrian service and time-specific turn prohibitions have larger operational implications. They should not automatically inherit the same diagnosis.
- **Provenance tier** — G2P is credible for turning-conflict scenarios. [PEDSAFE's signal timing guidance](https://pedbikesafe.org/PEDSAFE/countermeasures_detail.cfm?CM_NUM=47) and [NCHRP Figure 92](https://www.nationalacademies.org/read/27890/assets/images/himg-220-1.jpg) distinguish circumstances and service alternatives.
- **False-exclusion risk** — Missing clearance-time, detection, accessibility and through-vehicle compliance branches may leave the actual mechanism outside the candidate set.
- **Concrete fix** — Retain a pedestrian signal-operation investigation. Require identified movement overlap for MC-02 PA. Separate head start, exclusive service and turn restriction, with independent delay and diversion checks.

### R03 — Crossing exposure and visibility

- **Verdict** — clearly-wrong
- **Plausibility** — Each treatment can help a pedestrian crossing. A pedestrian struck while walking along a road with no sidewalk, or by a backing vehicle in an access area, presents a different physical problem.
- **Antecedent logic** — The single `pedestrian` token is sufficient under every `I/C` combination. No executable uncertainty remains, even regarding the existence of a crossing interaction.
- **Mechanism mapping readability/common sense** — A refuge or curb extension for a walking-along-roadway crash is a conspicuous mismatch. Crossing lighting for a daylight-only conflict and new markings at an already marked location are also weak. Markings alone may be inadequate on a demanding multilane crossing.
- **Provenance tier** — G2P/G2U are inflated at this granularity. [PEDSAFE](https://pedbikesafe.org/PEDSAFE/guide_analysis_CrashTypeAnalysis.cfm) distinguishes walking along the roadway, backing, turning and crossing scenarios. STEP evaluates actual crossing conditions.
- **False-exclusion risk** — R03 guarantees apparent pedestrian coverage while omitting sidewalks, walking space, speed and other mechanisms. It can conceal an effective diagnosis failure without producing A1.
- **Concrete fix** — Delete the unconditional PA. Introduce crossing, longitudinal, backing/access and unresolved pedestrian branches. Require crossing involvement before MC-03 PA, then separate geometry from recognition and illumination.

### R04 — Late recognition of a signal

- **Verdict** — questionable
- **Plausibility** — Poor signal conspicuity or inadequate advance visibility can produce late braking followed by a rear-end collision.
- **Antecedent logic** — A vehicle striking the back of a stationary queue at a clearly visible signal produces the same inputs. `I=no` is sometimes legitimate for queue influence, but the relevant influence must be established.
- **Mechanism mapping readability/common sense** — Backplates and supplemental signal faces are understandable when recognition is deficient. They are a stretch when the problem is queue visibility, distraction, friction or spillback.
- **Provenance tier** — Tier A is conservative. [NCHRP Figure 78](https://www.nationalacademies.org/read/27890/assets/images/himg-199-1.jpg) explicitly connects rear-end and angle diagnosis with signal visibility, conditional on sight distance, backdrop and glare.
- **False-exclusion risk** — Narrow vocabulary and missing queue, friction and speed mechanisms matter more than failure to add more signal hardware.
- **Concrete fix** — Recast as a signal-visibility question. Keep `04.S` at II pending an approach visibility or late-recognition finding. Add a separate queue-end visibility branch.

### R05 — Late recognition of a stop requirement

- **Verdict** — questionable
- **Plausibility** — An obscured or unexpected STOP sign can cause sudden braking. Ordinary compliance followed by a following-driver error is an equally credible alternative.
- **Antecedent logic** — The rule does not identify the stopped approach, advance visibility, approach speed or whether the lead driver stopped unexpectedly. A queue behind a normal STOP sign satisfies it.
- **Mechanism mapping readability/common sense** — Larger signs and advance warning are recognizable candidates when a sign is difficult to detect. They do little for hesitation while searching for a gap after stopping.
- **Provenance tier** — Tier A understates available topical support. [NCHRP Figure 94](https://www.nationalacademies.org/read/27890/assets/images/himg-223-1.jpg) contains a closely related diagnostic branch with visibility checks. The broad predicate remains unverified.
- **False-exclusion risk** — Over-admits sign enhancement and misses sight distance after stopping, access conflicts and downstream queue problems.
- **Concrete fix** — Gate PA on confirmed approach relevance plus insufficient recognition distance or late recognition. Add separate branches for post-stop gap selection and queue interference.

### R06 — Signal timing, progression and dilemma-zone operation

- **Verdict** — questionable
- **Plausibility** — Arrival patterns, queue formation, phase transitions and high-speed stopping decisions can all contribute to rear-end collisions.
- **Antecedent logic** — An isolated low-speed signal with no coordination opportunity, an oversaturated corridor and a high-speed actuated approach satisfy identical predicates. Their operational diagnoses differ substantially.
- **Mechanism mapping readability/common sense** — Coordination, adaptive operation, yellow change, red clearance and dilemma-zone detection are not interchangeable. An all-red interval primarily addresses separation before conflicting traffic is released. Its connection to rear-end stopping is less direct.
- **Provenance tier** — G1D has real, narrower support. [Figure 87](https://www.nationalacademies.org/read/27890/assets/images/himg-212-1.jpg) and [Figure 91](https://www.nationalacademies.org/read/27890/assets/images/himg-217-1.jpg) ask about capacity, interval adequacy and neighboring signals before identifying alternatives.
- **False-exclusion risk** — The broad admission may produce irrelevant candidates while omitting queue warning, friction, speed or an identified storage deficiency. Restricting interval review to rear-end tokens also misses angle-related clearance problems.
- **Concrete fix** — Split progression/queues, yellow change, red clearance and dilemma-zone detection. Introduce separate operational findings. Admit an interval calculation review before admitting a direction-specific interval change.

### R07 — Turning deceleration and storage in a through stream

- **Verdict** — questionable
- **Plausibility** — A vehicle slowing to turn or an overflowing bay can block through traffic, creating substantial speed differentials.
- **Antecedent logic** — Intersection relationship does not establish a turn, its direction, insufficient storage or interference. A stopped through queue fires R07. A midblock shopping-center driveway with genuine turning blockage can fail it.
- **Mechanism mapping readability/common sense** — An injury pattern involving left-turn queues makes left-turn storage natural. Simultaneous left, right and two-way center turn-lane admission is excessive. Added turn lanes can lengthen pedestrian crossings.
- **Provenance tier** — G1D has conditional support in [Figure 87's storage branch](https://www.nationalacademies.org/read/27890/assets/images/himg-213-1.jpg). [FHWA's turn-lane guidance](https://highways.dot.gov/safety/proven-safety-countermeasures/dedicated-left-and-right-turn-lanes-intersections) corroborates the movement-specific mechanism and pedestrian trade-off.
- **False-exclusion risk** — Directly misses driveway-related turn storage under `I=no`, especially combined with X04. May admit the wrong turn direction at intersections.
- **Concrete fix** — Replace hard intersection dependence with `turning_interference=yes`. Branch by left/right, existing lane, storage overflow and access context. Separate center turn lanes from exclusive intersection bays.

### R08 — Signal recognition in an angle conflict

- **Verdict** — reasonable
- **Plausibility** — Failure to identify a governing red indication can permit entry across another vehicle's path. Checking signal visibility is a standard diagnostic step.
- **Antecedent logic** — Angle, intersection and signal together give a credible investigation target. They still cannot distinguish red-light entry, permissive turning, late clearance or unrelated gap error.
- **Mechanism mapping readability/common sense** — Signal conspicuity, advance visibility and supplemental faces are understandable candidates. The rule appropriately limits itself to recognition variants.
- **Provenance tier** — G1D is credible for a narrower edge through [NCHRP Figure 78](https://www.nationalacademies.org/read/27890/assets/images/himg-199-1.jpg). The figure's additional visibility tests remain necessary.
- **False-exclusion risk** — The important loss occurs through absent parallel branches for timing, sight distance, speed, friction, and movement permissions. R08 alone cannot carry the signalized angle diagnosis.
- **Concrete fix** — Retain PA as an investigation. Add separate crossing-path visibility and phase/clearance hypotheses, and require a display-specific deficiency before selecting a particular signal enhancement.

### R09 — Stop recognition and conflicting-stream visibility

- **Verdict** — reasonable
- **Plausibility** — A motorist may miss the STOP sign or comply and subsequently be unable to see crossing traffic. These mechanisms demand different inspections.
- **Antecedent logic** — A stop-controlled intersection angle conflict provides a sound reason to investigate both. Approach assignment, stop extent, actual compliance and major-road speed remain unresolved.
- **Mechanism mapping readability/common sense** — STOP conspicuity and sight-triangle restoration are obvious alternatives. Visibility of the sign must remain distinguishable from visibility after stopping.
- **Provenance tier** — G1D has direct topical and conditional support in [Figure 94](https://www.nationalacademies.org/read/27890/assets/images/himg-223-1.jpg) and [Figure 95](https://www.nationalacademies.org/read/27890/assets/images/himg-225-1.jpg).
- **False-exclusion risk** — The current branch misses gap judgment despite adequate visibility, excessive approach speeds, major-road priority issues and offset-related obstructions.
- **Concrete fix** — Retain both PA investigations. Split compliance failure from post-stop observation. Add approach designation, gap adequacy and obstruction type to the verification pathway.

### R10 — Crossing-stream visibility under residual control

- **Verdict** — reasonable
- **Plausibility** — Drivers negotiating an uncontrolled or yield-controlled intersection depend on timely observation of conflicting traffic. Sight obstruction can directly cause crossing-path conflicts.
- **Antecedent logic** — The residual category is too coarse for defining priority, but it is adequate for screening a visibility investigation. An already existing roundabout needs different sight-distance analysis.
- **Mechanism mapping readability/common sense** — Removing a confirmed obstruction or restoring an appropriate sight triangle is intelligible. Indiscriminately maximizing sight distance at every configuration would be inappropriate.
- **Provenance tier** — G1D provides narrower support through NCHRP's unsignalized sight-distance scenarios. The equivalence of `none-ish` and those scenarios is unverified.
- **False-exclusion risk** — Restriction to `I=yes` loses access-point conflicts. Residual-control cases also lack targeted priority, speed and gap-selection alternatives.
- **Concrete fix** — Retain `04.G` as PA investigation. Classify priority, YIELD, circular intersection and genuinely uncontrolled cases before prescribing a particular visibility change.

### R11 — Reorganize crossing conflicts at an intersection

- **Verdict** — questionable
- **Plausibility** — Changing intersection form can reduce severe crossing conflicts. A roundabout can alter conflict angles and speeds, while signalization or AWSC changes right-of-way allocation.
- **Antecedent logic** — Any intersection angle token opens conversion review. There is no crash pattern, approach balance, deficiency diagnosis, volume, gap assessment, operating speed or existing-form determination.
- **Mechanism mapping readability/common sense** — A roundabout is an understandable strategic alternative for recurrent crossing conflicts. AWSC and signalization are substantial, context-dependent changes. At an existing AWSC or roundabout, automatic conversion candidates can be nonsensical.
- **Provenance tier** — G1D supports narrower branches. [NCHRP Figure 95](https://www.nationalacademies.org/read/27890/assets/images/himg-225-1.jpg) links particular sight-distance findings to alternatives. [MUTCD §2B.12](https://mutcd.fhwa.dot.gov/pdfs/11th_Editionr1/Chapter2br1.pdf) and [§4C.01](https://mutcd.fhwa.dot.gov/pdfs/11th_Editionr1/part4r1.pdf) require distinct forms of engineering evaluation.
- **False-exclusion risk** — The conversion menu creates false relevance while lower-impact access, sight, friction and speed remedies are missing. X01 additionally suppresses an alternative control-conversion pathway without a general prohibition.
- **Concrete fix** — Replace automatic conversion PA with an II intersection-control evaluation. Require a diagnosed correctable conflict pattern plus existing-form verification. Activate separate roundabout, AWSC and signal study branches.

### R12 — Protected left-turn operation at a signal

- **Verdict** — reasonable
- **Plausibility** — A protected movement can temporally separate a left turn from opposing through traffic and other conflicting movements.
- **Antecedent logic** — Movement, intersection and signal together support investigation. Existing protected-only operation, a turning rear-end, an opposing red-light violation or pedestrian conflict may negate the proposed solution.
- **Mechanism mapping readability/common sense** — Protected phasing is an immediately recognizable candidate. Adding protected time and eliminating permissive operation have materially different implications.
- **Provenance tier** — G1D has relevant narrower support in [NCHRP Figure 84](https://www.nationalacademies.org/read/27890/assets/images/himg-207-1.jpg), which asks about gap acceptance and lane arrangement.
- **False-exclusion risk** — An angle-coded permissive left-turn conflict may never reach R12. The mapper excludes protected-permissive changes even when adding protection is the actual intervention.
- **Concrete fix** — Retain PA for a protected-movement investigation. Record opposing movement and existing permissions. Separate adding protection, eliminating permissive service, and optimizing existing protected operation.

### R13 — Left-turn storage or movement restriction

- **Verdict** — questionable
- **Plausibility** — A dedicated waiting area can prevent interference with following traffic. Restricting a turn can remove a crossing conflict altogether.
- **Antecedent logic** — A left-turn crash does not establish a storage problem. A turning vehicle struck by opposing traffic from an adequate bay is an obvious counterexample.
- **Mechanism mapping readability/common sense** — Storage and prohibition have different objectives. A conventional left-turn bay, two-way center lane and movement prohibition should not share a single operational decision.
- **Provenance tier** — G1D has conditional examples in [NCHRP Figure 82](https://www.nationalacademies.org/read/27890/assets/images/himg-205-1.jpg). The unconditional pair is unsupported.
- **False-exclusion risk** — The rule overlooks offset correction, permissive sight distance at signals, driveway management and alternative left-turn designs. It can also divert traffic to a more hazardous location.
- **Concrete fix** — Require blockage or storage deficiency for `06.L`. Require a documented crossing conflict and diversion/access evaluation for `06.X`. Add a separate turn-lane offset branch.

### R14 — Left-turn sight restriction at stop control

- **Verdict** — reasonable
- **Plausibility** — A driver entering or crossing a major traffic stream must see enough of that stream to identify an acceptable gap.
- **Antecedent logic** — The conjunction establishes a legitimate sight-distance investigation, although a major-road left turn and a minor-road departure require different viewing geometry.
- **Mechanism mapping readability/common sense** — Obstruction removal is an intuitive candidate. Parking setbacks, sight-triangle correction and offset changes need more specific treatment mapping.
- **Provenance tier** — G1D is credible at the narrower sight-distance and gap-selection level. [NCHRP Figure 95](https://www.nationalacademies.org/read/27890/assets/images/himg-225-1.jpg) supplies relevant checks. Exact HYB left-turn encoding remains unverified.
- **False-exclusion risk** — A driveway left turn, signalized permissive turn or angle-coded equivalent may lose the same treatment mechanism.
- **Concrete fix** — Retain PA and distinguish entering, crossing and major-road turning paths. Apply movement-specific sight checks independent of the global control label.

### R15 — Left-turn sight restriction under residual control

- **Verdict** — reasonable
- **Plausibility** — An obscured opposing vehicle or cross stream can directly interfere with an unsignalized left-turn decision.
- **Antecedent logic** — The left-turn label provides meaningful movement information. The rule lacks priority assignment, actual opposing direction, access geometry and existing circular intersection information.
- **Mechanism mapping readability/common sense** — A sight-distance investigation is sensible. Sight-triangle work, opposing turn-lane offsets and speed management should remain distinct.
- **Provenance tier** — G1D is credible for a narrower unsignalized investigation. [NCHRP Figure 98](https://www.nationalacademies.org/read/27890/assets/images/himg-230-1.jpg) illustrates how gap and speed problems require additional distinctions.
- **False-exclusion risk** — The same sight issue at a driveway or a signalized permissive turn is outside this branch.
- **Concrete fix** — Merge R14 and R15 into a movement-based visibility screen with control-specific verification. Add permissive signalized and access-point routes.

### R16 — Reorganize intersection left-turn conflicts

- **Verdict** — questionable
- **Plausibility** — A change of intersection form can eliminate or reshape difficult direct left turns. That can be a legitimate strategic alternative.
- **Antecedent logic** — A left-turn token includes ordinary storage, path-tracking, gap-selection and compliance problems. No evidence establishes that right-of-way assignment or intersection form is the relevant design defect.
- **Mechanism mapping readability/common sense** — A roundabout merits consideration under some conflict patterns. Automatically opening AWSC and signal conversion for a single generic turning diagnosis is especially difficult to justify.
- **Provenance tier** — G1D has partial support for certain roundabout and turn-management scenarios. I did not establish an NCHRP branch supporting all three conversions from this antecedent.
- **False-exclusion risk** — Broad conversion admission may coexist with failure to retrieve offset work, alternative left-turn configurations, median opening management or driveway changes.
- **Concrete fix** — Merge with R11 as an II intersection-control study referral. Introduce explicit conflict-pattern, existing-control, geometry, volume and feasibility gates for each conversion.

### R17 — Prevent outward departure or support initial recovery

- **Verdict** — reasonable
- **Plausibility** — Warning a drifting driver, making the edge visible and providing recoverable shoulder space address successive stages of roadway departure.
- **Antecedent logic** — ROR on a road segment is a relatively direct trigger. Departure side, intentional avoidance, skid conditions, curvature and edge condition remain unknown.
- **Mechanism mapping readability/common sense** — Edge lines, shoulder rumble strips and recoverable shoulders are natural candidates. Chevron signs require a relevant alignment condition. SafetyEdge-type treatment addresses a pavement-edge problem distinct from shoulder width.
- **Provenance tier** — G1D has substantial narrower support in [NCHRP Figure 24](https://www.nationalacademies.org/read/27890/assets/images/himg-107-1.jpg) and [Figure 35](https://www.nationalacademies.org/read/27890/assets/images/himg-126-1.jpg).
- **False-exclusion risk** — X05 blocks actual intersection-area departures. Missing centerline, friction, speed and drainage mechanisms limit recovery even for valid segment events.
- **Concrete fix** — Retain PA for edge investigation. Introduce departure side, curve/tangent, surface condition and bicycle/shoulder use checks. Extend to documented intersection-approach departures.

### R18 — Reduce roadside hazard exposure after departure

- **Verdict** — questionable
- **Plausibility** — A departing vehicle can encounter rigid objects, hazardous terrain or insufficient recovery space. Investigating the roadside environment is appropriate.
- **Antecedent logic** — An ROR event can end harmlessly in a broad, traversable recovery area or involve a vehicle returning to the roadway before impact. No reachable hazard is identified.
- **Mechanism mapping readability/common sense** — Clear-zone and slope inspection are natural. Breakaway supports and shielding are conditional upon a compatible object and a demonstrably favorable change in impact consequences.
- **Provenance tier** — G1D has narrower support. [NCHRP Figure 35's hazard branch](https://www.nationalacademies.org/read/27890/assets/images/himg-127-1.jpg) explicitly checks object presence and mitigation feasibility before identifying alternatives.
- **False-exclusion risk** — The four-way menu can misdirect review toward hardware. ROR events near intersections lose the entire branch. Terrain, barrier repair and traversability options have limited mapping.
- **Concrete fix** — Retain PA for roadside inventory. Require a reachable hazard for intervention-level admission. Separate terrain, object removal, yielding design and comparative shielding evaluation.

### R19 — Examine the roadside object-impact mechanism

- **Verdict** — clearly-wrong
- **Plausibility** — A fixed-object token establishes contact with an object. It does not establish that the object is a removable or shieldable roadside hazard. A median barrier, existing protective rail, in-roadway island or bridge feature supplies a counterexample.
- **Antecedent logic** — `I=no` provides no reliable information about the object's location, safety function, departure path or whether another object would have been struck without the protective installation.
- **Mechanism mapping readability/common sense** — Inspecting the struck object is obvious. Granting the roadside mitigation family unique RC status is unjustified when the event may lie outside that family's own definition. Shielding a protective barrier is a particularly revealing mismatch.
- **Provenance tier** — G1D supports conditional roadside mitigation. The RC decision is entirely authored. [FHWA roadside design guidance](https://highways.dot.gov/sites/fhwa.dot.gov/files/Chapter_08-20251105.pdf) requires consideration of hazard type and comparative impact consequences.
- **False-exclusion risk** — An incorrect roadside classification can suppress median, departure-prevention and existing-barrier improvement mechanisms. The exceptional label also creates misplaced confidence even if nominally unscored.
- **Concrete fix** — Remove RC. Create an object-identification and path-reconstruction investigation. Keep MC-09 at II until roadside location and hazard relevance are established, then PA for compatible variants only.

### R20 — Segment lane separation and merge continuity

- **Verdict** — questionable
- **Plausibility** — Same-direction lane drift, forced merging and inadequate lateral clearance can cause sideswipes.
- **Antecedent logic** — Sideswipe direction is unknown. Two vehicles brushing across a centerline on an undivided two-lane road and two vehicles merging in a multilane freeway section have identical HYB inputs.
- **Mechanism mapping readability/common sense** — Wider white lane lines, additional width and merge extensions are plausible for different same-direction problems. They can be irrelevant or directionally inappropriate for the opposing-traffic example.
- **Provenance tier** — Tier A is appropriate for the compressed inference. NCHRP Table 16 differentiates same- and opposite-direction scenarios. [FHWA rumble-strip guidance](https://highways.dot.gov/safety/rwd/keep-vehicles-road/rumble-strips/rumble-strip-implementation-guide-addressing-noise) identifies centerline treatments for opposing conflicts.
- **False-exclusion risk** — Opposing sideswipes receive no matching centerline mechanism. A known gap is disguised by guaranteed MC-10 coverage whenever `I=no`.
- **Concrete fix** — Require relative travel direction and distinguish drift, intentional lane change, merge, parking contact and opposing encroachment. Keep MC-10 at II until direction is known.

### R21 — Intersection turning-path and receiving-lane alignment

- **Verdict** — questionable
- **Plausibility** — Parallel turns, offset approaches and overlapping receiving paths are real sideswipe mechanisms.
- **Antecedent logic** — An intersection-related sideswipe can occur during an upstream lane change into a turn queue, during a downstream merge, or between opposing vehicles. None necessarily requires path guidance through the intersection.
- **Mechanism mapping readability/common sense** — Dotted extensions and turning guides are obvious for ambiguous multiple-lane paths. They are a stretch for an isolated approach lane change or parking contact.
- **Provenance tier** — Tier A is honest for the broad edge. The existence of established intersection-marking practices does not verify this crash-token inference.
- **False-exclusion risk** — R21 and X05 exclude segment-type lateral remedies even when the approach merge caused the collision. No opposing-direction route exists.
- **Concrete fix** — Require turning-path overlap, lane-assignment ambiguity or observed receiving-lane discontinuity for PA. Permit both approach and intersection mechanisms for one documented conflict sequence.

### R22 — Longitudinal bicycle travel-space separation

- **Verdict** — questionable
- **Plausibility** — Dedicated bicycle space can reduce conflicts with overtaking and alongside motor vehicles.
- **Antecedent logic** — `I=no` can describe a midblock crossing, a motorist emerging from a driveway, a bicycle entering from a path, dooring or an overtaking collision. The relevant movement remains unknown.
- **Mechanism mapping readability/common sense** — Marked, buffered and physically protected lanes are recognizable facility options. They differ sharply in operating context, driveway visibility and parking-interface requirements.
- **Provenance tier** — G2B supports narrower longitudinal scenarios. [BIKESAFE](https://pedbikesafe.org/BIKESAFE/guide_analysis_CrashTypeAnalysis.cfm) explicitly separates overtaking, midblock entry and turning scenarios. The automatic location-based substitution is unsupported.
- **False-exclusion risk** — Midblock crossing, curbside conflict, parking and driveway treatments disappear. X05 removes longitudinal continuity treatments at intersections.
- **Concrete fix** — Classify relative trajectory and parking/access involvement first. Retain longitudinal facilities at PA for relevant exposure. Require speed, traffic volume, width and continuity assessment before variant selection.

### R23 — Bicycle signal separation

- **Verdict** — questionable
- **Plausibility** — Separating a bicycle through movement from a conflicting motor-vehicle turn can reduce overlap. Advance service can establish bicycle visibility before a turn begins.
- **Antecedent logic** — A bicycle crash at a signal may involve detection failure, insufficient clearance, red-light entry, wrong-way travel or an overtaking conflict that occurred outside the phase interaction.
- **Mechanism mapping readability/common sense** — A leading bicycle interval provides partial separation. An exclusive phase provides a different service arrangement. Combining them in `12.P` obscures the distinction.
- **Provenance tier** — G2B has partial topical support. [NCHRP Figure 93](https://www.nationalacademies.org/read/27890/assets/images/himg-222-1.jpg) asks whether movements need separation. Exact BIKESAFE support for every timing variant is unverified.
- **False-exclusion risk** — Detection, signal activation, clearance changes and approach facility continuity may be more relevant but are excluded or absent.
- **Concrete fix** — Require a documented signal-related conflict. Split leading, protected/exclusive, detection and clearance mechanisms. Check existing phase permissions and bicycle travel direction.

### R24 — Bicycle crossing geometry and path guidance

- **Verdict** — clearly-wrong
- **Plausibility** — Crossing alignment, spatial protection and visible guidance can reduce turning conflicts. The treatment must match the bicycle movement and control.
- **Antecedent logic** — `bicycle + I=yes` admits both `12.G` and `12.M` at signal, STOP and residual control. No removal in X02/X03 addresses the ordinary bicycle-box component of `12.M`.
- **Mechanism mapping readability/common sense** — An ordinary bicycle box serves cyclists waiting in front of stopped motorists during a red phase. That mechanism has no corresponding red phase at an ordinary STOP-controlled approach. A two-stage bicycle turn box is a separate treatment.
- **Provenance tier** — G2B is insufficient for the combined variant. [MUTCD Part 9, §§9E.11–12](https://mutcd.fhwa.dot.gov/pdfs/11th_Editionr1/part9r1.pdf) distinguishes the two box types and describes the signal-specific operation of an ordinary bicycle box.
- **False-exclusion risk** — The rule creates a definite false-admission route while X04 blocks legitimate midblock crossing geometry. It also omits treatment of the approach continuity involved in many intersection bicycle conflicts.
- **Concrete fix** — Split conventional bicycle boxes, two-stage turn boxes, crossing markings, setback geometry and protection islands. Require relevant signal operation for conventional boxes and independent movement-specific checks for the other variants.

### X01 — Existing signal-control boundary

- **Verdict** — questionable
- **Plausibility** — An existing signal generally precludes treating the same movement as an ordinary uncontrolled crossing or installing its first conventional signal. Signalized sites can nevertheless have severe sight restrictions.
- **Antecedent logic** — `C=signal` alone establishes neither the absence of a permissive conflict nor the inapplicability of visibility improvement. Signalized left turns obscured by opposing queues are a common counterexample.
- **Mechanism mapping readability/common sense** — Suppressing STOP-sign enhancement and duplicate signalization is intelligible. Suppressing `04.G` within the only represented visibility diagnosis and categorically closing `07.A` mixes physical relevance with pilot scope.
- **Provenance tier** — The exclusion is authored Tier A. [NCHRP Figure 82](https://www.nationalacademies.org/read/27890/assets/images/himg-205-1.jpg) explicitly includes sight-distance diagnosis at signalized intersections.
- **False-exclusion risk** — Removes or leaves unreachable valid sight-triangle and offset treatment. The RRFB exception referral also lacks a positive recovery route.
- **Concrete fix** — Retain existing-device boundaries. Restore sight-distance review for permissive and turning conflicts. Classify signal removal or major control change as a separate engineering study, not mechanism impossibility.

### X02 — Existing stop-control boundary

- **Verdict** — reasonable
- **Plausibility** — A STOP-controlled movement has no existing signal timing plan, signal phases or signal faces to modify.
- **Antecedent logic** — Valid if the control truly describes the relevant movement. A minor-street STOP at an intersection with an uncontrolled major-road pedestrian crossing cannot stand in for the crossing's own control.
- **Mechanism mapping readability/common sense** — The restrictions on existing-signal operation are clear. Closing the ordinary uncontrolled-crossing route is defensible at the actually stopped approach, with separate review for other movements.
- **Provenance tier** — Authored boundary with sound physical logic. G1D/G2 context supplies no blanket legal prohibition.
- **False-exclusion risk** — Incorrect control indexing can lose major-road crossing options or signal-related upstream treatments. Existing AWSC cannot be distinguished from partial STOP control.
- **Concrete fix** — Retain the boundary conditional on verified approach assignment. Record stop extent and crossing-leg control separately. Preserve explicit conversion and adjacent-control investigations.

### X03 — Residual non-signal control boundary

- **Verdict** — reasonable
- **Plausibility** — Existing signal operation and STOP-sign enhancement require the corresponding device to exist.
- **Antecedent logic** — Sound only under a validated coding contract that excludes existing signal and STOP operation from `none-ish`. YIELD control, roundabouts and other devices must remain possible.
- **Mechanism mapping readability/common sense** — Suppressing timing or signal-face improvements is straightforward. The same input is insufficient to infer RRFB eligibility or an uncontrolled crossing.
- **Provenance tier** — Tier A implementation boundary. Its credibility depends on the source data dictionary, which was not supplied.
- **False-exclusion risk** — Misclassified or aggregated controls can suppress valid treatments. The absence of a YIELD-specific diagnosis leaves other unrepresented mechanisms.
- **Concrete fix** — Validate the residual category against the original coding scheme. Split YIELD, roundabout, genuinely uncontrolled and other/uncertain controls in the next schema.

### X04 — Non-intersection diagnostic boundary

- **Verdict** — clearly-wrong
- **Plausibility** — Some intersection-specific operations genuinely need an intersection. Turning interference, conflicting-stream sight restrictions and bicycle crossing conflicts also occur at driveways and midblock crossings.
- **Antecedent logic** — `I=no` cannot establish absence of a turning path, access point, marked crossing, opposing conflict or downstream influence. A rear-end at a commercial driveway is a direct counterexample.
- **Mechanism mapping readability/common sense** — Excluding all MC-06 is especially damaging because that family explicitly includes two-way left-turn lanes. Blanket treatment of MC-12 also loses applicable crossing geometry.
- **Provenance tier** — Authored boundary with direct contrary guidance. [NCHRP Figure 31](https://www.nationalacademies.org/read/27890/assets/images/himg-118-1.jpg) identifies turning and access treatments for segment rear-end conflicts.
- **False-exclusion risk** — Reinforces complete A1 regions for non-intersection angle and left-turn crashes. Several exclusions duplicate hard positive antecedents, so removing X04 alone will not recover these cases.
- **Concrete fix** — Replace `I=no` as a physical exclusion with `facility_context=intersection/driveway/midblock/corridor`. Add positive access and crossing rules. Retain only genuinely intersection-dependent restrictions.

### X05 — Intersection-related diagnostic boundary

- **Verdict** — clearly-wrong
- **Plausibility** — Vehicles depart roadways at intersections, strike poles and fixed objects, merge on approaches, and encounter discontinuous bicycle lanes through intersection areas.
- **Antecedent logic** — Intersection relationship describes association, not an exclusive physical location or mechanism. A vehicle running off a curved intersection approach into a utility pole directly contradicts the hard boundary.
- **Mechanism mapping readability/common sense** — Blanket suppression of MC-08/09 and MC-11 is inconsistent with ordinary roadside and bicycle diagnosis. [NCHRP Figure 93](https://www.nationalacademies.org/read/27890/assets/images/himg-221-1.jpg) even includes bicycle-lane provision in an intersection scenario.
- **Provenance tier** — Tier A. The source's organization by facility type does not support physically excluding these treatments from intersection areas.
- **False-exclusion risk** — Reinforces deterministic A1 for every intersection-related ROR and fixed-object input. It also suppresses approach lateral and longitudinal mechanisms. These are important structural blind spots.
- **Concrete fix** — Delete the family-wide veto. Preserve approach, intersection interior and departure-leg sublocations. Admit roadside, lane-continuity and bicycle-continuity investigations whenever the reconstructed path warrants them.

### X06 — RRFB standard restriction and exception review

- **Verdict** — reasonable
- **Plausibility** — The governing federal RRFB application provision is real. The correct unit is the particular approach crossed by pedestrians or bicyclists.
- **Antecedent logic** — The pedestrian token is sufficient to open a standards review, never to decide prohibition. Actual approach control, marked crossing, device configuration and exceptions must be verified.
- **Mechanism mapping readability/common sense** — Limiting the restriction to `01.W` is correct. An RRFB and PHB have separate provisions. The roundabout and channelizing-island exceptions are material.
- **Provenance tier** — S4 is substantiated for the core federal restriction in [MUTCD §4L.01, paragraphs 1–4](https://mutcd.fhwa.dot.gov/pdfs/11th_Editionr1/part4r1.pdf#page=94). The jurisdictionally adopted version remains unverified.
- **False-exclusion risk** — X01/X02 can close admission before an exception becomes actionable. The pedestrian-only trigger also bypasses potential bicycle/trail RRFB applications.
- **Concrete fix** — Retain pending-review semantics. Add a verified exception-specific `01.W` pathway, include relevant bicycle/trail crossings, and require the exact applicable standard and approach facts before P.

### X07 — Existing-device and treatment inventory

- **Verdict** — reasonable
- **Plausibility** — Engineering selection requires knowing what already exists, how it operates and whether the proposed treatment would provide a meaningful change.
- **Antecedent logic** — A universal inventory check is appropriate. It cannot establish that a device exists, is absent, works properly or is already equivalent to the proposal.
- **Mechanism mapping readability/common sense** — The distinction between an installation and a repair, upgrade, relocation or operational revision is essential and easily understood.
- **Provenance tier** — G1P credibly supports the process. The detailed inventory protocol is correctly described as authored.
- **False-exclusion risk** — Low as written. A later implementation that converts unknown inventory to exclusion, or existing equipment to automatic duplication, would introduce major false exclusions.
- **Concrete fix** — Keep X07 non-exclusionary. Record `unknown`, `absent`, `present-equivalent`, `present-deficient` and `present-different`. Permit modification and replacement pathways independently.

### X08 — Pedestrian crossing diagnostic boundary

- **Verdict** — questionable
- **Plausibility** — A pedestrian-specific diagnosis normally requires evidence of pedestrian involvement. Several crossing interventions also serve cyclists and other road users.
- **Antecedent logic** — A non-pedestrian crash token does not establish absence of a pedestrian crossing mechanism. A cyclist struck at a multiuse trail crossing or a rear-end caused by stopping for a crossing illustrates the limitation.
- **Mechanism mapping readability/common sense** — Preventing arbitrary pedestrian treatments from unrelated vehicle crashes is sensible. Excluding all MC-01/03 applications from bicycle crossings is overbroad.
- **Provenance tier** — Authored Tier A boundary. [NCHRP Figure 77](https://www.nationalacademies.org/read/27890/assets/images/himg-196-1.jpg) includes crossing interventions in a bicycle-crash scenario. MUTCD §4L.01 explicitly accommodates bicyclist activation.
- **False-exclusion risk** — Shared crossing mechanisms cannot be recovered through explicit bicycle-only input. In the current positive rules this loss is already embedded in the token restrictions.
- **Concrete fix** — Use a shared crossing-conflict eligibility flag with road-user-specific checks. Preserve token traces without allowing a non-pedestrian trace to cancel an independent compatible diagnosis.

## 4. Mechanism families MC-01..MC-12

The following verdicts concern **grouping coherence**, separately from whether a particular positive rule should admit the family.

Keyword examples are illustrative tests of the written grammar. I have not established that these exact strings occur in the evaluated Clearinghouse inventory.

| Family | Grouping verdict | Engineering coherence, mapping hazards and missing coverage |
|---|---|---|
| **MC-01 — Active pedestrian warning/control** | questionable | A recognizable crossing-device category, but warning and controlled stopping are different mechanisms. Keep RRFB and PHB as independent eligibility units. An acronym plus expanded name can fail whole-name matching, and the common wording `rectangular rapid flash beacon` differs from the approved `flashing` form. Missing shared trail/bicycle crossing routes and some other active-warning options. |
| **MC-02 — Pedestrian temporal separation** | reasonable | Strong common objective. LPI gives early entry, exclusive service removes more conflicts, and turn prohibition changes permissions. Retain separate variants. `Lead pedestrian interval` and descriptions specifying the duration or affected approach can fail the grammar. Clearance, detection and accessible service require additional families or variants. |
| **MC-03 — Crossing exposure and visibility** | questionable | Refuge and curb geometry reduce or stage exposure. Lighting and markings improve recognition. The grouping conflates different deficiencies. Generic intersection lighting is excluded even where pedestrian visibility is the purpose. Missing parking setbacks, advance lines, raised crossings, sidewalk continuity and walking-along-roadway treatments. |
| **MC-04 — Control and traffic recognition** | questionable | Signal visibility, STOP visibility and conflicting-stream visibility are separate diagnostic tasks. Variant scoping partly saves the grouping. `Improve sight distance to traffic signal` and `remove parking to improve sight distance` can miss approved phrases. No adequate signalized gap-visibility route. Missing YIELD conspicuity and wider approach-warning options. |
| **MC-05 — Signal approach operations** | questionable | Coordination, detector operation, yellow change, red clearance and adaptive control require different operational evidence. `Retime traffic signals` does not identify progression. Generic retiming can therefore falsely map to `05.C`. Missing separate queues, phase splits, detection failure, and angle-related clearance investigation. |
| **MC-06 — Turning separation, storage and restriction** | questionable | Temporal separation, physical storage and eliminating a movement are materially different strategies. Two-way center lanes are distinct from intersection bays. Protection wording may obscure continued permissive service. **`06.Y` has no positive rule.** Missing positive offset, access management and several alternative turn designs. |
| **MC-07 — Intersection conversion** | questionable | Coherent as an intersection-control evaluation category. Weak as one treatment family admitted by one diagnosis. Roundabouts, AWSC and signals have different design and study requirements. `Traffic signal` alone does not reliably identify a new installation. Direction-specific conversions need source-state matching against the actual site. Missing minor-road control changes and alternative intersection forms. |
| **MC-08 — Edge departure prevention/recovery** | reasonable | A coherent early-departure sequence. Rumble strips, delineation and usable recovery space warrant separate checks. `SafetyEdge` may fail the spaced `safety edge` template. Generic edge-line or curve improvements can be missed. Centerline drift, speed, surface friction and drainage need additional mechanisms. |
| **MC-09 — Roadside object mitigation** | reasonable | A defensible post-departure grouping if the mitigation hierarchy is preserved. A generic guardrail or crash cushion does not identify roadside location, purpose or whether hardware is new. Removing a hazard and introducing shielding are materially different decisions. Missing traversable redesign, barrier repair/upgrading and separate median/crossover protection. |
| **MC-10 — Lateral separation and continuity** | questionable | Lane drift, merge continuity and turning paths involve lateral overlap but have different causes. `Widen travel lane` is context-sensitive and can encourage higher speeds. Generic width changes need careful directional interpretation. The family excludes opposing-direction sideswipes without providing another destination. |
| **MC-11 — Longitudinal bicycle space** | reasonable | The three degrees of longitudinal allocation are intelligible. Marked, buffered and physically separated designs must remain distinct. A substring mapper risks classifying `protected bike lane` as a basic bike lane. The whole-name mapper can miss legitimate facility qualifiers. Missing parking-door, driveway and intersection continuity mechanisms. |
| **MC-12 — Bicycle intersection conflicts** | questionable | Geometry, phase separation and positioning are recognizable but operationally different. `12.M` improperly pools conventional bicycle boxes, two-stage boxes and crossing markings. `12.P` pools partial and exclusive separation. Missing bicycle detection, clearance, approach continuity and shared midblock crossing routes. |

### Missing families and mechanisms that matter most

These are omissions from the executable vocabulary or diagnosis pathways. Their individual empirical impact is unknown.

1. **Speed and speed-environment management.** Excessive approach speed appears across pedestrian, bicycle, departure, angle and rear-end problems. Appropriate treatment selection depends on context. A blanket speed-reduction rule would introduce a new overreach.
2. **Pavement friction, surface condition and drainage.** Wet-weather loss of control and insufficient stopping friction are obvious alternatives to several visual and signal hypotheses. NCHRP Chapter 10 explicitly includes pavement and drainage scenarios.
3. **Opposing-direction departure and median protection.** Centerline encroachment, centerline rumble strips, passing conflicts and crossover prevention have no adequate home. They should remain distinct from roadside guardrail and same-direction white lane markings.
4. **Lighting and nighttime visibility beyond crosswalks.** MC-03's crossing lighting cannot cover relevant roadway-segment, intersection, bicycle or object-recognition problems.
5. **Access management and driveway conflict reduction.** Consolidation, relocation, turn management, median openings and access-point sight distance are strongly underrepresented.
6. **Pedestrian longitudinal space and accessibility.** Sidewalks, usable walking space and continuity are indispensable to a pedestrian diagnosis containing non-crossing crashes.
7. **Crossing-path visibility and turn-lane offset.** Several existing families should reach these mechanisms more reliably, especially at signalized permissive turns.
8. **General signing, marking and route guidance.** There are fragments in MC-04/08/10, but no adequate treatment of approach guidance, unexpected lane assignment, lane drops and many existing-control warnings.
9. **Queue-end detection and warning.** A signal-related rear-end problem can arise upstream of the signal itself, where the queue is the relevant object requiring detection.
10. **Bicycle crossing, parking and detection conflicts.** These span both longitudinal and intersection settings.

These gaps are not an argument for admitting the entire universe of treatments from every crash token. They demonstrate the inadequacy of treating the present 12 families as an exhaustive applicability taxonomy.

## 5. Cross-cutting findings

### 5.1 The schema cannot perform the diagnosis the rules claim to represent

The practical distinction is clear when comparing HYB to the public decision trees.

NCHRP Chapter 10 branches on facility characteristics, crash types and contributing factors, then asks questions that differentiate treatments. HYB largely jumps from crash type and coarse location/control to an already populated treatment family.

| Pattern | What the pattern actually identifies | Important unresolved distinction | Audit assessment |
|---|---|---|---|
| DP-01 | Pedestrian involvement | Crossing, walking along road, backing, transit, turning | Misnamed as an established crossing conflict. |
| DP-02 | Rear-end collision | Queue, braking, turn interference, following behavior, friction | A reasonable root category with an incomplete mechanism set. |
| DP-03 | Angle or left-turn label | Priority violation, opposing movement, gap, phase, access, sight | Related categories, but the grouped diagnosis loses important cross-token equivalence. |
| DP-04 | Departure or object contact | Departure side, trajectory, object position, protective function | Useful event-sequence distinction, invalid intersection boundary and RC escalation. |
| DP-05 | Lateral contact | Same/opposite direction, lane change, turn, passing, parking | Direction is more informative than the chosen primary location split. |
| DP-06 | Bicycle involvement | Overtaking, turning, crossing, wrong-way, driveway, dooring | The location split is an inadequate proxy for the bicycle conflict. |

The hard limit of three atomic conditions compounds the problem. A three-condition rule is not inherently poor. The deficiency is that the available conditions omit most of the discriminating variables.

Consider three cases producing the same executable inputs.

| HYB input | Real situation A | Real situation B | Consequence |
|---|---|---|---|
| Rear-end, intersection, signal | Abrupt braking because a signal is obscured | A distracted driver strikes a visible, standing queue | Same recognition, timing and storage menu despite different causes. |
| Bicycle, non-intersection, none-ish | Motorist overtakes too closely | Driver crosses a bicycle path while exiting a driveway | Same longitudinal facility menu, with crossing mechanisms blocked. |
| Fixed object, non-intersection, none-ish | Vehicle strikes an unshielded roadside pole | Vehicle strikes a functioning median barrier | Same exceptional roadside RC despite distinct treatment purposes. |
| Pedestrian, non-intersection, none-ish | Pedestrian cannot find a gap at a multilane crossing | Pedestrian walks along a road without a sidewalk | Same crossing treatment families despite incompatible exposure paths. |
| Sideswipe, non-intersection, none-ish | Conflicting vehicles merge in adjacent lanes | Opposing vehicles encroach across a centerline | Same white-line, width and merge menu despite opposite mechanisms. |

This is an information limitation. No refinement of keyword matching can distinguish these cases when the underlying observations are identical.

The absence of severity from L1 is less objectionable than the absence of movements and contributing factors. Severity alone cannot identify a suitable countermeasure. Nevertheless, impact consequences, operating speed and vulnerable-user exposure are highly relevant to engineering prioritization and to evaluating barrier and intersection alternatives.

### 5.2 PA-default honesty and its operational limitation

The draft is correct to deny that PA means installation approval. A preliminary list may contain speculative hypotheses.

The difficulty is that **PA admissions determine which treatment records enter the restricted ranking universe**. A rule may be described as exploratory while still having consequential exclusionary effects on everything outside its family.

Three different propositions need separate representations.

| Proposition | Information required | Appropriate output |
|---|---|---|
| Could this mechanism be relevant? | Broad crash context, plausible physical relation | Investigation hypothesis |
| Is this treatment variant a credible candidate for this site? | Relevant movement, existing conditions and mechanism-specific findings | PA or conditional II candidate |
| Should this treatment be installed? | Engineering study, standards, feasibility, evidence and trade-offs | Outside L1 authority |

The current design frequently answers the first question and behaves as though it had answered the second when constructing the treatment universe.

That is the principal conceptual failure of the gate.

### 5.3 Strength semantics and unknown handling

The equality-based three-valued logic is generally coherent. The epistemic interpretation is incomplete.

An unknown coded field creates II. An equally consequential missing fact outside the schema does not.

For example:

- R03 has no unresolved executable antecedent, even when pedestrian crossing involvement is entirely unknown.
- R06 can fully match while the existence of a neighboring signal suitable for coordination is unknown.
- R19 can produce RC while the location and function of the struck object are unknown.
- R24 can fully match with `C=stop` and admit an ordinary signal-specific bicycle box through `12.M`.

This creates **different treatment of uncertainty according to where the designer placed a variable**, rather than according to its decision relevance.

The off-schema checklists are useful instructions to a subsequent human. They do not prevent a speculative treatment from surviving the executable gate.

Recommended semantics:

- `II` when a necessary mechanism or compatibility fact is unresolved, including explicit off-schema gates.
- `PA` when the mechanism has affirmative support and the candidate is compatible with known facts.
- `RC` removed from this version. Reinstate only after a defensible, externally reviewed distinction has been demonstrated.
- `P` reserved for an established governing prohibition with all necessary facts and exceptions resolved.

A crucial implementation requirement is that II candidates remain recoverable for review. Downgrading large portions of the system to II and silently discarding them would worsen the central false-exclusion problem.

### 5.4 Exclusion typing is conceptually useful but operationally misleading

The three categories should have distinct effects.

| Type | Defensible effect | Failure mode to prevent |
|---|---|---|
| `prohibited-by-standard` | Remove the exact incompatible candidate within the verified jurisdiction and configuration. | Converting broad control categories or incomplete information into a legal prohibition. |
| `mechanism-inapplicable` | Remove a candidate only when the necessary physical or operational mechanism is actually absent. | Treating a branch absent from the pilot as physically impossible. |
| `already-present-device unknown` | Add a verification requirement. | Automatically suppress installations, repairs, replacements or operational modifications. |

HYB needs a fourth explicit concept, **outside modeled scope**. This accurately describes much of X04/X05/X08 and parts of X01.

There is a substantial practical difference between these statements:

- The mechanism has been investigated and found inapplicable.
- The pilot does not implement a rule for investigating this mechanism in the present context.

The second cannot support safe exclusion.

### 5.5 Standards audit, particularly X06

The inspected federal [MUTCD 11th Edition with Revision 1](https://mutcd.fhwa.dot.gov/kno_11th_Editionr1.htm) is dated December 2025. The relevant state adoption and supplements were not supplied.

The draft's central treatment of RRFB restrictions is substantially correct under the federal text inspected.

- [§4L.01](https://mutcd.fhwa.dot.gov/pdfs/11th_Editionr1/part4r1.pdf#page=94) restricts RRFB use to warning-beacon functionality, specified crossing signs and marked-crosswalk applications.
- The control restriction addresses the approach being crossed, including YIELD, STOP, signal and PHB operation, with exceptions involving roundabout approaches/departures and qualifying island-separated free-flow turn lanes.
- Those exceptions do not waive other device requirements.
- The provision also recognizes bicycle activation and trail warning applications.
- [§4J.01](https://mutcd.fhwa.dot.gov/pdfs/11th_Editionr1/part4r1.pdf#page=85) separately addresses PHB application and marked-crosswalk requirements, with engineering considerations involving gaps, speeds, volumes and pedestrian conditions.

X06 appropriately acknowledges that its current schema cannot emit a final P. **There is therefore no executable standards prohibition established by `T/I/C` alone in this draft.**

The system still lacks a usable positive route following some verified exceptions. Merely retaining an exception in a checklist does not restore an excluded candidate.

For intersection conversion, [MUTCD §2B.12](https://mutcd.fhwa.dot.gov/pdfs/11th_Editionr1/Chapter2br1.pdf#page=14) describes engineering-study considerations for AWSC. [§4C.01](https://mutcd.fhwa.dot.gov/pdfs/11th_Editionr1/part4r1.pdf#page=9) addresses signal justification and engineering study. Satisfaction of a signal warrant does not automatically require installation. Conversely, the federal discussion allows carefully documented engineering justification in circumstances where no warrant is met. Encoding either a blanket installation rule or an unqualified blanket prohibition would be inaccurate.

### 5.6 Mutual exclusivity is overstated

Several declared conflict groups are mutually exclusive **assignments of an input field**. That does not make their underlying safety mechanisms mutually exclusive.

- **CG-01** — Existing signal operation and an ordinary uncontrolled crossing are different configurations for the same precisely indexed crossing. Adjacent crossings or separate channelized movements can have different controls.
- **CG-02** — Signal and STOP recognition are reasonable alternative explanations for an unknown governing control. Queue and visibility problems can coexist.
- **CG-03** — Signal visibility and conflicting-stream visibility can coexist at a signalized intersection. X01's narrow scope artificially separates them.
- **CG-04** — Protected service and sight-distance improvement may address the same permissive turning conflict. They are not necessarily competing physical diagnoses.
- **CG-05** — An approach merge and ambiguous intersection path can contribute to one sideswipe sequence.
- **CG-06** — A discontinuous bicycle facility and a turning conflict can jointly cause the same bicycle collision.

The most problematic groups are CG-05 and CG-06. They promote an uncertain administrative location label into an exclusive explanation of vehicle trajectories.

A2 remains a defensible reason to withhold a confident treatment decision where missing information changes materially incompatible options. It should not imply that one coexisting investigation must be discarded.

### 5.7 Independent logical enumeration

I independently extracted the 24 positive antecedents and permitted variant lists and enumerated the single-token `T/I/C` grid. The following schema-level counts reproduce the draft.

| Logical disposition | Assignments |
|---|---:|
| At least one matched admission | 52 |
| Conditional admissions only | 27 |
| A1 with no admissible rule | 17 |
| **Total** | **96** |
| A2 assignments overlapping the above | 17 |

There are **13 A1 assignments among 48 fully known `T/I/C` combinations**, or 27.1% of that unweighted logical grid. The other four A1 assignments involve unknown control. This is a structural coverage result, not an empirical estimate of real-world prevalence.

The A1 regions are exactly:

| Crash token | `I` | `C` | Assignments |
|---|---|---|---:|
| Rear-end | No | None-ish | 1 |
| Angle | No | Any | 4 |
| Left turn | No | Any | 4 |
| ROR | Yes | Any | 4 |
| Fixed object | Yes | Any | 4 |
| **Total** | | | **17** |

Sixteen of those seventeen assignments arise from the intersection boundary on four crash tokens. They remain unreachable regardless of traffic control.

**This matters more than the nominal number of rules.** The system deliberately leaves substantial classes of ordinary physical conflicts outside the entire mechanism universe.

The grid also counts R03 as successful coverage for every pedestrian assignment and R20/R21 or R22/R24 as successful coverage for every known-location sideswipe or bicycle assignment. The counterexamples above demonstrate why such reachability overstates meaningful applicability.

### 5.8 Internal contradictions and implementation risks

#### Finding A — A declared variant is unreachable

Section 7.3 states that every Section 2 variant occurs in at least one positive admission.

I independently counted **40 defined operational variants and 39 distinct variants in the positive-rule admission lists**.

`06.Y`, general right-turn restriction, is never admitted.

Its approved mapping includes general right-turn prohibition and right-turn-on-red prohibition. R07 admits `06.L/06.R`, R12 admits `06.P`, and R13 admits `06.L/06.X`. No other rule supplies `06.Y`.

This is a concrete dead-variant defect. `02.T` does not repair it because that variant is restricted to pedestrian-service-specific turn control.

#### Finding B — The reported frozen artifact has an unresolved draft status

The supplied `rules-blind-draft.md` states that it is not frozen, has pending approval, and requires source and human disposition before hashing or execution.

The preregistration amendment and results describe it as frozen for the experiment.

I independently computed the file's SHA-256 digest. It matches the reported value:

`1a04a9c593f5cadab85596bc6e9fb9f4145544e5e0d23de7cddca6773f4a50fd`

That establishes file identity against the reported digest. It does not establish that the specified engineering freeze procedure occurred, when the hash was first recorded, or that the implementation faithfully reproduced the file.

The accurate description is **experimentally fixed draft with unresolved engineering and provenance review**.

#### Finding C — The mapping specification and preregistered implementation description differ materially

Section 8 describes whole-name matching, explicit prefixes, restricted qualifiers, competing-variant rejection, negative scopes, direction-sensitive conversions and compound safeguards.

The preregistration amendment describes normalized substring matching using Section 2 phrases, with variant-level handling where specified.

These are potentially different algorithms.

Examples for mandatory regression testing:

| Illustrative treatment name | Written-grammar concern | Substring implementation risk |
|---|---|---|
| `Install protected bike lanes` | Should resolve specifically to `11.P`. | Embedded `bike lane` may incorrectly activate `11.M`. |
| `Remove existing traffic signal` | Must not map to new conventional signalization. | Embedded `traffic signal` can falsely trigger conversion without direction safeguards. |
| `Install RRFB at a school crossing` | Unapproved location qualification may cause rejection. | RRFB phrase alone may pass without necessary compatibility checks. |
| `Convert protected-only phasing to permissive phasing` | Reversed treatment direction must be rejected. | A protected-phase substring can misrepresent the intervention. |
| `Install signal backplates and improve intersection lighting` | Compound treatment should be exposed as such. | One familiar phrase can cause incomplete, misleading assignment. |
| `Install a rectangular rapid-flashing beacon (RRFB)` | Expanded name plus acronym can fail exact whole-name handling. | Substring matching may accept it, producing different coverage. |

The actual executed behavior is **unverified** because `run_hyb.py`, the treatment inventory and output traces are absent from the audited files. The measured 33.3% mapping coverage cannot automatically be attributed to the complete Section 8 grammar.

#### Finding D — Directional treatment descriptions need query-level source-state checks

The written mapper identifies explicit conversions, including stop-controlled and signalized intersection conversions to roundabouts.

The admission gate primarily checks family and variant. Two different source states can both map to `07.R`.

An already signalized intersection should not inherit a treatment record specifically representing conversion from STOP control merely because both targets are roundabouts. The same problem affects protected turn conversions and other existing-state-sensitive treatments.

The code must bind the record's source state to the query's actual or conditional existing state. The supplied specification does not clearly establish that final join.

#### Finding E — A2 differs between the protocol summary and the detailed rules

The preregistration describes traffic control as the distinguishing unknown for A2.

The rule file also introduces intersection-status uncertainty as an A2 trigger for sideswipe and bicycle diagnoses. These account for eight of the 17 logical A2 assignments.

This is a material specification distinction. The actual executed A2 definition should be identified and reconciled with the preregistration.

#### Finding F — Many exclusions restate positive-rule boundaries

For example, R17–R19 already require `I=no`, R20 already requires `I=no`, and R22 already requires `I=no`. X05 repeats the opposing location condition.

Similarly, X04 and X08 largely reinforce restrictions already encoded into the positive rules.

Therefore, the experiment's false exclusions must not all be attributed to the eight X rules. Many losses result from **failure to generate an eligible positive candidate in the first place**.

Removing an X rule without rewriting the positive antecedents can yield no recovery improvement whatsoever.

#### Finding G — Broad variant admissions conflict with the declared variant principle

The draft says that diagnostic support for only a subset must not implicitly admit every variant.

R03 opens every MC-03 variant. R06 opens every MC-05 variant. R11/R16 open all MC-07 alternatives subject to coarse exclusions. R18/R19 open every MC-09 variant. R22 opens every MC-11 variant.

The system formally lists the variants. That does not supply the missing diagnostic support for them.

### 5.9 What the measured results establish

The primary findings from `RESULTS.md` and the amended preregistration are unambiguous.

| Measure | Reported result | Independent interpretation |
|---|---:|---|
| Catastrophic false exclusion | 346/1,200 = **28.8%** | The applicability gate frequently eliminates the target class and leaves no admitted tier-1 alternative under the experiment's definition. |
| One-sided catastrophic upper bound | **31.0%** | Far above the preregistered requirement of less than 1%. |
| Plain false exclusion | 864/1,200 = **72.0%** | Most recovery anchors lose their target class under the reported definition. |
| Treatment mapping coverage | **33.3% of 1,290** | Roughly two-thirds of the inventory cannot enter through the evaluated mapping. |
| REF top-five unmapped | **55–58%** | Mapping failure affects records actually surfaced by the reference selector, beyond an irrelevant inventory tail. |
| REF candidate-order attrition | **Approximately 89–91%** | The combination of mapping and admission restrictions is extremely selective. |
| Recovery Hit@5 | HYB **0.1275**, REF **0.1558** | HYB is 2.83 percentage points lower, with the reported interval extending beyond the non-inferiority margin. |
| Answer coverage, hard/recovery | HYB **31.7%/36.2%**, REF **85.7%/92.0%** | HYB sharply reduces its exposure to answering difficult queries. |
| Recovery A1/A2/A3 | **32.8%/1.8%/28.6%** | Non-firing and thin evidence are both substantial. Declared conflict abstention is comparatively small. |
| Hard false accepts | HYB **0/235**, REF **31/235** | A useful observed reduction, coupled to sharply lower answer coverage. No general safety certification follows. |

Of 864 plain exclusions, 346 meet the stricter catastrophic definition, approximately 40.0% of the plain exclusions. The remaining 518 fail at least one additional catastrophic criterion. The supplied summaries do not establish that all 518 retained a satisfactory alternative, because the catastrophic definition also conditions on anchor applicability.

**Catastrophic is a technical endpoint.** It refers to a synthetic recovery query for which a REF-applicable tier-1 anchor loses its class and no admitted tier-1 alternative survives. It is not a measured injury rate, fatality risk, or finding that a professional engineer would make an unsafe decision in 28.8% of cases.

### 5.10 Is the catastrophic failure mainly rules, mapping or schema?

**My assessment is that the experiment establishes a joint coverage failure. It does not identify the dominant causal contribution to the 346 catastrophic cases.**

There are strong reasons to suspect all three layers.

1. **Mapping and taxonomy are major demonstrated bottlenecks.** Two-thirds of the treatment inventory is unmapped, and over half of the reference top-five records are unmapped. These are direct barriers even for a perfectly diagnosed query.
2. **Rules have substantial structural gaps independently of mapping.** Recovery A1 is 32.8%, approximately 394 queries. The logical grid exposes ordinary, known-input configurations with no positive mechanism route.
3. **The schema causes both overbreadth and undercoverage.** It cannot distinguish conflicting trajectories, control arrangements and existing conditions. Restricting a candidate to a single token and facility category necessarily loses some equivalent applications.
4. **The closed-gate architecture amplifies all three deficiencies.** Any missed mapping, absent positive edge or coarse exclusion can permanently remove an otherwise eligible treatment from L2.

The recovery A1 count is particularly instructive. Approximately 394 recovery queries had no firing mechanism, which exceeds the 346 catastrophic cases. This is compatible with the stated catastrophic definition if some A1 anchors were not tier-1 applicable, or if the operational classifications differ. The denominators and trace-level cross-tabulation must be checked. It is not evidence that mapping accounts for a specific fraction of catastrophic failures.

Conversely, even if every A1 query were counted among the 864 plain false exclusions, approximately **470 plain exclusions must still occur outside A1**. This is evidence of substantial additional loss through mapping, variant restrictions, limited admitted classes or other subsequent gate behavior.

The necessary diagnostic analysis is a query-level decomposition.

| Required analysis | Question answered |
|---|---|
| Anchor eligibility × A1/A2/A3 × catastrophic | Which abstentions actually eliminate a tier-1 recovery opportunity? |
| Anchor mapping state × anchor class admission | Was the treatment representable before a rule decision? |
| Mapped family × admitted variant × source-state compatibility | Was a represented candidate lost through overly coarse or overly narrow variant logic? |
| Missing mechanism family × unmatched keyword × compound rejection | Is the mapping failure lexical, taxonomic or genuinely ambiguous? |
| Counterfactual audited mapping with existing rules | How much recovery improves through taxonomy repair alone. |
| Counterfactual engineer-adjudicated mechanism admission with existing mapping | How much recovery improves through rule repair alone. |
| Both repairs together, followed by enriched schema | Whether the losses interact and what residual limitation is attributable to missing diagnostic information. |

These comparisons should use identical recovery queries and REF eligibility definitions, with paired uncertainty estimates. Since multiple failures can affect one query, report overlaps and counterfactual gains rather than relying solely on a single sequential attribution order.

**I would qualify the claim in `RESULTS.md` that the failure occurs mostly through coverage/mapping gaps.** The broad interpretation of coverage failure is well supported. The narrower proposition that keyword mapping is the main cause of catastrophic exclusion remains unproved.

### 5.11 Additional experimental interpretation limits

- Zero clean-scope violations inherited from a shared tier filter cannot validate the separate mechanism logic.
- A verifier reproducing the same authored rule boundaries can prove compliance with an incorrect rule.
- Zero misses in 300 mutations demonstrates performance against the chosen mutation suite. It does not test omitted families, false physical assumptions or source validity unless those defects are explicitly represented.
- The reported false-accept reduction must be interpreted alongside the fall in answer coverage. The summary does not establish matched-coverage superiority under noise.
- The reported 100-rule expansion and 150–300 person-hour estimate are planning hypotheses. Neither the required rule count nor engineering effort is established by this experiment.
- The claimed historical change in the FHWA Proven Safety Countermeasures inventory requires separate dated archival verification. I have not established that historical change. Its reported membership changes do not determine treatment applicability.

The evidence supports a negative result for **this particular structured-input pilot**. It cannot establish that rule-based safety diagnosis generally fails or that an engineer-developed implementation of the actual public decision trees would produce the same outcome.

## 6. Clearly-wrong list and top fixes (priority order)

### 6.1 Rules that must not go to an expert as defensible operational rules in their present form

1. **X05 — Intersection-related exclusion.** It categorically closes roadway-departure, roadside and longitudinal bicycle mechanisms that physically occur at intersections. Its paired positive predicates create complete A1 regions for intersection-related ROR and fixed-object crashes.
2. **X04 — Non-intersection exclusion.** It removes access-point turn treatments and midblock crossing mechanisms, including a family containing two-way left-turn lanes. Public NCHRP decision trees provide direct counterexamples.
3. **R03 — Every pedestrian token admits crossing interventions.** It substitutes pedestrian involvement for crossing involvement. Because it never encounters executable uncertainty, it can hide major pedestrian blind spots while reporting successful admission.
4. **R24 — Control-independent bicycle-box admission.** A known STOP or nonsignalized approach can receive an ordinary bicycle-box record designed around a red signal phase. The combined marking variant defeats the stated control compatibility principle.
5. **R19 — Unsupported unique RC.** A fixed-object record does not prove the presence of an inappropriate roadside hazard. The strongest positive label is attached to a family whose defining spatial and functional assumptions remain unknown.

These five findings do not imply that all treatment concepts contained in the rules are invalid. They identify failures in the actual relationship between the antecedent, asserted scope, strength and permitted variants.

**Highest-priority questionable rules for engineer challenge** — R01, R06, R07, R11, R16, R20 and R22. The treatment concepts are familiar. The conditions selecting them are materially weaker than a defensible treatment-specific diagnosis.

### 6.2 Ten prioritized fixes

Priority reflects expected improvement in false-exclusion exposure and professional credibility. The order is an engineering judgment, without a measured per-fix effect estimate.

| Priority | Fix | Expected benefit | Effort |
|---:|---|---|---|
| 1 | **Stop using unrepresented mechanisms as automatic negative eligibility decisions.** Preserve an independent REF candidate route with explicit `unmodeled` or `unmapped` status for engineering review. | Immediately prevents incomplete knowledge from being mistaken for evidence of inapplicability. Changes the experimental architecture and requires separate evaluation. | Architecture edit and rerun |
| 2 | **Audit and rebuild the treatment crosswalk.** Adjudicate all 1,290 names where feasible, prioritizing the unmapped REF top-five records. Distinguish lexical mismatch, compound treatment, absent family and true ambiguity. | Directly addresses the largest measured record-level coverage defect. | New mapping work, independent reviewers and engineer adjudication |
| 3 | **Rewrite X04/X05 and their corresponding positive predicates.** Add access-point turning, intersection-area departure, approach and crossing routes. | Targets 16 of 17 unweighted A1 assignments and eliminates several physically indefensible hard boundaries. Empirical gain unknown. | Rule edits plus facility-context data |
| 4 | **Collect actual conflict geometry and movement.** Add crossing involvement, relative direction, turning involvement, departure path, approach control and existing-device state. | Improves discrimination across nearly all 24 rules. Reduces both false admission and false exclusion. | New data and schema revision |
| 5 | **Expand missing mechanism coverage.** Start with speed, friction/drainage, opposing encroachment, access management, general lighting, sidewalk continuity and queue detection. | Addresses conspicuous gaps supported by established diagnostic practice and public decision trees. | Engineering design and taxonomy expansion |
| 6 | **Make treatment compatibility executable.** Split `12.M`, `12.P`, `05.Y`, protected phasing, center turn lanes, and roadside shielding. Bind conversion source states to the actual site. Repair dead `06.Y`. | Removes concrete incompatibilities and variant-level losses hidden by family admissions. | Mapping and rule edits, targeted engineering checks |
| 7 | **Rebuild the pedestrian and bicycle branches.** Separate crossing, longitudinal movement, driveway, parking, turning, direction, signal detection and shared trail contexts. | Repairs R01–R03, R22–R24 and X08 without forcing unrelated alternatives. | New movement data and specialist review |
| 8 | **Replace automatic conversion and hardware menus with conditional studies.** Apply distinct signal, AWSC, roundabout, barrier and phase-operation gates. Remove R19's RC. | Major improvement in expert credibility and reduction of misleading treatment exposure. Some candidates should remain visible at II. | Rule edits plus engineer-only determinations |
| 9 | **Create a verified source register at branch and variant level.** For each edge record actual question, facility, contributing factor, eligible treatment, exceptions, and differences introduced by HYB. | Establishes reproducible provenance and exposes lost source preconditions. | Transportation engineer and standards specialist |
| 10 | **Reconcile and test the executed artifact.** Resolve substring versus whole-name matching, A2 definitions and version/freeze status. Add counterfactual loss attribution, known-incompatibility tests and fresh held-out evaluation. | Makes performance claims interpretable and prevents code/specification divergence from being mistaken for a mechanism result. | Implementation, additional evaluation and independent audit |

Priority 1 is a proposed successor architecture. It materially changes the meaning of the hard-gate comparison and must not be substituted retroactively into the preregistered result.

The existing blind version should remain preserved. All subsequent repairs are outcome-informed revisions.

## 7. Preparation for transportation-expert review

### 7.1 What to show the expert

Provide a compact but complete review packet containing:

1. **The design declaration.** Identify the rule author, blind-drafting procedure, schema budget, original source whitelist, absent engineering validation and experimentally fixed draft status.
2. **The executable rules.** Include the 32-row table, detailed underlying rules, complete variant set and hard exclusion boundaries. Show the actual code implementing them if available.
3. **A source concordance.** Place selected HYB rules beside the actual public diagnostic questions and treatment branches. Start with NCHRP Figures 31, 35, 78, 82, 87, 91, 92, 93, 94 and 95.
4. **The counterexample pairs.** Give the engineer cases with identical `T/I/C` inputs and different actual conflict mechanisms. Ask for independent candidate generation before revealing the HYB answer.
5. **The complete mapping inventory.** Include original names, mapped and unmapped dispositions, operational variants, exclusion reasons and competing interpretations. Clearly identify any substring implementation.
6. **The measured failures.** Present all 346 catastrophic and 864 plain exclusions with their definitions and query-level traces. Stratify by token, location, control, mapping status, anchor eligibility, surviving alternatives and abstention reason.
7. **The design trade-off.** Show REF performance alongside HYB coverage, false acceptance, Hit@5, strict recall and noise results. Expose the shared-filter limitations.
8. **The review record.** Ask for separate judgments on the physical mechanism, minimum diagnostic conditions, treatment eligibility, scope exclusions, implementation fidelity and actual standards authority.

For independent assessment, the expert should first see enough case information to form a diagnosis without the LLM's suggested treatment menu. Otherwise the candidate list itself can anchor the review.

### 7.2 Claims to withdraw or qualify before presentation

| Proposed claim | Defensible replacement |
|---|---|
| SHA open-design expert system | Self-designed experimental rule base, with no established SHA authorship or approval. |
| CMF decision-tree implementation | Locally authored mechanism screen mapped to Clearinghouse treatment names. |
| Guideline-backed rules | Provisional hypotheses inspired by named sources, with selected narrower public analogues and incomplete source verification. |
| 20 verified guidance edges | Twenty provisional source attributions and four author-inferred edges at experimental freeze. |
| Engineer-approved frozen knowledge base | Hash-identified experimental draft with unresolved engineering freeze requirements. |
| Every variant is reachable | All 12 families are reachable, but `06.Y` is absent from the positive-rule admission lists. |
| Standards-compliant gate | A limited RRFB authority-review protocol, with additional standards and jurisdictional checks outstanding. |
| Mechanism-inapplicable | Outside the modeled branch unless actual physical incompatibility has been established. |
| Zero false accepts proves safety | Zero observed false accepts in the reported samples, coupled with substantial abstention and restricted coverage. |
| Mapping caused most catastrophic exclusions | Mapping and rule coverage are major suspected contributors. Their individual and joint causal contributions remain unmeasured. |
| Rules are unsafe in general | This pilot failed the specified diagnostic recovery and false-exclusion objectives. |
| Roughly 100 rules will solve the problem | Additional coverage, observations, mapping and engineering verification are needed. Required scale has not been established. |

### 7.3 The ten sharpest questions for the transportation expert

1. **R01/R03/X06/X08 — Crossing eligibility.** Given a pedestrian or bicycle token and a broad control category, what minimum facts are necessary before an RRFB, PHB, refuge, crossing marking or crossing lighting becomes a defensible candidate? Which findings are legal prerequisites, and which are screening considerations?
2. **R02/R23/R24 — Conflict separation.** What movement and permission information distinguishes an LPI, exclusive pedestrian service, bicycle phase, protected intersection, ordinary bicycle box and two-stage turn box? Which known control states make each treatment inapplicable?
3. **R04/R05/R08/R09 — Recognition diagnosis.** Would you open a visibility investigation from the existing crash and control labels alone? What observed stopping, compliance, glare, approach or obstruction evidence would justify a specific hardware candidate?
4. **R06/R07 — Rear-end branching.** How would you distinguish queue-end impact, oversaturation, turn blockage, late braking, insufficient friction and dilemma-zone uncertainty? Which of these require separate treatment families before the screen can be credible?
5. **R11/R16/X01 — Intersection conversion.** What evidence is necessary to put a roundabout, AWSC or conventional signal on a serious candidate list? Which existing-form, traffic-balance, warrant and conflict-pattern facts must be known first?
6. **R12–R15/X01 — Left-turn diagnosis.** Which cases require protected-only operation, partial protection, positive turn-lane offset, sight-distance improvement, storage or restriction? Should signalized permissive turns explicitly retain the sight-distance route?
7. **R17–R19/X05 — Departure and object impact.** Does a fixed-object crash ever justify unique RC status without knowing the object's position and function? What specific facts distinguish a removable hazard, a protective barrier, a median crossover problem and a pavement-edge failure?
8. **R20/R21/X04/X05 — Sideswipe direction.** Is intersection relationship a defensible primary branch before relative travel direction and lane-change intent? Which treatments should remain possible for an approach sideswipe, opposing encroachment or forced merge?
9. **R22–R24/X08 — Bicycle continuity.** Can a single bicycle crash reasonably require both longitudinal separation and an intersection or driveway solution? How should a shared-use crossing, dooring conflict or opposite-direction bicycle movement be represented?
10. **All rules, especially X04/X05/X07 and MC-06 — Exclusion burden.** Which candidates would you affirmatively remove given only `T/I/C`? Which should remain uncertain, and which would be omitted solely because the prototype lacks vocabulary? Please independently test examples of the 346 catastrophic exclusions and the unreachable `06.Y` variant.

### 7.4 What evidence would change these verdicts

| Finding under challenge | Evidence that could change my verdict |
|---|---|
| R03 unconditional crossing coverage | A verified data dictionary proving the pedestrian token exclusively denotes a relevant crossing conflict, together with meaningful eligibility distinctions among the four variants. |
| R04/R05 weak recognition inference | An approach-specific source branch, additional observed recognition indicators, or independent engineering agreement that the broad prompt is an appropriate investigation with no misleading hardware implication. |
| R06/R07 operational overreach | Validated timing, queue, turning and storage fields that activate distinct treatment branches, with source-aligned conditions. |
| R11/R16 conversion overreach | Documented evidence that inputs represent an already diagnosed recurring intersection-control problem, followed by actual existing-form and study checks. |
| R19 unsupported RC | Verified object classification and impact-path data showing that the token reliably identifies a relevant roadside hazard, combined with an independently justified strength distinction. |
| R20/R21 direction blindness | Reliable same/opposite direction, lane-change intention and conflict-location information, plus an appropriate opposing-direction branch. |
| R22–R24 bicycle overreach | Movement-specific bicycle crash coding, separate facility and operational variants, and demonstrated enforcement of control compatibility. |
| X04/X05 categorical exclusions | An independently validated, unusually restrictive source-data definition that excludes the identified counterexamples, or explicit parallel rules recovering legitimate approach and access applications. Ordinary intersection-related coding would not suffice. |
| X06 standards review | Adopted jurisdictional text, exact approach and device facts, exception verification and logged disposition. Different adopted provisions could change the applicable restriction. |
| Mapping and causal attribution | Independent dual coding of treatment records, implementation conformance tests, per-query loss decomposition and counterfactual paired reruns. |

An engineer disagreeing with an individual verdict should identify the physical conflict, minimum information, applicable source branch and treatment action that justify the alternative. A source recognizing the treatment in some circumstances is insufficient evidence for the current executable predicate.

### 7.5 Plain-language summary for Bo

HYB is a self-designed LLM-authored prototype. It has no demonstrated SHA provenance, and it does not reproduce CMF Clearinghouse decision trees. Real public decision trees exist, especially in NCHRP Research Report 1111, but they ask considerably more diagnostic questions. The strongest HYB rules investigate signal or STOP visibility after angle crashes, sight distance during left turns, protected left-turn operation, and roadway-edge recovery after departures. The most embarrassing defects are treating every pedestrian crash as a crossing problem, excluding roadside hazards whenever a crash is intersection-related, losing ordinary driveway turning treatments, assigning special confidence to unidentified fixed objects, and allowing signal-specific bicycle boxes at nonsignalized locations. In the synthetic recovery experiment, HYB excluded an applicable target and left no admitted tier-1 alternative in **346 of 1,200 cases, or 28.8%**, against a preregistered upper-bound requirement below 1%. That is a serious failure of this particular exclusion design. Its causes include major mapping and rule-coverage gaps, with their respective contributions still unresolved. The result belongs in the research as a negative experiment, with a transportation engineer's independent review required before any operational safety claim.