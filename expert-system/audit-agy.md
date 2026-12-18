# HYB expert rules — independent LLM audit (agy, 5090)

- **Auditor:** Antigravity CLI `agy` on external agent host, model `gemini-4-neon-xhigh`, `--effort xhigh`, print mode, 2026-12-17 ~21:38-21:49 EST
- **Inputs transferred to 5090 `~/hyb-audit-20261217/`:** `rules-blind-draft.md` (v0.2, 1920 lines), `RESULTS.md`, `PREREGISTRATION.md`; prompt instructed audit of every R01-R24 + X01-X08, MC-01..12, DP-01..06, provenance, false-exclusion risk, concrete fixes
- **Verification by parent subagent:** detailed verdict entries present for all 32 rules; counts R: 5 reasonable / 15 questionable / 4 clearly-wrong = 24; X: 3 / 2 / 3 = 8; total 8 / 17 / 7 = 32. MC grouping: 2 reasonable / 8 questionable / 2 clearly-wrong = 12.
- **Disclaimer:** LLM audit only, NOT engineer validation, NOT source verification. Rules/paper/repo not edited.

---

# Independent Pre-Review Audit of HYB L1 Expert-System Rules (`v0.2-blind-draft`)

- **Auditor / Model Note:** Independent LLM Auditor — Gemini (Pre-review screening only; `[Assigned Transportation-Safety Engineer Reviewer / Affiliation Placeholder]`)
- **Audit Date:** 2026-12-17
- **Audited Artifacts:** [rules-blind-draft.md](rules-blind-draft.md), [RESULTS.md](RESULTS.md), [PREREGISTRATION.md](PREREGISTRATION.md)
- **Scope Disclaimer:** **This LLM audit is NOT engineering validation, regulatory review, or source verification.** The auditor did not open or verify the cited primary manuals (MUTCD, NCHRP Research Report 1111, HSM, PEDSAFE, BIKESAFE, FHWA STEP). All statutory, warrant, and section-level references require verification by a licensed traffic/transportation-safety engineer against the governing jurisdiction's adopted manuals before any operational or publication claim.

---

## Section 1: Provenance Verdict & Results Context

### 1.1 Origin: SHA Open Design Rules vs. Self-Designed LLM Draft
These are **NOT** Maryland SHA (or any State Highway Administration / state DOT) open design rules. There is zero mention of SHA anywhere in the three files. They are **self-designed, LLM-authored blind-draft rules**:
- **Author:** Drafted by an external LLM agent in two blind rounds — `"Drafted externally on the 5090 by Codex CLI (gpt-6.3-astra, xhigh, read-only sandbox), two blind rounds: v0.1 (12 singleton classes, 16 rules) revised to this v0.2 after mechanism-coverage feedback only"` ([rules-blind-draft.md](rules-blind-draft.md); see also [RESULTS.md](RESULTS.mdL5)).
- **Blindness scope:** Blind to empirical evaluation artifacts — `"No other files, datasets, test queries, per-query results, outcome data, Clearinghouse counts or treatment-frequency information were consulted"` ([rules-blind-draft.md](rules-blind-draft.md)). Round 2 (`v0.2`) saw only `v0.1` and qualitative feedback naming missing guideline mechanism families.
- **Supplied source whitelist** ([rules-blind-draft.md](rules-blind-draft.mdL532), [Section 9.1](rules-blind-draft.mdL1729)):
  - `S4` (Tier S): MUTCD Part 4 (signals/beacons, specifically RRFB restrictions)
  - `G1D` (Tier G1): NCHRP Research Report 1111 (2024), Chapter 10 (diagnosis-to-countermeasure decision-tree form)
  - `G1P` (Tier G1): HSM Part B, Chapters 5–6 (diagnosis & countermeasure-selection process only; cannot independently support treatment edges)
  - `G2P` (Tier G2): PEDSAFE crash-group and treatment matrix
  - `G2B` (Tier G2): BIKESAFE crash-group and treatment matrix
  - `G2U` (Tier G2): FHWA STEP uncontrolled-crossing selection guide
  - `A` (Tier A): Author mechanism reasoning (plus a non-executable Tier E vocabulary snapshot of the FHWA Proven Safety Countermeasures 2026-07 23-item list).

### 1.2 Public Published Standard vs. Own-Words Draft & Frozen-Status Distinction
- **Own-words pilot encoding, NOT a published standard:** `"The exact schema predicates, compression into families, variant boundaries and conclusion strengths are authored pilot encodings... All rule descriptions and rationales are original interpretations"` ([rules-blind-draft.md](rules-blind-draft.mdL544); `"own-words encoding + source pointers"`, [PREREGISTRATION.md](PREREGISTRATION.mdL16)).
- **Draft-not-frozen vs. hash-frozen distinction:** Inside [rules-blind-draft.md](rules-blind-draft.md) (and [L190](rules-blind-draft.md), [L1911](rules-blind-draft.md), [L1919](rules-blind-draft.md)), the document explicitly states **`Status — DRAFT NOT FROZEN`** and warns that it `"must not be hashed/run until the Section 10 open questions and per-edge source verification are dispositioned by a human reviewer"`. However, for the preregistered benchmark, the file was **experimentally byte-frozen** (`sha256 1a04a9c593f5cadab85596bc6e9fb9f4145544e5e0d23de7cddca6773f4a50fd`, [RESULTS.md](RESULTS.mdL6); [PREREGISTRATION.md](PREREGISTRATION.mdL112)) to prevent post-hoc circularity/p-hacking against outcomes. **Key distinction:** *Experimental freeze* locks file bytes for benchmark reproducibility; it confers **zero** *engineering freeze* (source verification, Section 10 disposition, or domain sign-off).

### 1.3 Audit & Verification Status — Credibility Assessment
- **0 of 24 positive edges and 0 of 8 exclusions are independently verified:** `"Provisional provenance: 20/24 edges unverified, 4/24 Tier A, no engineer or mapping audit — claims restricted to structured synthetic inputs"` ([RESULTS.md](RESULTS.mdL9); [rules-blind-draft.md](rules-blind-draft.mdL1791)). Seven of 8 exclusion rules (`X01–X05, X07, X08`) are authored pilot scope boundaries (`Tier A`), and the sole `Tier S` rule (`X06`) lacks verified edition/section citations and cannot fire `P` on the schema.
- **Deductive self-audit defect found:** Section 7.3 claims `"All variants listed in Section 2 occur in at least one positive admission scope"` ([rules-blind-draft.md](rules-blind-draft.md)), which is **factually false**: variant `06.Y` (right-turn restriction / `"prohibit right turn on red"`, [L317](rules-blind-draft.md)) is never admitted by any of R01–R24.
- **Credibility verdict:** Unvalidated LLM prototype only. Cannot be presented as authoritative engineering or guideline rules.

### 1.4 Experimental Results Context & Rule-Design Contribution to Failure
In [RESULTS.md](RESULTS.mdL45), HYB failed as a preregistered negative experiment:
- **Catastrophic false exclusion:** `346/1,200 = 28.8%` (95% upper `31.0%`) vs. `<1%` bar (**FAIL**); plain false exclusion `864/1,200 = 72.0%`.
- **Coverage collapse:** Answered only `31.7%` (hard) / `36.2%` (recovery) vs. REF `85.7%` / `92.0%`, driven by **A1 abstention (`45.7%` hard / `32.8%` recovery)** and A3 (`20.9%` / `28.6%`). Recovery Hit@5 dropped `−2.83pp` (`0.1275` vs. `0.1558`, **FAIL**).
- **Mapping bottleneck:** Only `33.3%` of `1,290` treatments mapped; `55–58%` of REF top-5 treatments unmapped; `~89–91%` gate attrition.

**Why rule design itself (not just the keyword mapper) drives false exclusion and coverage collapse:**
1. **Built-in A1 black holes (`17/96 = 17.7%` of valid schema cells) + missing crash tokens:** Because empty mapping does not trigger A1 ([rules-blind-draft.md](rules-blind-draft.md), [L1629](rules-blind-draft.md)), the `32.8%–45.7%` A1 rate is **purely rule/schema design**. Hard `I=yes`/`I=no` boundaries wipe out midblock/driveway `angle` and `left turn` crashes (`I=no`), intersection-area `run off road` and `fixed object` crashes (`I=yes`), and midblock uncontrolled `rear end` crashes (`I=no, C=none-ish`). Moreover, any query outside the 8 tokens (`head on`, `overturn`, `animal`, `wet`, `nighttime`, `all crashes`) has zero rule coverage.
2. **Severe within-token mechanism exclusions:** Even when a rule fires, narrow antecedents and hard exclusions (`X01–X05`, `X08`) eliminate primary real-world countermeasures: `fixed object` (`R19`) excludes all departure prevention (`MC-08`); signalized `angle` (`R08`) excludes yellow/all-red intervals (`05.Y`), dilemma-zone protection (`05.D`), and protected left turns (`06.P`); `C=stop` (`X02`) eliminates RRFBs and PHBs at uncontrolled major-road crossings of TWSC intersections; `sideswipe` (`R20`) negatively bans centerline rumble strips and median barriers for opposing-direction crashes; `06.Y` (static No-RTOR) is unreachable dead code.
3. **Absent cross-cutting safety families:** Even with 100% mapping fidelity for MC-01..MC-12, the rule base omits general roadway/intersection lighting, pavement friction (HFST), speed management/road diets, centerline rumble strips/median barriers, sidewalks/walkways, RCUT/J-turn and driveway access management, active intersection beacons/flashers, and shared-use paths.

---

## Section 2: Summary Counts Table (All 32 Rules)

| Rule Set | Reasonable | Questionable | Clearly-Wrong | Total |
|---|---:|---:|---:|---:|
| Positive Rules (`R01–R24`) | 5 | 15 | 4 | **24** |
| Exclusion / Review Rules (`X01–X08`) | 3 | 2 | 3 | **8** |
| **Total (`R01–R24`, `X01–X08`)** | **8** | **17** | **7** | **32** |

- **Clearly-Wrong IDs (7):** `R16`, `R19`, `R20`, `R24`, `X02`, `X04`, `X05`
- **Questionable IDs (17):** `R01`, `R02`, `R03`, `R05`, `R07`, `R10`, `R11`, `R13`, `R14`, `R15`, `R17`, `R18`, `R21`, `R22`, `R23`, `X01`, `X08`
- **Reasonable IDs (8):** `R04`, `R06`, `R08`, `R09`, `R12`, `X03`, `X06`, `X07`

---

## Section 3: Audit of Positive Rules (`R01–R24`)

### 3.1 Summary Table (`R01–R24`)

