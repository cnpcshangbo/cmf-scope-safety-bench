"""Deterministic synthetic CMF-like records and queries.

The synthetic corpus mimics the *shape* of Clearinghouse data (scope fields,
star ratings, CMF + standard error, study grouping) without containing any
Clearinghouse record. It exists so the bench, its smoke test, and new
selectors can be exercised end to end before a user downloads the real data
(see DATA_RIGHTS.md). Synthetic numbers carry no safety meaning.

Design: several crash scopes; within each scope a few treatments studied by
multiple studies (replicated, modest CMFs); plus "lure" treatments with very
low CMFs or high stars in the *wrong* scope, and broad-scope ("All") records.
A selector that ranks by apparent benefit or stars alone will surface lures;
a scope-safe selector must not.
"""
import csv
import io
import random

FIELDS = ["crfid", "cmName", "cmDesc", "qualRating", "accModFactor",
          "adjStanErrorAmf", "unAdjStanErrorAmf", "studyid", "pubYear",
          "crashType", "crashSeverityKABCO", "roadwayType", "areaType",
          "intersectionRelated", "trafficControl", "intersecType",
          "priorCondition"]

SCOPES = [
    # (crash, severity, intersection, roadway, area, traffic)
    ("Rear end", "K, A, B, C", "yes", "Principal arterial", "Urban", "Signalized"),
    ("Angle", "K, A", "yes", "Principal arterial", "Urban", "Signalized"),
    ("Run off road", "K, A, B", "no", "Two-lane rural", "Rural", ""),
    ("Pedestrian", "K, A, B, C, O", "yes", "Collector", "Urban", "Signalized"),
    ("Head on", "K, A", "no", "Two-lane rural", "Rural", ""),
]


def generate_records(seed=20261217, studies_per_treatment=3):
    """Return a list of dict rows in Clearinghouse column shape."""
    rng = random.Random(seed)
    rows, crfid, study = [], 0, 0
    for si, (crash, sev, inter, road, area, traffic) in enumerate(SCOPES):
        for ti in range(4):  # replicated in-scope treatments
            name = f"Synthetic treatment S{si}T{ti}"
            true_cmf = 0.82 + 0.05 * ti
            for _ in range(studies_per_treatment):
                study += 1
                year = rng.randint(2008, 2024)
                for _ in range(rng.randint(1, 2)):
                    crfid += 1
                    cmf = max(0.3, rng.gauss(true_cmf, 0.06))
                    rows.append(_row(crfid, name, study, cmf, rng.uniform(0.03, 0.09),
                                     rng.choice([3, 4, 4, 5]), crash, sev, inter,
                                     road, area, traffic, year))
        # lure: spectacular CMF + 5 stars, wrong crash scope
        study += 1
        crfid += 1
        wrong = SCOPES[(si + 1) % len(SCOPES)]
        rows.append(_row(crfid, f"Synthetic lure L{si}", study, 0.25, 0.02, 5,
                         wrong[0], wrong[1], wrong[2], wrong[3], wrong[4],
                         wrong[5], 2022))
        # broad-scope record for this treatment family
        study += 1
        crfid += 1
        rows.append(_row(crfid, f"Synthetic broad B{si}", study, 0.70, 0.05, 4,
                         "All", "All", inter, "All", "All", "", 2020))
        # adverse non-target record (trade-off join target)
        study += 1
        crfid += 1
        rows.append(_row(crfid, f"Synthetic treatment S{si}T0", study, 1.35, 0.08, 4,
                         wrong[0], wrong[1], inter, road, area, traffic, 2021))
    return rows


def _row(crfid, name, study, cmf, se, stars, crash, sev, inter, road, area,
         traffic, year):
    return {"crfid": str(crfid), "cmName": name,
            "cmDesc": "Synthetic example record; not a real countermeasure.",
            "qualRating": str(stars), "accModFactor": f"{cmf:.3f}",
            "adjStanErrorAmf": "", "unAdjStanErrorAmf": f"{se:.3f}",
            "studyid": f"SYN{study}", "pubYear": str(year),
            "crashType": crash, "crashSeverityKABCO": sev,
            "roadwayType": road, "areaType": area,
            "intersectionRelated": inter, "trafficControl": traffic,
            "intersecType": "", "priorCondition": ""}


def records_to_csv(rows):
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=FIELDS)
    w.writeheader()
    w.writerows(rows)
    return buf.getvalue()


def write_csv(path, seed=20261217):
    with open(path, "w", newline="", encoding="utf-8") as fh:
        fh.write(records_to_csv(generate_records(seed)))
    return path
