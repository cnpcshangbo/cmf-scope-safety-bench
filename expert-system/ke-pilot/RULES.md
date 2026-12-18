# KE pilot rule base v1.0 (frozen for validation)

Semantics: diagnosis -> candidate mechanism families for consideration.
NOT installation recommendation, NOT ranking, NOT hard exclusion of
unlisted treatments (unmapped = conditional/abstain downstream).
Three-valued: unknown inter/control -> verification item, admission retained.
LLM role: editor/auditor. SME panel = simulation, not real engineers.

## Sources (own-words encoding, no verbatim tables)
- NCHRP1111: NCHRP Research Report 1111 (2024), Ch.10 Table 16 decision-tree
  roadmap; candidate lists non-exhaustive/non-ranked, engineering judgment.
  https://www.nationalacademies.org/read/27890/chapter/12
- HSM-B/D: HSM 1st ed Part B Ch.5-6 diagnosis/selection; Part D treatment
  catalog. Part C is predictive method, not selection logic. Page locators
  unverified (paywalled).
- PEDSAFE FHWA-SA-04-003 (2004; online updated, version drift 47/49/60+).
- BIKESAFE FHWA-SA-05-006 (2006; modern facilities gap flagged).
- PSC2021: FHWA Proven Safety Countermeasures booklet FHWA-SA-21-071 (28);
  2026-07 removal to 23 secondary-sourced (NPR/Smart Cities Dive/NACTO),
  removed five retained with version flag, not silently deleted.
- STEP: FHWA STEP page updated 2025-03-07; guide FHWA-SA-17-072 locator
  via citation only.
- SIM: simulated SME panel (not real engineers).

## Families MC-01..12 as blind HYB; added
MC-13 speed management; MC-14 median/access; MC-15 pavement friction/surface;
MC-16 lighting; MC-17 alignment/curve/sight; MC-18 intersection geometry/
auxiliary lanes; MC-19 signing/marking; MC-20 signal phasing variants;
MC-21 shoulder/roadside; MC-22 context (work zone/transit/parking/rail/
school/wildlife).

## Admission edges (pattern -> families) with provenance
- vehicle/pedestrian: 01,02,03,04,07,13,14,15c,16,17,18,19,20,22
  [NCHRP1111 ped trees; PEDSAFE; STEP; PSC2021 ped/bike+crosscutting; SIM]
- rear end: 04,05,06,07,10,13,14,15,16,17,18,19,20,22
  [NCHRP1111 rear-end trees; PSC2021 intersections/friction; SIM]
- angle: 02c,04,06,07,10,12c,13,14,15c,16,17,18,19,20,22
  [NCHRP1111 angle trees; PSC2021 intersections; SIM]
- left turn: 02c,04,06,07,10,12c,13,14,15c,16,17,18,19,20,22
  [NCHRP1111; PSC2021 reduced left-turn conflict; SIM; phasing detail
   in figures not per-node extracted = locator flagged]
- run off road: 08,09,10,13,14,15,16,17,19,21,22
  [NCHRP1111 departure trees; PSC2021 roadway departure; SIM]
- fixed object: 08,09,10,13,14,15,16,17,19,21,22
  [NCHRP1111 Fig.23 area, per-node unverified; PSC2021; SIM]
- sideswipe: 06,07,08c,10,11c,13,14,15c,16,17,18,19,22
  [NCHRP1111 same/opposite sideswipe trees; SIM]
- vehicle/bicycle: 02c,03,04,06,07,10,11,12,13,14,15,16,17,18,19,20,22
  [NCHRP1111 bike trees; BIKESAFE; PSC2021 incl. bicycle lanes version-flagged; SIM]
c = conditional admission (field check named in expert packet).

## Formal checks
Conflict: no family both admitted and hard-excluded per pattern (by
construction table). Completeness: every pattern admits >=11 families;
excluded families listed in code with no-pathway rationale (SIM).
Maintenance triggers: PSC version change, HSM2 publication, PEDSAFE/
BIKESAFE update, NCHRP successor; changelog in CHANGELOG.md.