| ID | Verdict | False-Excl Risk | One-Line Reason |
|---|---|---|---|
| **R01** | `questionable` | Medium | `C=none-ish` conflates uncontrolled with YIELD/PHB while blocking TWSC major-road & slip-lane crossings; lumps RRFB warning with PHB red-stop control. |
| **R02** | `questionable` | High | Sound antecedent, but lumps LPI with high-delay exclusive scramble and dynamic-only `02.T` (banning static No-RTOR); omits protected lefts and ped countdown/clearance. |
| **R03** | `questionable` | Medium | Single-token breadth fires for walking-along-roadway (masking sidewalk blind spots), admits bare `"marked crosswalk"` without multilane/speed guardrails, and bans `"advance yield line"`. |
| **R04** | `reasonable` | Low | Sound signal-conspicuity mechanism and antecedent (wisely open on `I` for upstream queues) with honest Tier A provenance; misses speed/queue-location & active warning flashers. |
| **R05** | `questionable` | Medium | Plausible only on the stopped minor approach, yet most TWSC rear-ends occur on the uncontrolled major road; misses approach role, TWSC/AWSC split, and transverse rumble/flashers. |
| **R06** | `reasonable` | Medium | Sound signal-operations mechanism and antecedent open on `I`; misses speed split (`≥45 mph` dilemma zone vs. urban progression), all-red nuance, and HFST/flasher companions. |
| **R07** | `questionable` | High | Classic turn-storage mechanism, but hard `I=yes` contradicts `06.L`'s TWLTL keyword and creates an A1 black hole for midblock/driveway rear-end crashes. |
| **R08** | `reasonable` | High | Sound signal-conspicuity screening rule for signalized angle crashes, but lacks companion rules for `MC-05` (yellow/all-red/dilemma) and `MC-06` (protected left turn). |
| **R09** | `reasonable` | Medium | Textbook stop-controlled angle screening pairing `04.T` (ran-stop) and `04.G` (gap visibility); misses TWSC/AWSC split, crash subtype, and beacon/lighting/RCUT companions. |
| **R10** | `questionable` | High | Plausible sight-distance mechanism, but `C=none-ish` is a dirty residual bucket, `I=yes` blocks driveway angle sight distance, and no basic TWSC/YIELD/warning-sign rule exists. |
| **R11** | `questionable` | High | Lumps roundabouts, AWSC, and warrant-gated new signals under bare `angle & I=yes` without speed/volume/warrant gates; admits AWSC when already AWSC; omits RCUT/TWSC. |
| **R12** | `reasonable` | Medium | Textbook signalized left-turn screening (`06.P`); misses existing-phasing/turn-lane check, and `06.P` negative keywords wrongly reject FYA and permissive-to-PPLT upgrades. |
| **R13** | `questionable` | High | Hard `I=yes` contradicts `06.L`'s TWLTL scope and drops midblock/driveway left-turns into A1; lumps turn-lane provision with total turn bans and omits positive-offset left lanes. |
| **R14** | `questionable` | Medium | Plausible sight-distance mechanism, but redundantly split from R15 while excluding signalized permissive-left sight obstructions (`X01`) and driveway sight distance (`I=no`). |
| **R15** | `questionable` | Medium | Redundant duplicate of R14 on dirty `C=none-ish` (conflating uncontrolled/YIELD/roundabout where opposing left-turn sight conflicts don't exist); `I=yes` blocks driveways. |
| **R16** | `clearly-wrong` | High | Admitting AWSC (`07.A`) and generic unprotected signalization (`07.S`) for left-turn crashes without protected phasing/warrants/balanced volumes violates practice while omitting RCUT/J-turn. |
| **R17** | `questionable` | High | Textbook edge-departure mechanism, but hard `I=no` drops intersection ROR into A1, `08.R` bans centerline/combined rumble strips, and `fixed object` is excluded from `MC-08`. |
| **R18** | `questionable` | High | Hard `I=no` creates an A1 hole at intersections, flatly lumps last-resort guardrail (`09.S`) equally with hazard removal (`09.O`), and negatively excludes median barriers. |
| **R19** | `clearly-wrong` | High | Excludes `MC-08` departure prevention for fixed-object crashes, drops `I=yes` fixed objects into A1, and unjustifiably elevates guardrail-inclusive `MC-09` to sole `RC`. |
| **R20** | `clearly-wrong` | High | Conflates opposing and same-direction sideswipes while banning centerlines/medians, invents non-standard `"painted buffer between traffic lanes"`, and promotes blanket lane widening. |
| **R21** | `questionable` | High | Plausible niche dual-turn/offset alignment mechanism, but misses multilane/skew check and excludes turn lanes, overhead lane-use signing, and approach lane markings. |
| **R22** | `questionable` | High | Lumps painted bike lanes with separated cycle tracks without speed/ADT/rural-urban checks, negatively bans `"shared use path"`, and omits paved shoulders, lighting, and road diets. |
| **R23** | `questionable` | Medium | Collapses LBI and exclusive/protected bike phase into one variant (`12.P`), omits MUTCD `S4` dedicated-facility review, bans `"bicycle detection only"`, and omits No-RTOR/protected lefts. |
| **R24** | `clearly-wrong` | Medium | Admits signal-only `"bike box"` and `"two stage bicycle turn box"` unconditionally at `C=stop` and `C=none-ish` unsignalized intersections; lumps full civil protected intersections with paint. |

### 3.2 Detailed Rule-by-Rule Entries (`R01–R24`)

#### R01 — Active warning or control at a potentially uncontrolled crossing
- **Antecedent / Admission:** `H(T=vehicle/pedestrian) AND H(C=none-ish)` → `MC-01 PA` (`01.W`, `01.H`)
1. **Verdict:** `questionable`
2. **Plausibility:** Active pedestrian warning (RRFBs) and pedestrian-actuated stop control (PHBs) are well-established mechanisms for increasing driver yielding and stopping compliance at uncontrolled crossings.
3. **Antecedent logic:** Simultaneously too broad and too narrow. `C=none-ish` wrongly admits YIELD-controlled approaches, roundabouts, existing PHBs, and non-crossing walking-along-roadway crashes, while wrongly excluding uncontrolled major-road crossings at TWSC intersections (`C=stop`, blocked by `X02`) and free-flow channelized right-turn slip lanes at `C=signal`/`C=stop` intersections. Missing critical STEP variables: crossing vs. walking-along, lane count, speed, AADT, and existing crosswalk markings.
4. **Family/variant mapping:** Lumps `01.W` (RRFB, a yellow warning enhancement) with `01.H` (PHB, a regulatory red-phase stop control device governed by explicit MUTCD volume/speed/crossing-length warrants and ~5–10× cost) under one identical antecedent; also omits circular pedestrian warning beacons and in-street `R1-6` signs.
5. **Provenance credibility:** `G2U` (FHWA STEP) and `G2P` (PEDSAFE) credibly cover RRFBs and PHBs at the topic level (unverified), but STEP's actual selection logic is a Speed × Lanes × AADT matrix for verified *uncontrolled* crossings, not residual `C=none-ish`.
6. **False-exclusion risk:** **Medium** — excludes TWSC major-road crossings (in tandem with `X02`), channelized right-turn slip lanes at signals/stops, and lower-cost active/passive warning signs (`R1-6`, circular beacons).
7. **Concrete fix:** Split `01.W` and `01.H` into separate rules gated by speed/lanes/AADT (or explicit PHB warrant flag), replace `C=none-ish` with `crossing_approach_control=uncontrolled|channelized_slip|roundabout_leg`, and allow TWSC uncontrolled major-road crossings.

#### R02 — Pedestrian separation from turning traffic at a signal
- **Antecedent / Admission:** `H(T=vehicle/pedestrian) AND H(I=yes) AND H(C=signal)` → `MC-02 PA` (`02.L`, `02.E`, `02.T`)
1. **Verdict:** `questionable`
2. **Plausibility:** Separating pedestrian walk intervals from conflicting turning motor vehicles via head starts (LPI), exclusive phases, or turn restrictions directly reduces turning-vehicle pedestrian crashes at signalized intersections.
3. **Antecedent logic:** Antecedent is well-targeted for signalized turning conflicts, though it fires even for non-turning crashes (e.g., through-vehicle red-light running or midblock signalized crossings `I=no`). Missing: turning-vehicle involvement, existing pedestrian signal/phase presence, permissive left-turn or RTOR status, and ped/turning volumes.
4. **Family/variant mapping:** Lumps low-cost, broadly applicable LPI (`02.L`) with high-delay, compliance-sensitive exclusive pedestrian phases/scrambles (`02.E`, viable only at high-pedestrian urban intersections). Worse, `02.T`'s narrow phrasing and negative keyword (`"all day turn prohibition"`) exclude static `"No Right Turn on Red"` (which sits dead in `06.Y`!).
5. **Provenance credibility:** `G2P` (PEDSAFE) plausibly supports LPI, exclusive pedestrian phases, and RTOR/turn restrictions at signalized intersections (topic-level credible; individual matrix cells unverified).
6. **False-exclusion risk:** **High** — no companion rule admits static No-RTOR (`06.Y` is dead), protected-only left-turn phasing (`06.P`, critical for permissive-left pedestrian crashes), pedestrian countdown/APS heads, or extended walk/clearance intervals (explicitly banned in `MC-02` negatives).
7. **Concrete fix:** Split `02.E` (scramble) behind high-ped-volume/high-conflict review, broaden `02.T` (or admit `06.Y`) to include static No-RTOR, and add companion signalized-pedestrian rules for `06.P` (protected left turn) and pedestrian signal heads/countdown/clearance timing.

#### R03 — Crossing exposure and visibility
- **Antecedent / Admission:** `H(T=vehicle/pedestrian)` → `MC-03 PA` (`03.R`, `03.G`, `03.M`, `03.L`)
1. **Verdict:** `questionable`
2. **Plausibility:** Shortening crossing distance (curb extensions), staging crossings (refuge islands), enhancing crossing markings, and illuminating crossings are proven mechanisms for pedestrian crossing crashes.
3. **Antecedent logic:** Far too broad — firing on bare `T=vehicle/pedestrian` admits crossing treatments for walking-along-roadway, backing, and freeway crashes (masking genuine sidewalk/shoulder blind spots by preventing A1) and admits bare `"marked crosswalk"` (`03.M`) unconditionally on high-speed multilane uncontrolled roads where unenhanced marked crosswalks alone can *increase* pedestrian crashes (FHWA STEP / Zegeer). Missing: crossing vs. walking-along, control type, speed, lanes, AADT, darkness, on-street parking/curb context.
4. **Family/variant mapping:** Lumps major civil geometry (`03.R`, `03.G`), markings (`03.M`), and lighting (`03.L`). Crucially, `03.M` conflates bare `"marked crosswalk"` with high-visibility markings while **negatively banning `"advance yield line"`** (a core STEP multiple-threat countermeasure), and `03.L` negatively bans `"intersection lighting only"` / `"roadway lighting only"`.
5. **Provenance credibility:** `G2P` (PEDSAFE) and `G2U` (STEP) support these treatments at topic level (unverified), but removing all roadway/speed/lane/crossing prerequisites misrepresents STEP's core selection cautions.
6. **False-exclusion risk:** **Medium** — R03's own breadth prevents A1, but missing companion rules and hostile negative keywords exclude sidewalks/paved shoulders, advance yield lines/signs (`R1-5`), raised crosswalks, general roadway/intersection lighting, road diets, and speed management.
7. **Concrete fix:** Require crossing-involvement review, separate bare marked crosswalks from high-visibility markings (gating uncontrolled multilane marked crosswalks to pair with refuge/RRFB/PHB), remove `"advance yield line"` from `03.M` negatives, and add a companion longitudinal-pedestrian rule (sidewalks/shoulders/lighting).

#### R04 — Late recognition of a signal
- **Antecedent / Admission:** `H(T=rear end) AND H(C=signal)` → `MC-04 PA` (`04.S`)
1. **Verdict:** `reasonable`
2. **Plausibility:** Late driver recognition of a traffic signal (from sun glare, urban clutter, curvature, or small/unbacked lenses) triggers abrupt deceleration and rear-end crashes on the approach; retroreflective backplates, larger lenses, supplemental heads, and advance warning signs directly address this.
3. **Antecedent logic:** Sound for PA screening and wisely omits `I=yes` so upstream signal-queue rear-ends coded `I=no, C=signal` remain reachable. **Main missing conditions:** approach speed, horizontal/vertical sight distance, whether crashes occur at red onset vs. back of a standing congestion queue (where signal backplates do not help), and existing signal-head configuration.
4. **Family/variant mapping:** `04.S` is coherent and readable for signal conspicuity, though it omits active advance warning flashers ("Signal Ahead / Prepare to Stop When Flashing"), which are primary treatments on high-speed signal approaches.
5. **Provenance credibility:** Honestly rated `Tier A` (not overclaimed); in fact, verification against FHWA PSC and NCHRP 1111 Ch. 10 will likely support promoting signal-conspicuity backplates/advance warning to a verified guidance edge (verify).
6. **False-exclusion risk:** **Low** — `R06` also fires on `rear end & signal` and `R07` fires when `I=yes`; main omissions are active advance warning flashers and high-friction surface treatment (HFST) for wet braking.
7. **Concrete fix:** Add active advance warning flashers ("Prepare to Stop When Flashing") to `04.S`, add an approach-speed / red-onset-vs-queue screening check, and verify `G1D` / FHWA PSC to potentially promote from Tier A.

#### R05 — Late recognition of a stop requirement
- **Antecedent / Admission:** `H(T=rear end) AND H(C=stop)` → `MC-04 PA` (`04.T`)
1. **Verdict:** `questionable`
2. **Plausibility:** Unexpected STOP signs on curved or high-speed minor approaches can cause sudden hard braking and rear-end collisions, making STOP-sign conspicuity plausible *on the stopped approach*.
3. **Antecedent logic:** Too broad on an unsplit `C=stop` field. At Two-Way Stop-Controlled (TWSC) intersections — the majority of `C=stop` sites — most rear-end crashes occur on the **uncontrolled major road** behind turning or yielding vehicles, where STOP-sign visibility is completely irrelevant. Missing: stopped-minor vs. uncontrolled-major approach, TWSC vs. AWSC, approach speed, and sight distance to the STOP sign.
4. **Family/variant mapping:** `04.T` is readable for passive STOP conspicuity, but excludes active LED-enhanced STOP signs, overhead flashing beacons, and transverse rumble strips (explicitly banned in `MC-08` negatives).
5. **Provenance credibility:** Honestly disclosed as `Tier A` (not overclaimed); standard practice links STOP conspicuity primarily to ran-stop angle crashes rather than general stop-controlled rear-end crashes.
6. **False-exclusion risk:** **Medium** — when `I=no, C=stop`, R05 is the sole firing rule (`R07` blocked by `I=no`), excluding turn deceleration lanes, transverse rumble strips, active beacons, lighting, and HFST.
7. **Concrete fix:** Gate `04.T` to crashes occurring on a *STOP-controlled approach* (or demote to review-only when approach role is unknown), add LED STOP signs / advance warning flashers / transverse rumble strips for high-speed rural approaches, and allow `R07` turn storage on major-road approach rear-ends.

#### R06 — Signal timing, progression and dilemma-zone operation
- **Antecedent / Admission:** `H(T=rear end) AND H(C=signal)` → `MC-05 PA` (`05.C`, `05.Y`, `05.D`)
1. **Verdict:** `reasonable`
2. **Plausibility:** Poor corridor progression, unexpected stops, insufficient yellow change intervals, and high-speed dilemma zones are primary operational causes of signalized rear-end crashes.
3. **Antecedent logic:** Sound for PA screening and properly open on `I` to capture upstream signal-queue rear-ends. **Main missing conditions:** approach operating speed (dilemma-zone protection `05.D` applies almost exclusively to `≥45 mph` isolated/actuated approaches, not `25–30 mph` urban grids), corridor signal spacing (for coordination `05.C`), wet-pavement braking vs. dry-pavement surprise, and existing timing/detection.
4. **Family/variant mapping:** Reasonably cohesive signal-operations grouping, but `05.C` includes overly generic `"retime traffic signals"` (which can worsen rear-ends if cycles lengthen queues), and `05.Y` bundles all-red clearance adjustment (which primarily addresses *angle* red-light-running crashes, yet `MC-05` is never admitted for `T=angle`!).
5. **Provenance credibility:** `G1D` (NCHRP 1111 Ch. 10) credibly supports signalized rear-end → timing/progression/dilemma-zone topics (unverified at exact branch level).
6. **False-exclusion risk:** **Medium** — signalized rear-end queries still miss HFST/pavement resurfacing (critical for wet rear-ends), active advance warning flashers, upstream driveway access management, and road diets.
7. **Concrete fix:** Split `05.D` behind an approach-speed check (`≥45 mph`), split yellow change from all-red clearance (and admit `05.Y`/`05.D` for signalized `angle` crashes too), and tighten `"retime traffic signals"` in `05.C`.

#### R07 — Turning deceleration and storage in a through stream
- **Antecedent / Admission:** `H(T=rear end) AND H(I=yes)` → `MC-06 PA` (`06.L`, `06.R`)
1. **Verdict:** `questionable`
2. **Plausibility:** Vehicles decelerating or queuing in shared through lanes to turn left or right create severe speed differentials and unexpected stops, making dedicated turn lanes and extended turn bays textbook rear-end countermeasures.
3. **Antecedent logic:** **Too narrow on `I=yes`**, creating an internal contradiction: `06.L` includes `"two way left turn lane"` (TWLTL), which is fundamentally a midblock/corridor-driveway countermeasure, yet `H(I=yes)` (plus `X04`) blocks `06.L` and `06.R` for all `I=no` driveway rear-ends! Also lacks turning-vehicle involvement, posted speed, and through/turning volumes.
4. **Family/variant mapping:** `06.L` wrongly lumps discrete intersection left-turn bays with corridor-wide TWLTLs; meanwhile, raised medians / driveway consolidation (which eliminate midblock turning deceleration altogether) are absent.
5. **Provenance credibility:** `G1D` (NCHRP 1111 Ch. 10) plausibly supports intersection rear-end → turn-lane/storage topics (unverified), but restricting TWLTLs and turn lanes exclusively to `I=yes` contradicts HSM/FHWA corridor safety guidance.
6. **False-exclusion risk:** **High** — `H(I=yes)` + `X04` forces `T=rear end, I=no, C=none-ish` into an A1 black hole, excluding TWLTLs, midblock driveway left/right-turn lanes, and access management for one of the most frequent arterial rear-end scenarios.
7. **Concrete fix:** Remove the hard `I=yes` restriction (or add a dedicated `I=no` arterial/driveway companion rule admitting TWLTLs, driveway turn lanes, and access management) and separate TWLTL from intersection turn bays.

#### R08 — Signal recognition in an angle conflict
- **Antecedent / Admission:** `H(T=angle) AND H(I=yes) AND H(C=signal)` → `MC-04 PA` (`04.S`)
1. **Verdict:** `reasonable`
2. **Plausibility:** Failure to detect or distinguish a red signal indication is a primary driver of signalized right-angle crashes, and retroreflective backplates, larger lenses, supplemental signal heads, and advance warning signs directly mitigate it.
3. **Antecedent logic:** Tight and sound as a PA screening rule. **Main missing conditions:** red-light-running vs. permissive-turn movement distinction, approach visibility/glare/geometry, existing signal-head hardware, and lighting.
4. **Family/variant mapping:** `04.S` is clean and appropriate for signal-display conspicuity (again missing active advance warning flashers).
5. **Provenance credibility:** `G1D` (NCHRP 1111 Ch. 10) plausibly supports signalized angle → signal visibility/conspicuity at topic level (unverified; also well supported by FHWA PSC).
6. **False-exclusion risk:** **High** — not due to R08's own antecedent, but because R08 and `07.R` (roundabout) are the **only** surviving admissions for `angle & I=yes & signal`, completely excluding `MC-05` (`05.Y` yellow/all-red clearance intervals, `05.D` dilemma-zone protection — top red-light-running countermeasures!), `MC-06` (`06.P` protected left-turn phasing for left-turn-across-path crashes coded as `angle`), red-light cameras, and intersection lighting.
7. **Concrete fix:** Retain R08 as written (adding active advance warning flashers to `04.S`), and add mandatory companion rules for `T=angle & I=yes & C=signal` admitting `05.Y`, `05.D`, `06.P`, and intersection lighting.

#### R09 — Stop recognition and conflicting-stream visibility
- **Antecedent / Admission:** `H(T=angle) AND H(I=yes) AND H(C=stop)` → `MC-04 PA` (`04.T`, `04.G`)
1. **Verdict:** `reasonable`
2. **Plausibility:** Stop-controlled angle crashes divide classically into (a) failing to perceive/obey the STOP sign (`04.T`) and (b) stopping then misjudging gaps due to restricted sight triangles (`04.G`); screening both is textbook diagnosis.
3. **Antecedent logic:** Well-scoped PA antecedent given the schema's lack of ran-stop vs. stopped-and-proceeded crash subtyping. **Main missing conditions:** TWSC vs. AWSC, ran-stop vs. gap-acceptance subtype, major-road speed/lanes/AADT, nighttime lighting, and intersection skew.
4. **Family/variant mapping:** Pairing `04.T` and `04.G` works for PA screening, though `04.T` omits LED-enhanced STOP signs, overhead beacons, and transverse rumble strips, while `04.G` negatively excludes `"horizontal curve"` (a classic major-road sight-distance limitation).
5. **Provenance credibility:** `G1D` (NCHRP 1111 Ch. 10) credibly supports both STOP conspicuity and intersection sight distance for stop-controlled angle crashes at topic level (unverified).
6. **False-exclusion risk:** **Medium** — omits intersection lighting, flashing beacons/LED STOP signs, transverse rumble strips, RCUT/J-turn conversions, skew realignment, and major-road speed reduction.
7. **Concrete fix:** Keep R09's core structure, remove `"horizontal curve"` from `04.G` negatives, add LED STOP/beacons/transverse rumble strips, and pair with companion rules for lighting and RCUT/channelization.

#### R10 — Crossing-stream visibility under residual control
- **Antecedent / Admission:** `H(T=angle) AND H(I=yes) AND H(C=none-ish)` → `MC-04 PA` (`04.G`)
1. **Verdict:** `questionable`
2. **Plausibility:** At genuinely uncontrolled or YIELD-controlled intersections, obstructed sight triangles directly impair gap detection and avoidance, causing angle collisions.
3. **Antecedent logic:** Compromised by `C=none-ish` (conflating uncontrolled intersections, YIELD control, roundabouts, and missing/other control) and `H(I=yes)` (which blocks driveway/midblock angle sight-distance crashes, forcing `angle & I=no` into A1). Missing: true existing control type, approach speeds, and crash-sightline geometry.
4. **Family/variant mapping:** `04.G` alone is sensible for sight triangles, **but** no variant exists anywhere in `MC-04` or `MC-07` for the most common real-world uncontrolled-intersection angle treatments: establishing **Two-Way Stop Control (TWSC), YIELD control, or intersection warning signs (`W2-1`)**.
5. **Provenance credibility:** `G1D` (NCHRP 1111 Ch. 10) covers unsignalized/uncontrolled crossings, not the pilot's residual `C=none-ish` catch-all (topic-level plausible, exact control mapping authored/unverified).
6. **False-exclusion risk:** **High** — forces an uncontrolled intersection to jump straight from "clear bushes (`04.G`)" to "build a roundabout, AWSC, or traffic signal (`R11`)" with zero basic right-of-way assignment (TWSC/YIELD/warning signs), and drops all `I=no` driveway angle crashes into A1.
7. **Concrete fix:** Replace `C=none-ish` with explicit `uncontrolled|yield` control values, add a TWSC/YIELD/intersection-warning-sign variant, and allow `04.G` sight-distance review at driveways (`I=no`).

#### R11 — Reorganize crossing conflicts at an intersection
- **Antecedent / Admission:** `H(T=angle) AND H(I=yes)` → `MC-07 PA` (`07.R`, `07.A`, `07.S`, subject to `X01–X03`)
1. **Verdict:** `questionable`
2. **Plausibility:** Changing intersection form or right-of-way assignment (roundabout, AWSC, signalization) can fundamentally reorganize crossing-path conflicts driving angle crashes.
3. **Antecedent logic:** Far too broad and undifferentiated: bare `H(T=angle) AND H(I=yes)` fires regardless of approach volumes, major/minor balance, speeds, lanes, or warrant feasibility — admitting AWSC (`07.A`) even at high-speed unbalanced arterials or intersections *already* under AWSC (`C=stop` doesn't split TWSC/AWSC!), and admitting new signalization (`07.S`) without MUTCD warrants (unwarranted signals often *increase* total/rear-end crashes). Also excludes `I=no` driveway angle crashes.
4. **Family/variant mapping:** Dangerously lumps three fundamentally different engineering regimes (`07.R` geometric conflict elimination, `07.A` balanced-volume stop control, `07.S` warrant-gated signalization) while omitting **RCUT / J-turn** (flagship FHWA PSC for high-speed rural angle crashes!) and **TWSC/YIELD installation**.
5. **Provenance credibility:** Overclaimed as a single `G1D` edge — NCHRP 1111 Ch. 10 conditions intersection conversions on existing control, volumes, speeds, and rural/urban facility type rather than firing all three conversions from bare `angle & I=yes` (unverified).
6. **False-exclusion risk:** **High** — omits RCUT/J-turn, TWSC/YIELD, signal-to-AWSC removal (blocked by `X01`), median/turn-lane channelization, and midblock/driveway access conversions (`I=no` → A1).
7. **Concrete fix:** Split `MC-07` into separate rules per conversion type gated by existing control (`TWSC` vs. `AWSC` vs. `uncontrolled` vs. `signal`), speed, volume balance, and MUTCD warrant flags (`S4`/`Part 2`), and add RCUT/J-turn and TWSC/YIELD variants.

#### R12 — Protected left-turn operation at a signal
- **Antecedent / Admission:** `H(T=left turn) AND H(I=yes) AND H(C=signal)` → `MC-06 PA` (`06.P`)
1. **Verdict:** `reasonable`
2. **Plausibility:** Converting permissive left turns to protected-only phasing eliminates opposing-through crossing conflicts and is among the highest-confidence, highest-efficacy countermeasures in highway safety.
3. **Antecedent logic:** Tight and accurate for PA screening. **Main missing conditions:** existing left-turn phasing (already protected-only vs. permissive/PPLT), presence of an exclusive left-turn lane (generally required for protected-only operation absent split phasing), left-turn crash subtype (LTOD vs. cross-street), and opposing lanes/speed/volume.
4. **Family/variant mapping:** `06.P` has a major keyword-design bug: its negative keywords (`"protected permissive"`, `"flashing yellow arrow"`) blanket-reject **permissive-only → protected-permissive / Flashing Yellow Arrow (FYA)** upgrades, and `06.P` omits **split phasing** and **positive-offset left-turn lanes**.
5. **Provenance credibility:** `G1D` (NCHRP 1111 Ch. 10) credibly supports signalized left-turn → protected left-turn phasing at topic level (unverified).
6. **False-exclusion risk:** **Medium** — rejects FYA/permissive-to-PPLT upgrades and split phasing via `06.P` negatives, misses `T=angle`-coded left-turn-across-path crashes, and `X01` blocks permissive-left sight distance (`04.G`) at signals.
7. **Concrete fix:** Retain R12's antecedent, allow directional `permissive-only → FYA/PPLT` and split-phasing templates in `06.P` (while still rejecting protected-only → permissive downgrades), add an existing-phasing/turn-lane check, and also admit `06.P` for signalized `angle` screening.

#### R13 — Left-turn storage or movement restriction
- **Antecedent / Admission:** `H(T=left turn) AND H(I=yes)` → `MC-06 PA` (`06.L`, `06.X`)
1. **Verdict:** `questionable`
2. **Plausibility:** Providing left-turn lanes/storage separates turning vehicles and improves opposing sight alignment, while restricting left turns removes the conflict point (subject to network diversion trade-offs).
3. **Antecedent logic:** **Contradictory and too narrow on `I=yes`**: `06.L` includes `"two way left turn lane"` (TWLTL) and `06.X` includes left-turn prohibition — both premier *midblock/driveway* (`I=no`) arterial countermeasures — yet `H(I=yes)` + `X04` forces all `T=left turn, I=no` crashes into A1! Missing: existing left-turn bay/offset geometry, turning/opposing volumes, and downstream diversion impacts.
4. **Family/variant mapping:** Lumps accommodating left turns (`06.L`, including corridor TWLTL) with prohibiting them (`06.X`), while omitting **positive-offset left-turn lanes** (specifically targeting opposing left-turn sight obstructions!) and **raised medians / directional median openings**.
5. **Provenance credibility:** `G1D` (NCHRP 1111 Ch. 10) plausibly covers intersection left-turn lanes and restrictions (unverified), but excluding corridor/driveway left-turn lanes and TWLTLs contradicts HSM/FHWA access management.
6. **False-exclusion risk:** **High** — `H(I=yes)` + `X04` causes 4 guaranteed A1 cells for `T=left turn, I=no`, excluding TWLTLs, raised medians, driveway turn bays, and midblock left-turn restrictions, plus positive-offset left-turn lanes at intersections.
7. **Concrete fix:** Add positive-offset left-turn lanes to `06.L`, split corridor TWLTL / raised-median / driveway left-turn restriction into an `I=no`-compatible rule, and separate physical storage (`06.L`) from access-diverting bans (`06.X`).

#### R14 — Left-turn sight restriction at stop control
- **Antecedent / Admission:** `H(T=left turn) AND H(I=yes) AND H(C=stop)` → `MC-04 PA` (`04.G`)
1. **Verdict:** `questionable`
2. **Plausibility:** Obstructed sight triangles at stop-controlled intersections impair gap acceptance for both minor-road entering left turns and major-road crossing left turns.
3. **Antecedent logic:** Arbitrarily partitioned from R15 (`C=none-ish`) while **wrongly excluding `C=signal`** (via `X01` — permissive left-turn sight obstructions from negative offset or median foliage are a major cause of signalized left-turn crashes!) and **`I=no`** (driveway left-turn sight distance). Missing: major-vs-minor approach, TWSC vs. AWSC, and negative-offset opposing left-turn vehicles.
4. **Family/variant mapping:** `04.G` is clear for physical sight-triangle clearance, but misses geometric sight-distance fixes like **positive-offset left-turn lanes** and horizontal/vertical sight-distance improvements (`04.G` negatively bans `"horizontal curve"`).
5. **Provenance credibility:** `G1D` (NCHRP 1111 Ch. 10) plausibly covers stop-controlled turning sight distance (topic-credible, unverified).
6. **False-exclusion risk:** **Medium** — excludes permissive-left sight distance at signals, driveway left-turn sight distance (`I=no`), STOP conspicuity (`04.T`) for minor-road left-turners running STOP signs, and positive-offset left-turn lanes.
7. **Concrete fix:** Merge R14 and R15 into a single control-agnostic left-turn sight-distance rule (extending to permissive-left `C=signal` and `I=no` driveways), add positive-offset left-turn lanes, and reclaim a rule slot for missing families.

#### R15 — Left-turn sight restriction under residual control
- **Antecedent / Admission:** `H(T=left turn) AND H(I=yes) AND H(C=none-ish)` → `MC-04 PA` (`04.G`)
1. **Verdict:** `questionable`
2. **Plausibility:** At uncontrolled or YIELD intersections, obstructed sightlines to opposing or crossing traffic can cause left-turn gap-selection crashes.
3. **Antecedent logic:** Redundant duplicate of R14 that wastes a rule slot on the exact same output (`04.G`), suffers from `C=none-ish` conflating uncontrolled/YIELD with roundabouts (where opposing left-turn sight conflicts do not occur), and excludes midblock/driveway left-turn sight obstructions via `H(I=yes)`.
4. **Family/variant mapping:** Same `04.G` issues as R14 (`"horizontal curve"` excluded; no positive-offset left-turn lane; no basic TWSC/YIELD control option).
5. **Provenance credibility:** `G1D` (NCHRP 1111 Ch. 10) refers to unsignalized intersections, not residual `C=none-ish` (provisional/unverified).
6. **False-exclusion risk:** **Medium** — `H(I=yes)` blocks driveway left-turn sight distance where `C=none-ish` predominates, and omits basic TWSC/YIELD control and positive-offset left-turn lanes.
7. **Concrete fix:** Merge into a unified left-turn sight-distance rule covering uncontrolled, stop, driveway (`I=no`), and permissive-left signalized contexts, excluding verified roundabouts.

#### R16 — Reorganize intersection left-turn conflicts
- **Antecedent / Admission:** `H(T=left turn) AND H(I=yes)` → `MC-07 PA` (`07.R`, `07.A`, `07.S`, subject to `X01–X03`)
1. **Verdict:** `clearly-wrong`
2. **Plausibility:** Modern roundabouts (`07.R`) strongly eliminate opposing left-turn conflicts. However, **All-Way Stop Control (`07.A`)** is not a standard countermeasure for arterial left-turn crashes (unsafe/unwarranted on unbalanced or high-speed roads), and **generic conventional signalization (`07.S`) without protected left-turn phasing** does not reliably solve opposing left-turn crashes and frequently increases rear-end crashes if unwarranted.
3. **Antecedent logic:** Broadly admits `07.A` and `07.S` from bare `H(T=left turn) AND H(I=yes)` without protected-phasing pairing, MUTCD warrants, balanced volumes, or speed limits — admitting interventions a traffic engineer would actively reject on arterials — while hard `I=yes` blocks corridor/midblock median conversions.
4. **Family/variant mapping:** Wrongly lumps roundabout (`07.R`) with AWSC (`07.A`) and unprotected signalization (`07.S`) while completely omitting the flagship left-turn intersection conversions in US practice: **RCUT / J-turn / Michigan Left / indirect left-turn intersections**.
5. **Provenance credibility:** Overclaimed as a single `G1D` edge — NCHRP 1111 Ch. 10 does not endorse unqualified AWSC or unprotected signalization as general left-turn crash countermeasures (unverified).
6. **False-exclusion risk:** **High** — omits RCUT/J-turn, indirect left turns, raised medians/directional median openings, and midblock/driveway left-turn conversions (`I=no` → A1).
7. **Concrete fix:** Remove `07.A` from general left-turn admission (restrict to low-speed, balanced-volume minor intersections), require `07.S` to be paired with MUTCD warrants + protected left-turn phasing (`06.P`), and add RCUT/J-turn/indirect-left-turn conversion variants.

#### R17 — Prevent outward departure or support initial recovery
- **Antecedent / Admission:** `H(T=run off road) AND H(I=no)` → `MC-08 PA` (`08.R`, `08.D`, `08.S`)
1. **Verdict:** `questionable`
2. **Plausibility:** Shoulder/edgeline rumble strips, enhanced edge/curve delineation, paved shoulders, and SafetyEdge are textbook FHWA Proven Safety Countermeasures for preventing roadway departures and enabling initial recovery.
3. **Antecedent logic:** **Too narrow on both `I=no` and `T=run off road`**. Hard `H(I=no)` drops all intersection-area ROR crashes (`I=yes` — e.g., T-intersection overruns, curved intersection approaches) into an A1 black hole; requiring `T=run off road` (with no `T=fixed object` companion) excludes departure prevention for fixed-object crashes. Missing: right vs. left departure direction, tangent vs. horizontal curve, rural vs. urban curbed cross-section (rumble strips/SafetyEdge/shoulders do not apply on urban curbed streets), speed, and wet-surface condition.
4. **Family/variant mapping:** `08.D` lumps curve-only `"chevron alignment sign"` with tangent `"wider edge line"`; critically, `08.R` **negatively bans `"centerline"` and `"combined centerline"` rumble strips**, blocking left-side departure prevention and combined rumble packages!
5. **Provenance credibility:** `G1D` (NCHRP 1111 Ch. 10) credibly supports roadway-departure prevention via rumble strips, delineation, and shoulders at topic level (unverified).
6. **False-exclusion risk:** **High** — drops `T=run off road, I=yes` into A1, excludes `T=fixed object` from departure prevention, bans centerline/combined rumble strips, and omits HFST, horizontal curve warning/realignment/superelevation, and lighting.
7. **Concrete fix:** Extend `MC-08` (with curve/delineation scope) to `I=yes` intersection approaches and to `T=fixed object`, remove `"centerline"`/`"combined centerline"` from `08.R` negatives (or add centerline-rumble variant), split curve treatments (`chevrons`, HFST, curve warning) from tangent edge treatments, and gate out urban curbed streets.

#### R18 — Reduce roadside hazard exposure after departure
- **Antecedent / Admission:** `H(T=run off road) AND H(I=no)` → `MC-09 PA` (`09.O`, `09.C`, `09.B`, `09.S`)
1. **Verdict:** `questionable`
2. **Plausibility:** Applying the forgiving-roadside framework (removing/relocating hazards, widening clear zones/flattening slopes, breakaway supports, and shielding unremovable hazards) directly reduces run-off-road crash severity.
3. **Antecedent logic:** Hard `H(I=no)` creates an A1 black hole for `T=run off road, I=yes` (vehicles departing intersection approaches into ditches, poles, or trees). Missing: right vs. left/median departure, presence of a reachable hazard or steep slope, operating speed, existing clear-zone/barrier state, and urban ROW constraints.
4. **Family/variant mapping:** Flatly lumps all four AASHTO Roadside Design Guide tiers as equal `PA` variants — treating **last-resort shielding (`09.S` guardrail/barrier, which introduces a closer fixed object and can *increase* total crashes)** equally with hazard removal (`09.O`) and clear-zone flattening (`09.C`). Also negatively bans `"median barrier"` and `"median crossover"` despite left-side median departures!
5. **Provenance credibility:** `G1D` (NCHRP 1111 Ch. 10) plausibly covers roadside recovery/mitigation for ROR crashes at topic level (unverified), but AASHTO/NCHRP guidance strictly enforces the hierarchy of remove → flatten → breakaway → shield.
6. **False-exclusion risk:** **High** — `H(I=no)` drops all `I=yes` ROR crashes into A1, and `MC-09` negatives exclude median cable/concrete barriers for left-side departures on divided highways.
7. **Concrete fix:** Allow `MC-09` at `I=yes` intersection-area departures, order/gate `09.S` (shielding) explicitly behind non-feasibility of `09.O`/`09.C`/`09.B` with barrier-warrant review, and add a median-barrier variant for divided-highway left departures.

#### R19 — Examine the roadside object-impact mechanism
- **Antecedent / Admission:** `H(T=fixed object) AND H(I=no)` → `MC-09 RC` (`09.O`, `09.C`, `09.B`, `09.S`)
1. **Verdict:** `clearly-wrong`
2. **Plausibility:** Roadside hazard mitigation is plausible for fixed-object crashes, **but** treating `fixed object` solely as a post-departure roadside-hardware problem while excluding departure prevention (`MC-08`) contradicts crash mechanics — nearly every roadside fixed-object crash starts as a roadway departure, and keeping vehicles on the road (rumble strips, chevrons, shoulders, HFST) is the primary intervention pillar.
3. **Antecedent logic:** Three major errors: (a) hard `H(I=no)` forces 100% of intersection-area fixed-object crashes (`I=yes` — signal poles, luminaires, intersection utility poles, trees, raised islands) into an **A1 black hole**; (b) no companion rule admits `MC-08` for `T=fixed object`; (c) uniquely assigning **`RC` (`recommended-candidate`)** without knowing *what object was struck* (which is frequently an *existing guardrail, crash cushion, curb, or median barrier*!) is unsafe and logically backwards.
4. **Family/variant mapping:** Same flat AASHTO-hierarchy violation as R18 (guardrail `09.S` lumped equally with removal `09.O` under an elevated `RC` label!) plus negative exclusion of `"median barrier"`.
5. **Provenance credibility:** `G1D` plausibly covers fixed-object roadside mitigation at topic level (unverified), but the sole `RC` elevation is explicitly `Tier A` and contradicts the pilot's own cautious PA discipline; excluding `MC-08` contradicts FHWA Roadway Departure safety practice.
6. **False-exclusion risk:** **High** — eliminates all departure-prevention countermeasures (`MC-08`: rumble strips, wider edge lines, chevrons, paved shoulders, SafetyEdge), HFST, curve warning, lighting, and median barriers for `T=fixed object`, and drops all `T=fixed object, I=yes` crashes into A1.
7. **Concrete fix:** Demote R19 from `RC` to `PA`, remove the hard `I=no` restriction (covering signal/utility poles and intersection objects), add a companion rule admitting `MC-08` (+ HFST/curve warning/lighting) for `T=fixed object`, and require object-identity verification before admitting `09.S` shielding.

#### R20 — Segment lane separation and merge continuity
- **Antecedent / Admission:** `H(T=sideswipe) AND H(I=no)` → `MC-10 PA` (`10.D`, `10.L`, `10.M`)
1. **Verdict:** `clearly-wrong`
2. **Plausibility:** Same-direction lane delineation and ramp-merge auxiliary lanes are plausible on multilane highways/freeways, **but** `T=sideswipe` conflates two completely different crash mechanics: **same-direction sideswipe** (multilane) and **opposite-direction sideswipe** (2-lane undivided centerline crossover — essentially a glancing head-on crash). Applying broken white lane lines and freeway ramp auxiliary lanes to opposite-direction sideswipes on 2-lane roads does not follow mechanistically.
3. **Antecedent logic:** Too broad for multilane/freeway variants (`10.D`, `10.M` fire on 2-lane undivided roads with zero same-direction lanes or ramps!) and fatally blind to sideswipe direction, number of lanes, functional class (freeway vs. arterial vs. 2-lane rural), parked-vehicle/dooring context, and turning-vehicle avoidance swerves.
4. **Family/variant mapping:** Seriously broken: (a) explicitly puts `"opposing traffic"`, `"centerline"`, `"yellow line"`, and `"median barrier"` in negative keywords; (b) `10.L` invents a non-standard same-direction treatment (`"painted buffer between traffic lanes"` — verify MUTCD, painted buffers are for bike lanes or opposing flush medians, not adjacent general-purpose same-direction lanes!) and promotes blanket `"widen travel lane"` (which on urban/suburban arterials often increases speeds and crashes!); (c) negatively bans `"road diet"` and `"shoulder widening"`.
5. **Provenance credibility:** Honestly rated `Tier A` (not overclaimed), reflecting that this encoding was invented without standard crash-subtype grounding.
6. **False-exclusion risk:** **High** — completely excludes all opposite-direction sideswipe countermeasures (centerline rumble strips, wider yellow centerlines, median barriers, passing restrictions), excludes road diets and turn lanes/TWLTLs (for swerves around stopped turning cars on 4-lane undivided streets), and excludes shoulder widening.
7. **Concrete fix:** Split `sideswipe` into `same-direction` and `opposite-direction` (admitting centerline rumble strips, yellow centerline widening, and median barriers for opposing), gate `10.M` strictly to freeway/interchange ramps, remove `"painted buffer between traffic lanes"` and blanket urban lane widening from `10.L`, and unban road diets/shoulders.

#### R21 — Intersection turning-path and receiving-lane alignment
- **Antecedent / Admission:** `H(T=sideswipe) AND H(I=yes)` → `MC-10 PA` (`10.I`)
1. **Verdict:** `questionable`
2. **Plausibility:** Dotted lane extensions, turn guide lines, and receiving-lane realignment plausibly mitigate adjacent-vehicle encroachment inside skewed intersections or dual-turn lanes.
3. **Antecedent logic:** Too broad in admitting dual-turn/offset intersection guidance at single-lane intersections, yet far too narrow in mechanism: most intersection-related sideswipes occur on the **approach** (late lane changes to avoid shared-lane turning queues, surprise drop/trap lanes, short turn-bay spillback) rather than inside the intersection box. Missing: number of lanes, dual-turn presence, intersection skew, and sideswipe direction.
4. **Family/variant mapping:** `10.I` is readable for internal intersection guidance, but omits overhead/advance lane-use control signs (`R3-5`/`R3-8`) and pavement arrows for trap lanes/lane drops, while `X05` blocks approach lane delineation (`10.D`) and merge lanes (`10.M`).
5. **Provenance credibility:** Honestly disclosed as `Tier A` (not overclaimed).
6. **False-exclusion risk:** **High** — excludes exclusive turn lanes/storage extensions (`MC-06`), lane-use control signing/arrows, approach lane markings (`10.D` blocked by `X05`), protected dual-turn phasing, and opposing-turn centerline channelization.
7. **Concrete fix:** Gate `10.I` to multilane/dual-turn/offset intersections, add lane-use control signing/arrows, allow approach lane markings (`10.D`) at `I=yes`, and add a companion rule admitting `MC-06` (`06.L`/`06.R` turn lanes/storage) for intersection-approach sideswipes.

#### R22 — Longitudinal bicycle travel-space separation
- **Antecedent / Admission:** `H(T=vehicle/bicycle) AND H(I=no)` → `MC-11 PA` (`11.M`, `11.B`, `11.P`)
1. **Verdict:** `questionable`
2. **Plausibility:** Allocating dedicated bicycle space (marked, buffered, or physically separated bike lanes) directly reduces routine longitudinal motor-vehicle overtaking and encroachment exposure on roadway segments.
3. **Antecedent logic:** Missing essential FHWA Bikeway Selection Guide variables — operating speed, AADT, rural vs. urban cross-section, on-street parking (door-zone hazard), and driveway density (where separated cycle tracks `11.P` can introduce driveway-turning blind spots). Also, hard `H(I=no)` + `X05` severs corridor bikeways from intersection approaches (`I=yes`), and fails to cover midblock trail/driveway crossings.
4. **Family/variant mapping:** Lumps painted conventional bike lanes (`11.M`, generally limited to `≤25–30 mph` low-ADT streets) flatly with physically separated cycle tracks (`11.P`, high-speed/high-volume urban streets). Critically, `11.P` **negatively bans `"shared use path"`** — excluding sidepaths/multi-use trails, one of the highest-impact rural/suburban bicycle separation countermeasures!
5. **Provenance credibility:** `G2B` (BIKESAFE) credibly covers bike lanes, buffered lanes, and separated facilities at topic level (unverified), but BIKESAFE also emphasizes paved shoulders, shared-use paths, lighting, and road diets — all excluded here.
6. **False-exclusion risk:** **High** — excludes shared-use paths (explicit negative keyword!), paved shoulders (critical for rural overtaking crashes), road diets (blocked as compound/absent), corridor lighting, and speed management.
7. **Concrete fix:** Remove `"shared use path"` from `11.P` negatives (add as variant), add paved shoulders for rural segments and roadway lighting/speed management companions, and gate `11.M` vs. `11.B` vs. `11.P` by speed, AADT, and urban/rural context.

#### R23 — Bicycle signal separation
- **Antecedent / Admission:** `H(T=vehicle/bicycle) AND H(I=yes) AND H(C=signal)` → `MC-12 PA` (`12.P`)
1. **Verdict:** `questionable`
2. **Plausibility:** Temporal separation at signalized intersections (protected/exclusive bicycle phases, leading bicycle intervals) directly mitigates right-hook and permissive-left-hook collisions between turning motor vehicles and through cyclists.
3. **Antecedent logic:** Antecedent is well-scoped for signalized bicycle conflicts, though it misses turning-vehicle involvement, presence of a dedicated/separated bicycle facility (MUTCD Part 4 bicycle-signal provisions — verify exact edition/section — require separating bikes from conflicting motor movements rather than mixed-traffic lanes), and RTOR/permissive-left permissions.
4. **Family/variant mapping:** Unlike `MC-02` (which split `02.L` LPI and `02.E` Exclusive), `12.P` collapses **Leading Bicycle Interval (LBI)** (small head start with concurrent turns afterward) and **Exclusive/Protected Bicycle Signal Phase** (full temporal separation requiring bicycle signal faces and turn prohibition) into a single variant — and **negatively excludes `"bicycle detection only"`**, blocking loop/video bike detection needed to actuate green/clearance times!
5. **Provenance credibility:** `G2B` (BIKESAFE) plausibly supports bicycle signal separation at topic level (unverified), but omits required `S4` (MUTCD Part 4) bicycle-signal compliance review.
6. **False-exclusion risk:** **Medium** — excludes static No-RTOR (`06.Y` dead), protected vehicle left-turn phasing (`06.P`, prevents left-hooks), bicycle detection/clearance timing (actively banned in `12.P` negatives), signal conspicuity, and intersection lighting.
7. **Concrete fix:** Split `12.P` into LBI vs. exclusive/protected bicycle phase, add an `S4` MUTCD Part 4 bicycle-signal review rule (analogous to `X06`), unban bicycle detection/clearance timing, and admit `06.P` / No-RTOR companions for signalized bicycle crashes.

#### R24 — Bicycle crossing geometry and path guidance
- **Antecedent / Admission:** `H(T=vehicle/bicycle) AND H(I=yes)` → `MC-12 PA` (`12.G`, `12.M`)
1. **Verdict:** `clearly-wrong`
2. **Plausibility:** Corner protection islands, crossing setbacks, and green conflict markings are plausible across various intersection types, **but `"bicycle box"` / `"bike box"` and `"two stage bicycle turn box"` (`12.M`) are strictly signalized-intersection treatments** that rely on a red signal phase to queue cyclists ahead of stopped vehicles; recommending them at uncontrolled (`C=none-ish`) or TWSC (`C=stop`) intersections is operationally invalid and dangerous.
3. **Antecedent logic:** Firing `12.M` (including bike boxes and two-stage turn boxes) on bare `H(T=vehicle/bicycle) AND H(I=yes)` without `H(C=signal)` wrongly admits signal-only hardware across all stop-controlled and uncontrolled intersections! Also wrongly admits `"protected bicycle intersection"` (`12.G`, which requires separated approach bikeways) at rural/suburban sites with no bike infrastructure, while `I=yes` blocks midblock trail/bikeway crossings (`I=no`).
4. **Family/variant mapping:** `12.M` fatally lumps signal-only bike boxes / two-stage turn boxes with all-control green bicycle crossing markings; `12.G` lumps full civil protected-intersection reconstruction with minor crossing setbacks/refuges.
5. **Provenance credibility:** Overclaimed under `G2B` (BIKESAFE) — neither BIKESAFE nor MUTCD (verify exact 11th Ed. / IA-18 provision) endorses bike boxes at unsignalized intersections.
6. **False-exclusion risk:** **Medium** — excludes intersection sight distance (`04.G`), curb-radius reduction, intersection lighting, approach bike lanes (`MC-11` blocked by `X05`), and active trail-crossing beacons (`RRFB`/`PHB` blocked by `X08`).
7. **Concrete fix:** Split `"bike box"` and `"two stage bicycle turn box"` out of `12.M` into a new signal-only rule (`H(C=signal)`), retain green conflict markings / setbacks / refuge islands for unsignalized & midblock trail crossings (removing hard `I=yes`), and add sight-distance and lighting companions.

---

## Section 4: Audit of Exclusion and Review Rules (`X01–X08`)

### 4.1 Summary Table (`X01–X08`)

| ID | Verdict | False-Excl Risk | One-Line Reason |
|---|---|---|---|
| **X01** | `questionable` | Medium | Soundly blocks `04.T` and `07.S` at signals, but wrongly hard-excludes `04.G` (permissive-left/RTOR sight distance), `07.A` (unwarranted signal-to-AWSC), and slip-lane RRFBs. |
| **X02** | `clearly-wrong` | High | Blanket-excludes `MC-01` (both RRFB and PHB!) at `C=stop`, ignoring that TWSC major-road crossings are uncontrolled — literally the primary MUTCD/STEP deployment site for RRFBs & PHBs. |
| **X03** | `reasonable` | Medium | Mechanistically sound to exclude existing-signal and existing-STOP modifications when neither exists, though dirty `C=none-ish` coding (upstream queues, YIELD, missing) adds residual risk. |
| **X04** | `clearly-wrong` | High | Hard-excludes `MC-06` (TWLTLs, driveway turn lanes, turn bans), `04.G` (driveway sight distance), and `MC-12` (midblock trail bike crossings) on all `I=no` segments, causing 9/17 A1 holes. |
| **X05** | `clearly-wrong` | High | Hard-excludes `MC-08` and `MC-09` (roadside poles, breakaway supports, T-intersection chevrons) at every `I=yes` crash, causing 8/17 A1 holes, and blocks approach lane markings & bike lanes. |
| **X06** | `reasonable` | Low | Best-crafted review rule: accurately reflects MUTCD RRFB controlled-approach restriction + roundabout/slip-lane exceptions, spares `01.H` (PHB), and avoids premature `P` on coarse schema. |
| **X07** | `reasonable` | Low | Sound, non-exclusionary HSM Part B existing-inventory requirement (`Q00`) with zero false-exclusion risk; limited only by the schema's lack of inventory fields. |
| **X08** | `questionable` | Medium | Sound for motor-vehicle-only tokens, but wrongly excludes `MC-01` (RRFB/PHB) and `MC-03` (refuge/crossing lighting) for `T=vehicle/bicycle` shared-use-path/trail crossings. |

### 4.2 Detailed Rule-by-Rule Entries (`X01–X08`)

#### X01 — Existing signal-control boundary
- **Antecedent / Excluded Scope:** `H(C=signal)` → excludes `MC-01` (ordinary admission), `04.T`, `04.G`, `07.A`, `07.S` (`mechanism-inapplicable`)
1. **Verdict:** `questionable`
2. **Plausibility:** Excluding existing-STOP-sign conspicuity (`04.T`) and installing a *new* signal (`07.S`) at an already-signalized intersection makes operational sense; however, sight-distance clearing (`04.G`) and unwarranted-signal-to-AWSC conversion (`07.A`) *are* valid at signals.
3. **Antecedent logic:** Too broad in excluded scope on `H(C=signal)`. Wrongly excludes (a) `04.G` for permissive-left and right-turn-on-red sight obstructions, (b) `07.A` for removing/converting low-volume unwarranted traffic signals to AWSC (a documented safety countermeasure), and (c) `01.W` RRFBs on free-flow channelized right-turn slip lanes at signalized intersections (X01 cites X06 in prose, but no rule admits the exception).
4. **Family/variant mapping:** Appropriately spares `07.R` (signal-to-roundabout conversion), but over-prunes `04.G`, `07.A`, and channelized-slip-lane `01.W`.
5. **Provenance credibility:** `G2U` and `G1D` do not prohibit sight-distance improvements or unwarranted-signal conversion at signals; `Tier A` is honestly noted for pilot boundaries.
6. **False-exclusion risk:** **Medium** — blocks signalized permissive-left/RTOR sight-distance work, signal-to-AWSC conversion, and slip-lane RRFBs.
7. **Concrete fix:** Remove `04.G` and `07.A` from X01's hard exclusion (reclassify `07.A` at signals as conditional unwarranted-signal review), and add an exception-admission path for channelized right-turn slip lanes (`01.W`).

#### X02 — Existing stop-control boundary
- **Antecedent / Excluded Scope:** `H(C=stop)` → excludes `MC-01` (ordinary admission), `MC-02`, `04.S`, `MC-05`, `06.P`, `12.P` (`mechanism-inapplicable`)
1. **Verdict:** `clearly-wrong`
2. **Plausibility:** Excluding existing-signal modifications (`MC-02`, `04.S`, `MC-05`, `06.P`, `12.P`) when no signal exists is completely sound. **However, blanket-excluding `MC-01` (`01.W` RRFB and `01.H` PHB) whenever `C=stop` is a severe traffic-engineering error:** `C=stop` collapses TWSC and AWSC, and at a TWSC intersection the **major-road crossing is uncontrolled** — literally the single most common, standard application for RRFBs and PHBs!
3. **Antecedent logic:** Because crash databases routinely code arterial-vs.-side-street TWSC intersections as `I=yes, C=stop`, X02 (plus R01's `C=none-ish`) systematically wipes out both RRFB and PHB at uncontrolled arterial crossings of side streets!
4. **Family/variant mapping:** Wrongly lumps `MC-01` (specifically designed for uncontrolled major-road crossings at TWSC!) with existing-signal-only treatments (`MC-02, 04.S, MC-05, 06.P, 12.P`).
5. **Provenance credibility:** Directly contradicts FHWA STEP (`G2U`) and MUTCD Part 4 (`S4`, verify exact section), which explicitly allow RRFBs and PHBs across uncontrolled major approaches at TWSC intersections (the MUTCD restriction targets approaches *controlled by* STOP/YIELD/signal, not the intersection generally).
6. **False-exclusion risk:** **High** — eliminates two of the highest-impact pedestrian crossing countermeasures (`01.W` RRFB, `01.H` PHB) across a huge proportion of real-world urban/suburban arterial pedestrian crashes.
7. **Concrete fix:** Remove `MC-01` from X02's hard exclusion (restrict `MC-01` exclusion strictly to `approach_control=stop|awsc`), and allow R01 to fire conditionally on `C=stop` with a TWSC major-road verification check via `X06`/`Q01`.

#### X03 — Residual non-signal control boundary
- **Antecedent / Excluded Scope:** `H(C=none-ish)` → excludes `MC-02`, `04.S`, `04.T`, `MC-05`, `06.P`, `12.P` (`mechanism-inapplicable`)
1. **Verdict:** `reasonable`
2. **Plausibility:** Where neither a signal nor a STOP sign governs the site, modifications to *existing* signals (`MC-02, 04.S, MC-05, 06.P, 12.P`) or *existing* STOP signs (`04.T`) are genuinely inapplicable, while new-control conversions (`MC-07`) and uncontrolled crossing treatments (`R01`) are properly preserved.
3. **Antecedent logic:** Sound relative to the schema's control partition, with one **main caveat**: `C=none-ish` is defined as a dirty residual category (may include YIELD, flashing beacons, missing/other control, or police-coded "No Control" upstream of a signal queue), so hard-excluding approach-control treatments on `I=no, C=none-ish` can occasionally suppress upstream-queue signal treatments.
4. **Family/variant mapping:** Cleanly targets only existing-signal and existing-STOP modifications while leaving `MC-07` conversion and `MC-01` intact.
5. **Provenance credibility:** Honestly discloses `Tier A` for the residual-category interpretation alongside `G1D/G2P/G2B`.
6. **False-exclusion risk:** **Medium** — low when `C=none-ish` truly means uncontrolled, but rises to medium on real crash data where upstream signal-approach rear-ends are coded `No Control` (`I=no, C=none-ish` → A1).
7. **Concrete fix:** Replace `C=none-ish` with explicit `uncontrolled`, `yield`, `roundabout`, and `other/unknown` control values so X03 excludes existing-signal/STOP edits only on verified non-signal/non-stop sites.

#### X04 — Non-intersection diagnostic boundary
- **Antecedent / Excluded Scope:** `H(I=no)` → excludes `MC-02`, `04.G`, `MC-06`, `MC-07`, `10.I`, `MC-12` (`mechanism-inapplicable`)
1. **Verdict:** `clearly-wrong`
2. **Plausibility:** In police crash data, `I=no` includes **all commercial/residential driveways, midblock access points, and midblock trail crossings** — where turn lanes, TWLTLs (`06.L`), turn bans/median closures (`06.X`/`06.Y`), driveway sight-distance clearance (`04.G`), and midblock bicycle trail crossing geometry/markings (`12.G`/`12.M`) are core primary countermeasures!
3. **Antecedent logic:** Over-aggressive hard boundary that contradicts `06.L`'s own TWLTL keyword and single-handedly causes **9 of the 17 A1 black-hole cells** (`angle & I=no`, `left turn & I=no`, `rear end & I=no & none-ish`).
4. **Family/variant mapping:** Wrongly lumps strictly-intersection-box treatments (`10.I`, `07.A`/`07.R` at midblock non-junctions) together with corridor/driveway treatments (`MC-06`, `04.G`, `12.G`/`12.M`).
5. **Provenance credibility:** Contradicts NCHRP 1111, HSM access-management guidance, and BIKESAFE trail-crossing practice; `Tier A` pilot wall goes directly against safety mechanics.
6. **False-exclusion risk:** **High** — massive direct driver of A1 abstention and catastrophic false exclusion for midblock/driveway rear-end, left-turn, angle, and bicycle crossing crashes.
7. **Concrete fix:** Remove `MC-06` (`06.L`, `06.R`, `06.X`, `06.Y`), `04.G`, and `12.G`/`12.M` from X04's hard exclusion; split `I` into `intersection | driveway/access | midblock_crossing | pure_segment` so driveway and trail crossings remain reachable.

#### X05 — Intersection-related diagnostic boundary
- **Antecedent / Excluded Scope:** `H(I=yes)` → excludes `MC-08`, `MC-09`, `10.D`, `10.L`, `10.M`, `MC-11` (`mechanism-inapplicable`)
1. **Verdict:** `clearly-wrong`
2. **Plausibility:** Vehicles routinely run off the road and strike fixed objects (signal poles, luminaire supports, utility poles, trees, raised islands, bridge piers) within intersection influence areas (`I=yes`), making breakaway supports (`09.B`), pole relocation (`09.O`), crash cushions (`09.S`), T-intersection chevrons (`08.D`), and approach delineation/shoulders (`08.D`/`08.S`) essential intersection-area treatments. Likewise, approach lane markings (`10.D`), ramp/merge lanes (`10.M`), and corridor bike lanes (`MC-11`) operate right into intersections.
3. **Antecedent logic:** Hard `H(I=yes)` boundary single-handedly causes **8 of the 17 A1 black-hole cells** (`run off road & I=yes` and `fixed object & I=yes` across all controls!) and blocks approach-level lane and bikeway treatments.
4. **Family/variant mapping:** Excessively broad exclusion sweeps out entire families (`MC-08`, `MC-09`, `MC-11`) rather than excluding only segment-only sub-variants (e.g., shoulder rumble strips through urban curbed intersections).
5. **Provenance credibility:** Neither `G1D` (NCHRP 1111) nor `G2B` (BIKESAFE) prohibits roadside-hazard mitigation, T-intersection chevrons, approach lane lines, or bike lanes at intersection-related crashes (`Tier A` pilot wall).
6. **False-exclusion risk:** **High** — forces 100% of intersection-area `run off road` and `fixed object` crashes into A1 abstention and blocks approach lane/merge/bikeway countermeasures.
7. **Concrete fix:** Remove `MC-09`, `08.D`, `10.D`, `10.M`, and `MC-11` from X05; replace X05 with narrow, sub-variant physical exclusions only where genuinely inapplicable (e.g., longitudinal shoulder rumble strips inside a curbed intersection box).

#### X06 — RRFB standard restriction and exception review
- **Antecedent / Affected Scope:** `H(T=vehicle/pedestrian)` → `MC-01`, variant `01.W` exclusively (`prohibited-by-standard` only after off-schema verification; otherwise `authority-review-pending`)
1. **Verdict:** `reasonable`
2. **Plausibility:** Accurately reflects MUTCD Part 4 RRFB deployment restrictions (verify exact 11th Ed. / IA-21 section and state adoption): RRFBs are prohibited on approaches controlled by YIELD, STOP, signals, or PHBs, **with explicit exceptions** for qualifying roundabout approaches/departures and free-flow turn lanes separated by a channelizing island.
3. **Antecedent logic:** Wisely refuses to emit a final `P` (prohibited) from the coarse schema alone, avoiding false legal prohibitions when approach-level control is unknown. **Main missing pieces:** (a) no executable admission path lets X06's roundabout or channelized-turn-lane exceptions actually survive `R01`/`X01`/`X02`; (b) no parallel `Tier S` compliance-review rules exist for `01.H` (PHB), `07.S` (traffic signals), `07.A` (AWSC), or `12.P` (bicycle signals).
4. **Family/variant mapping:** Exemplarily confines the restriction to `01.W` and explicitly protects `01.H` (PHB) from inheriting RRFB rules.
5. **Provenance credibility:** `S4` (MUTCD Part 4) is genuinely the right authority tier and topic; edition, exact section number, and state-level adoption remain properly flagged as unverified.
6. **False-exclusion risk:** **Low** — X06 itself never falsely excludes on the current schema; the real RRFB false exclusions come from `X02` and `R01`.
7. **Concrete fix:** Verify exact adopted MUTCD edition/section (e.g., 11th Ed. / state supplement), wire an executable exception-admission path for channelized turn lanes and roundabout crossings, and replicate X06's pattern for PHB (`01.H`), signals (`07.S`), AWSC (`07.A`), and bike signals (`12.P`).

#### X07 — Existing-device and treatment inventory
- **Antecedent / Affected Scope:** `TRUE` (every positive admission) → `MC-01..MC-12` (`already-present-device unknown`, attaches `Q00`)
1. **Verdict:** `reasonable`
2. **Plausibility:** Verifying existing devices, geometry, and operating modes before recommending a new installation is foundational to HSM Part B diagnosis and prevents nonsensical duplicate or downgrade proposals.
3. **Antecedent logic:** Non-exclusionary by design (`Q00` review flag only). **Main limitation:** Because the input schema carries zero existing-device/geometry fields, X07 fires identically on 100% of admissions as a passive checklist disclaimer rather than filtering out already-present treatments (e.g., admitting AWSC at an existing AWSC).
4. **Family/variant mapping:** Appropriately spans all 12 families and explicitly highlights critical inventory checks (existing control form for `MC-07`, separation level for `MC-11`, protective function for `MC-09`).
5. **Provenance credibility:** `G1P` (HSM Part B, Ch. 5–6) credibly grounds existing-condition review as a process rule, and `Tier A` is honestly stated for the protocol wrapper.
6. **False-exclusion risk:** **Low** — carries zero exclusionary force.
7. **Concrete fix:** Retain X07 as a permanent non-exclusionary safeguard, and add optional schema fields for existing high-impact features (e.g., `existing_control_detail`, `existing_left_phasing`, `existing_turn_lane`, `existing_bike_facility`) so obvious duplicates can be flagged specifically.

#### X08 — Pedestrian crossing diagnostic boundary
- **Antecedent / Excluded Scope:** `H(T≠vehicle/pedestrian)` → excludes `MC-01`, `MC-02`, `MC-03` (`mechanism-inapplicable`)
1. **Verdict:** `questionable`
2. **Plausibility:** Excluding pedestrian-specific treatments (RRFB, PHB, LPI, ped scramble, crosswalk markings) makes strong common sense for the six motor-vehicle-only crash tokens (`rear end`, `angle`, `left turn`, `run off road`, `fixed object`, `sideswipe`). **However**, it fails for **`T=vehicle/bicycle`** at shared-use-path / trail crossings where RRFBs (`01.W`), PHBs (`01.H`), refuge islands (`03.R`), curb extensions (`03.G`), and crossing lighting (`03.L`) are standard, proven bicycle-crossing countermeasures!
3. **Antecedent logic:** `H(T≠vehicle/pedestrian)` over-excludes `T=vehicle/bicycle` from active crossing beacons/PHBs and crossing illumination while `MC-12` contains no equivalent variants, AND because `03.L` is the *only* lighting variant in the entire rule base, X08 locks all 7 non-pedestrian crash tokens out of lighting!
4. **Family/variant mapping:** Treating `MC-01` and `MC-03` as strictly pedestrian-only ignores shared-use pedestrian/bicycle crossing infrastructure (MUTCD, STEP, BIKESAFE).
5. **Provenance credibility:** `G2P`/`G2U` focus on pedestrians, so motor-vehicle exclusion is aligned, but excluding cyclists at trail crossings overlooks BIKESAFE/MUTCD shared-use-path practice (`Tier A` boundary).
6. **False-exclusion risk:** **Medium** — low for motor-vehicle-only crash tokens, but notable for `T=vehicle/bicycle` at unsignalized path/trail crossings and compounded by the complete absence of a general lighting family.
7. **Concrete fix:** Restrict X08's exclusion of `MC-01` and `03.R`/`03.L` to motor-vehicle-only crash tokens (exempting `T=vehicle/bicycle` trail/path crossings, or add active crossing warning/PHB/lighting variants to `MC-12` and a standalone general-lighting family).

---

## Section 5: Mechanism Family Grouping Audit (`MC-01–MC-12`) & Missing Mechanisms

### 5.1 Grouping Audit Table (`MC-01–MC-12`)

| Family | Verdict | Engineer Readability | Wrong Lumping / Splitting & Mapping Pitfalls |
|---|---|---|---|
| **MC-01** Active ped crossing warning/control (`01.W, 01.H`) | `questionable` | Moderate — mixes MUTCD *warning* with *regulatory stop control* | Lumps RRFB (`01.W`, yellow warning, no volume warrant) with PHB (`01.H`, red stop control, strict MUTCD warrant curves, 5–10× cost); negatively bans circular pedestrian flashing beacons; omits `R1-6` in-street signs. |
| **MC-02** Ped/turn temporal separation (`02.L, 02.E, 02.T`) | `questionable` | Good conceptually, awkward `02.T` boundary | Lumps low-delay LPI (`02.L`) with high-delay exclusive scramble (`02.E`); `02.T` negatively bans `"all day turn prohibition"`, splitting off static No-RTOR (`06.Y`, dead code); bans ped countdown/clearance/APS. |
| **MC-03** Ped crossing exposure & visibility (`03.R, 03.G, 03.M, 03.L`) | `questionable` | Fair-to-poor — grab-bag of civil geometry, paint, and electrical lighting | Lumps major construction (`03.R, 03.G`) with paint (`03.M`) and lighting (`03.L`); `03.M` conflates hazardous bare `"marked crosswalk"` with high-visibility markings while **negatively banning `"advance yield line"`**; `03.L` bans general intersection/roadway lighting; omits raised crosswalks and sidewalks. |
| **MC-04** Control & traffic recognition (`04.S, 04.T, 04.G`) | `questionable` | Moderate — mixes traffic-control hardware with geometric sightlines | Lumps signal/STOP-sign conspicuity (`04.S, 04.T`) with geometric sight-triangle clearance (`04.G`), forcing brittle exclusions (`X01–X04`); omits active advance flashers, LED STOP signs, YIELD conspicuity; `04.G` bans `"horizontal curve"` and `"stopping sight distance"`. |
| **MC-05** Signal timing, progression & stopping (`05.C, 05.Y, 05.D`) | `reasonable` | High — cohesive signal-approach operations family | Minor issues: `05.C` `"retime traffic signals"` is overly generic; `05.Y` pairs yellow change with all-red clearance (primarily an *angle* treatment, yet MC-05 never fires for `angle`); `05.D` needs `≥45 mph` speed scoping. |
| **MC-06** Turning separation, storage & restriction (`06.P, 06.L, 06.R, 06.X, 06.Y`) | `questionable` | Mixed — bundles signal phasing, geometric bays, corridor TWLTL, and turn bans | Stuffs corridor `"two way left turn lane"` into `06.L` despite `X04` blocking `I=no`; **`06.Y` (right-turn restriction / No-RTOR) is completely unreachable dead code**; `06.P` negatively bans `"flashing yellow arrow"` and `"protected permissive"`; omits split phasing and positive-offset left lanes. |
| **MC-07** Intersection geometry & control conversion (`07.R, 07.A, 07.S`) | `clearly-wrong` | Poor — equates geometric safety transformation with warrant-gated signalization | Dangerously lumps modern roundabout (`07.R`) with AWSC (`07.A`, balanced low-speed only) and conventional traffic signal (`07.S`, warrant-gated, can *increase* rear-ends); omits **RCUT/J-turn**, **TWSC/YIELD installation**, indirect lefts, and signal removal. |
| **MC-08** Roadway-edge departure prevention (`08.R, 08.D, 08.S`) | `reasonable` | High — recognizable "Keep Vehicles on the Roadway" pillar | `08.R` **negatively bans `"centerline"` and `"combined centerline"` rumble strips** (blocking left-side departures and combined packages); `08.D` lumps curve-only chevrons with tangent edge lines; omits HFST and curve warning/realignment. |
| **MC-09** Roadside recovery & object mitigation (`09.O, 09.C, 09.B, 09.S`) | `questionable` | Familiar umbrella, unsafe flat presentation | Flattens the **AASHTO Roadside Design Guide hierarchy** by equating last-resort guardrail shielding (`09.S`, adds a closer fixed object!) with hazard removal (`09.O`) and slope flattening (`09.C`); negatively bans `"median barrier"` and `"median crossover"`. |
| **MC-10** Lateral path separation & continuity (`10.D, 10.L, 10.M, 10.I`) | `clearly-wrong` | Confusing & non-standard | Bans opposing-direction/centerline/median treatments while conflating opposite-direction sideswipes; invents non-standard `"painted buffer between traffic lanes"`; promotes blanket `"widen travel lane"` while banning `"road diet"` & `"shoulder widening"`; mixes freeway ramp aux lanes (`10.M`) with intersection turn guides (`10.I`). |
| **MC-11** Longitudinal bike space (`11.M, 11.B, 11.P`) | `questionable` | Clear continuum conceptually, unsafe without speed/ADT gating | Lumps painted bike lanes (`11.M`, low-speed only) with cycle tracks (`11.P`); `11.P` **negatively bans `"shared use path"`** (sidepaths/trails); omits paved shoulders (rural highways) and road diets. |
| **MC-12** Bike intersection separation & guidance (`12.P, 12.G, 12.M`) | `questionable` | Moderate — mixes signal-only and all-control devices inside `12.M` | `12.M` fatally lumps signal-only `"bike box"` & `"two stage bicycle turn box"` with all-control green crossing paint; `12.P` collapses LBI with exclusive bike phase and bans `"bicycle detection only"`; `12.G` lumps full protected intersections with setbacks; omits trail-crossing beacons. |

*MC Grouping Totals:* `2 reasonable` (`MC-05, MC-08`), `8 questionable` (`MC-01, MC-02, MC-03, MC-04, MC-06, MC-09, MC-11, MC-12`), `2 clearly-wrong` (`MC-07, MC-10`).

### 5.2 Missing Mechanism Families — Relevance Given the 8 Crash Tokens

| Missing Mechanism / Family | Priority (for the 8 Tokens) | Impacted Tokens & Engineering Justification |
|---|---|---|
| **General Roadway & Intersection Lighting** | **Critical** | `vehicle/pedestrian`, `vehicle/bicycle`, `angle`, `left turn`, `rear end`, `run off road`, `fixed object`. Flagship FHWA PSC; nighttime crashes account for ~half of fatalities. Currently `03.L` bans general intersection/roadway lighting and `X08` blocks all non-ped tokens. |
| **Speed Management, Traffic Calming & Road Diets** | **Critical** | All 8 tokens. 4-to-3 road diets, raised crosswalks/intersections, speed humps/tables, speed feedback signs, speed limit setting, speed cameras, VSL. Currently `"road diet"`, `"speed hump"`, `"speed feedback"` sit in negative keywords! |
| **Pavement Friction & Surface Treatments (HFST, Grooving)** | **Critical** | `run off road`, `fixed object`, `rear end`, `angle`. High-Friction Surface Treatment on curves and intersection approaches is a premier FHWA PSC for wet-road skidding and braking. Zero representation. |
| **Centerline Rumble Strips, Median Barriers & Opposing Separation** | **Critical** | `sideswipe` (opposing-direction), `run off road` (left-side/median crossover), plus missing `head on` token. FHWA PSC pillars actively banned by `08.R`, `09.S`, and `MC-10` negative keywords! |
| **Driveway / Access Management & Alternative Intersections (RCUT / Raised Medians)** | **Critical** | `left turn`, `angle`, `rear end`, `vehicle/pedestrian`, `vehicle/bicycle`. RCUT (J-turn), raised medians, directional median openings, driveway consolidation/spacing — core treatments for arterial `I=no` and rural expressway intersections. |
| **Pedestrian Longitudinal Facilities & Advance Yield Control** | **Critical** | `vehicle/pedestrian`. Sidewalks, walkways, paved shoulders (walking-along-roadway crashes), and advance yield lines/signs (`R1-5`, actively banned in `03.M`). |
| **Horizontal Curve Geometry & Dynamic Warning** | **High** | `run off road`, `fixed object`. Curve realignment, superelevation, widening, advisory speed signs (`W1-1`/`W1-2`), dynamic curve warning systems (only passive chevrons exist in `08.D`). |
| **Active Intersection Warning & Automated Enforcement** | **High** | `angle`, `rear end`. Overhead intersection beacons, LED STOP signs, "Prepare to Stop When Flashing" advance flashers, transverse rumble strips (banned in `MC-08`), red-light running cameras. |
| **Basic Uncontrolled-Intersection Control & Signal Upgrades** | **High** | `angle`, `left turn`, `vehicle/pedestrian`, `vehicle/bicycle`. Installing TWSC / YIELD / `W2-1` warning signs; FYA/PPLT (banned in `06.P`); split phasing; positive-offset left-turn lanes; ped countdown/APS/walk timing; bike detection (banned in `12.P`). |
| **Shared-Use Paths & Rural Paved Shoulders for Bicycles** | **High** | `vehicle/bicycle`. Shared-use paths are explicitly banned in `11.P`, and paved shoulders (`08.S`) are unreachable for bicycle crashes. |
| **Transit-Interface Treatments** | **Moderate** | `vehicle/pedestrian`, `rear end`, `sideswipe`. Bus-stop relocation (near-side to far-side), boarding islands, transit queue jumps — relevant for urban bus-crossing crashes, secondary to gaps above. |
| **Work-Zone Temporary Traffic Control** | **Low** (given schema) | Out of scope without a `work_zone` input flag; governed separately by MUTCD Part 6. |
| **Impairment / Behavioral / Enforcement Programs** | **Low** (for engineering gate) | Behavioral/DUI/education programs lie outside an engineering CMF gate (engineering addresses impaired-driver outcomes via lighting, rumble strips, and forgiving roadsides). |

---

## Section 6: Diagnosis Patterns (`DP-01–DP-06`) & Systemic Design Flaws

### 6.1 Brief Audit of Diagnosis Patterns (`DP-01–DP-06`)
- **DP-01 (`vehicle/pedestrian`):** Conflates crossing, walking-along-roadway, driveway/backing, and turning conflicts; unconditional `R03` assumes every pedestrian crash is a crossing event, hiding walking-along-roadway blind spots.
- **DP-02 (`rear end`):** Wisely allows approach-control diagnosis when `I=no`, but fails to separate midblock driveway/turning rear-ends (`I=no, C=none-ish` → A1), TWSC major-road vs. minor-road rear-ends, freeway/congestion shockwaves, and wet-pavement braking.
- **DP-03 (`angle` / `left turn`):** Sensibly preserves separate rule tracks for `angle` and `left turn`, **but** hard-restricts both to `I=yes` (causing 8 A1 cells for midblock/driveway crashes), misses left-turn-across-path crashes coded as `angle`, and fails to connect signalized `angle` to `MC-05` (yellow/all-red/dilemma) or `MC-06` (protected lefts).
- **DP-04 (`run off road` / `fixed object`):** Structurally flawed in two ways: (1) locks both to `I=no` (8 A1 cells for intersection-area ROR/fixed-object crashes), and (2) disconnects `fixed object` from `MC-08` departure prevention despite fixed-object crashes initiating as departures.
- **DP-05 (`sideswipe`):** Structurally invalid as written because it ignores the primary safety division between **same-direction** and **opposite-direction** sideswipes (suppressing centerline/median treatments while applying multilane/freeway treatments to 2-lane roads).
- **DP-06 (`vehicle/bicycle`):** Overloads `I=yes/no` to split longitudinal vs. crossing conflicts — failing on midblock trail/driveway crossings (`I=no`), corridor bikeway continuity at intersections (`I=yes`), dooring, wrong-way riding, and rural highway overtaking.

### 6.2 Systemic Design Flaws
1. **Only 8 crash tokens:** Omits major real-world and CMF Clearinghouse crash types (`head on`, `overturn/rollover`, `animal`, `parked vehicle`, `backing`, `right turn`, `wet-road`, `nighttime/dark`, and `all/total crashes`), guaranteeing A1 abstention or input rejection on a large share of real safety queries.
2. **Zero severity, speed, volume (AADT), or lane-count antecedents:** Rules explicitly forbid reading `V` (severity) and have no access to speed, AADT, or lane count. In real traffic-safety engineering (STEP, Bikeway Selection Guide, MUTCD, AASHTO RDG), speed, lanes, and volume are **not** mere tie-breakers — they determine whether a treatment is safe or harmful (e.g., bare marked crosswalk on 4-lane 45 mph road; painted bike lane on high-speed arterial; dilemma-zone detection `<45 mph`; AWSC on unbalanced arterial; guardrail vs. clear zone).
3. **Dirty `C=none-ish` residual category (and unsplit `C=stop`):** Section 1.4 admits `C=none-ish` does *not* establish an uncontrolled site or absence of YIELD/other devices ([rules-blind-draft.md](rules-blind-draft.md)), yet R01, R10, R15, and X03 treat it as a hard logical boundary. Worse, `C=stop` collapses TWSC (uncontrolled major road) with AWSC (all-way stopped), breaking `X02`, `R05`, and `R11`.
4. **Hard `I=yes`/`I=no` boundary (`X04`, `X05`):** Enforcing rigid intersection-vs.-segment walls directly generates **16 of the 17 A1 grid holes** (`angle/left turn` at `I=no`, `run off road/fixed object` at `I=yes`) and breaks driveway access management, intersection roadside hardware, and corridor bikeway continuity.
5. **No existing-device / existing-geometry state:** Because the schema cannot represent existing turn lanes, phasing, AWSC vs. TWSC, bikeways, shoulders, or barriers, `X07` (`Q00`) is reduced to a universal disclaimer while the gate still emits duplicate or nonsensical candidates.
6. **Brittle exact-phrase keyword mapping (Section 8) & hostile negative keywords:** Requiring whole-name exact matches with only 12 closed terminal qualifiers, rejecting *all* compound treatments (`and`, `+`, `&`, `/`, `combined`, `package` — ubiquitous in the CMF Clearinghouse, e.g., `"shoulder and centerline rumble strips"` or `"4-to-3 road diet with bike lanes"`), and deploying over-broad negative keywords (`"advance yield line"`, `"shared use path"`, `"flashing yellow arrow"`, `"protected permissive"`, `"centerline"`, `"combined centerline"`, `"median barrier"`, `"road diet"`, `"intersection lighting only"`, `"bicycle detection only"`) guarantees massive mapping attrition (`33.3%` coverage, `55–58%` REF top-5 unmapped) on top of rule-logic attrition.
7. **`PA` default undermined by `R19` sole `RC`:** Defaulting to `PA` is appropriately humble for a 4-field schema, **but** granting `RC` uniquely to `R19` (`fixed object → MC-09`) breaks that discipline on one of the *most* ambiguous tokens (unknown struck object — potentially an existing guardrail or curb; flat guardrail lumping; zero departure prevention).
8. **Deductive self-audit bug (`06.Y` dead variant) & budget distortion:** The artificial `≤24` positive rules / `≤12` families cap drove unsafe lumping (`MC-03, MC-06, MC-07, MC-10`) while wasting two rules on identical outputs (`R14`/`R15` → `04.G`) and leaving variant `06.Y` (`"prohibit right turn on red"`) completely unreachable despite Section 7.3's claim that all variants are reachable ([L1246](rules-blind-draft.md)).

---

## Section 7: Top 10 Ranked Fixes & Transportation Expert Review Checklist

### 7.1 Top 10 Fixes Ranked by False-Exclusion & Safety Impact

1. **Dismantle the hard `I=yes`/`I=no` exclusion walls (`X04`, `X05`) and expand `I` to include driveways & midblock crossings:** Immediately eliminates 16/17 A1 black holes by restoring `MC-06`/`04.G`/`12.G`/`12.M` for driveways & midblock crossings (`I=no`) and `MC-08`/`MC-09`/`10.D`/`MC-11` for intersection-area departures, poles, and approaches (`I=yes`).
2. **Fix `X02` and `R01` for TWSC uncontrolled major-road crossings (and split `C=stop` into `TWSC` vs. `AWSC`, `C=none-ish` into `uncontrolled|yield|roundabout|other`):** Stops falsely excluding RRFBs (`01.W`) and PHBs (`01.H`) across uncontrolled major roads at TWSC intersections and enables X06's channelized-slip-lane and roundabout exceptions.
3. **Fix `R19` (`fixed object`): admit `MC-08` departure prevention, allow `I=yes`, and demote `R19` from `RC` to `PA`:** Stops excluding rumble strips, chevrons, shoulders, and HFST for fixed-object roadway departures, closes the intersection fixed-object A1 hole, and removes the indefensible sole `RC` elevation on guardrail-inclusive `MC-09`.
4. **Add the 5 highest-impact missing cross-cutting mechanism families:** (i) General roadway/intersection lighting, (ii) Pavement friction (HFST/resurfacing), (iii) Speed management / traffic calming / road diets, (iv) Centerline rumble strips & median barriers, and (v) Driveway access management / RCUT (J-turn) / sidewalks & shared-use paths.
5. **Fix signalized `angle` (`R08` gap) and `left turn` (`R12`/`06.P`/`R16`) logic:** Admit `MC-05` (`05.Y` yellow/all-red clearance, `05.D` dilemma zone) and `06.P` (protected left turn) for signalized `angle` crashes; remove blanket negative bans on FYA/permissive-to-PPLT in `06.P`; remove unqualified AWSC/unprotected signalization from `R16` and add RCUT/J-turn + TWSC/YIELD installation.
6. **Overhaul `R20` / `MC-10` (`sideswipe`):** Split `sideswipe` into `same-direction` vs. `opposite-direction` (admitting centerline rumble strips, yellow centerline widening, and median barriers for opposing); remove non-standard `"painted buffer between traffic lanes"` and blanket urban lane widening; gate `10.M` to freeway/interchange merges.
7. **Fix `R24` / `MC-12` (`vehicle/bicycle`):** Move signal-only `"bike box"` and `"two stage bicycle turn box"` out of bare `I=yes` into a signal-only rule (`H(C=signal)`), split LBI vs. exclusive bike phase in `12.P`, add `S4` bike-signal review, unban `"bicycle detection only"`, and exempt `vehicle/bicycle` trail crossings from `X08` (or add trail beacons to `MC-12`).
8. **Repair hostile negative keywords, dead variant `06.Y`, and brittle Section 8 compound/exact-phrase mapping:** Wire `06.Y` (static No-RTOR) into pedestrian, bicycle, and angle/turn screening; remove hostile negatives (`"advance yield line"`, `"shared use path"`, `"flashing yellow arrow"`, `"centerline"`, `"combined centerline"`, `"median barrier"`, `"road diet"`, `"intersection lighting only"`); allow multi-mechanism mapping of compound Clearinghouse packages rather than dropping them as `UNMAPPED_COMPOUND`.
9. **Add core engineering context fields (`speed`, `lanes`, `AADT`, `urban/rural`, `dark/wet`) to separate incompatible lumped variants:** Enables safe gating of `01.W` (RRFB) vs. `01.H` (PHB), bare `"marked crosswalk"` vs. high-visibility/enhanced crossings (`03.M`), `11.M` vs. `11.P` bikeways, `05.D` (`≥45 mph`) dilemma zone, and `07.R` vs. `07.A` vs. `07.S` conversions.
10. **Enforce AASHTO Roadside Design Guide hierarchy (`MC-09`) and expand crash-token vocabulary:** Separate last-resort shielding (`09.S`) from hazard removal/clear-zone (`09.O`/`09.C`) with barrier-warrant flags; expand crash tokens beyond 8 to include `head on`, `overturn/rollover`, `right turn`, `parked vehicle`, `backing`, `wet`, `nighttime`, and `all/total`.

### 7.2 Checklist for Transportation-Safety Expert Review (Check First)
1. **Verify Jurisdictional Standards First:** Confirm governing MUTCD edition (2023 11th Ed. vs. state-adopted 2009 MUTCD + Interim Approvals, e.g., MdMUTCD for Maryland SHA) for RRFB (`X06`), PHB (`01.H`), bike signals (`12.P`), bike boxes (`12.M`), AWSC (`07.A`), and traffic signal warrants (`07.S`).
2. **Disposition the 7 `Clearly-Wrong` Rules Before Anything Else:** Review `R16`, `R19`, `R20`, `R24`, `X02`, `X04`, `X05` — confirm whether each should be rewritten, split, or retired.
3. **Verify Primary Source Edges (`20/24` provisional + `4/24` Tier A):** Spot-check NCHRP Research Report 1111 Ch. 10 (`R06–R19`), PEDSAFE (`R01–R03`), BIKESAFE (`R22–R24`), and FHWA STEP (`R01, R03`) at the exact branch/cell level — especially where the draft omits speed/volume/lane prerequisites.
4. **Audit Safety-Critical Negative Keywords & Dead Variants:** Review Section 2 negative keyword lists and dead variant `06.Y` against a real sample of unmapped CMF Clearinghouse `cmName` entries (`66.7%` currently unmapped).
5. **Validate Crash-Coding Semantics Against State Police Reports:** Confirm how the target state DOT (e.g., SHA) actually codes: (a) TWSC major-road crashes (`C=stop` vs. `none`), (b) driveway crashes (`I=no` vs. `driveway`), (c) fixed-object vs. run-off-road (First vs. Most Harmful Event), (d) left-turn-across-path coded as `angle`, and (e) opposite-direction vs. same-direction sideswipe.
6. **Check Safety Hazards in Lumped Variants:** Specifically review bare `"marked crosswalk"` (`03.M`), `"guardrail"` (`09.S`) at `RC` in `R19`, `"widen travel lane"` (`10.L`), `"all way stop control"` / `"new traffic signal"` (`07.A`/`07.S` in `R11`/`R16`), and `"bike box"` (`12.M` in `R24`).

### 7.3 Key Questions to Ask SHA / Transportation-Safety Engineer
1. *Jurisdictional standard:* Does our target agency follow the 11th Edition MUTCD or a state supplement (e.g., MdMUTCD), and what exact RRFB/PHB/bike-box/bike-signal restrictions and exceptions apply locally?
2. *Crash-database schema:* In your crash database, can we obtain `TWSC vs. AWSC`, `driveway-related`, `same- vs. opposite-direction sideswipe`, `dark/wet`, `posted speed`, `number of lanes`, and `AADT` — or must the screener operate without them (and if without them, should hard exclusions `X01–X05` be downgraded to soft review flags)?
3. *Risk tolerance:* For a candidate-screening gate, do you accept **any** hard `mechanism-inapplicable` exclusion based solely on police-coded `I` or `C` (given miscoding and driveway/TWSC edge cases), or should exclusions be restricted strictly to verified `Tier S` legal prohibitions and unambiguous physical impossibilities?
4. *Compound CMF Clearinghouse treatments:* Since real safety projects and Clearinghouse studies frequently bundle treatments (e.g., shoulder + centerline rumble strips; RRFB + refuge island; road diet + bike lanes), how should a screening gate admit multi-mechanism packages without losing auditability?
5. *R19 & conclusion strengths:* Should any rule carry `RC` (`recommended-candidate`) on a schema without existing-condition inventory, or should 100% of L1 admissions remain `PA` until field inventory and geometric parameters are supplied?

---

## Section 8: Bottom Line

### 8.1 Can These Rules Be Presented as SHA or Published Guideline Rules?
**No — emphatically and unambiguously NO.** Presenting these as "SHA open design rules," "MUTCD/NCHRP/HSM guideline rules," or "validated traffic-engineering rules" would be inaccurate and misleading:
- Maryland SHA (or any DOT) had zero involvement in authoring or approving them.
- **0 of 24 positive edges** and **0 of 8 exclusion rules** have been independently verified against primary sources; **7 of 32 rules are clearly wrong** on objective traffic-safety grounds (`R16, R19, R20, R24, X02, X04, X05`), another **17 are questionable**, variant `06.Y` is dead code contradicting the self-audit, and the draft itself states `DRAFT NOT FROZEN`.

### 8.2 What Can They Honestly Be Presented As?
They can be presented honestly **only** as:
> **An unverified, LLM-blind-drafted pilot rule gate (`v0.2-blind-draft`, byte-frozen solely for experimental non-circularity) operating on a constrained 4-field synthetic schema, inspired by unverified topic-level pointers to public FHWA/AASHTO/NCHRP guidance, serving strictly as negative mechanism evidence** demonstrating why a small, unverified, strict-keyword pilot rule base suffers catastrophic false exclusions (`28.8%`) and coverage collapse (`31.7%–36.2%` answered) when compared against empirical ranking baselines ([RESULTS.md](RESULTS.mdL53)).

### 8.3 What Would It Take to Make Them Credible?
[RESULTS.md](RESULTS.mdL53) estimates `~100 verified rules + mapping audit` at **`150–300 person-hours`**. From an engineering-audit standpoint, `150–300 person-hours` is a **realistic lower bound for a research-grade verified rule base**; reaching **agency-credible / deployment-ready screening quality** realistically requires **~250–450 person-hours** across five sequential stages:
1. **Schema Redesign & Crash-Taxonomy Alignment (~20–40 hrs):** Expand beyond 8 crash tokens and 4 fields to add `same/opposite sideswipe`, `TWSC/AWSC/yield/uncontrolled`, `driveway/midblock_crossing`, `speed`, `lanes`, `AADT`, `urban/rural`, `dark/wet`, and optional existing-device flags.
2. **Rule-Base Expansion & Engineering Redesign (~60–100 hrs):** Fix all 7 `clearly-wrong` and 17 `questionable` rules; expand from 12 families / 24 rules to ~25–30 mechanism families / ~80–120 rules covering lighting, HFST, speed/road diets, centerline/median barriers, access management/RCUT, sidewalks/shared-use paths, active warning flashers, and curve treatments.
3. **Line-by-Line Primary Source & Jurisdictional Verification (~40–80 hrs):** Licensed traffic-safety engineer(s) verify every positive edge and `Tier S` restriction against exact adopted MUTCD sections, NCHRP 1111 Ch. 10 branches, HSM, STEP, PEDSAFE, and BIKESAFE, producing a signed, versioned source register (Section 9.4).
4. **Double-Blind CMF Clearinghouse Mapping Audit & Compound-Treatment Taxonomy (~60–120 hrs):** Replace exact-phrase whole-name brittle keywords with a vetted, audited multi-label taxonomy covering `≥85–90%` of the 1,290 Clearinghouse treatments (including compound packages), with dual-annotator agreement (`κ`) and adjudication.
5. **Independent Validation, Adversarial Testing & Formal Freeze (~40–80 hrs):** Re-run held-out false-exclusion benchmarks (targeting `<1%` catastrophic false exclusion without coverage collapse), test on real (non-synthetic) DOT crash records with engineer case-file review, resolve all Section 10 open questions, and execute a formal engineering freeze manifest.
