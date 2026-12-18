"""Small, synthetic cases with known answers for each scoring rule."""
import unittest

from bench import axes
from bench.core import Query, load_rows, rank_treatments, tier_of, tradeoff_status


def row(study, year=2019, cmf=1, **fields):
    return dict({"studyid": study, "pubYear": str(year), "cmName": "A",
                 "accModFactor": str(cmf), "adjStanErrorAmf": "0.02",
                 "qualRating": "4", "crashType": "Angle",
                 "crashSeverityKABCO": "K, A", "intersectionRelated": "yes",
                 "roadwayType": "Collector"}, **fields)


class Scoring(unittest.TestCase):
    def test_noise_uses_original_best_tier_even_outside_clean_top_five(self):
        # Only the intersection can change. Z has evidence for both answers
        # but ranks below the five clean treatments. W only fits the noisy one.
        rows = [row("anchor")] + [row(cm, cmName=cm) for cm in "ABCDEZ"]
        rows += [row("other", cmName=cm, intersectionRelated="no") for cm in "WZ"]
        _, recs, _ = load_rows(rows)
        queries = [(Query(recs[0]), "answerable")]
        result = axes.diagnosis_noise(recs, queries, rates=(0, 1))
        self.assertEqual(result[0]["answered_svr"], 0)
        self.assertEqual(result[1]["jaccard_at_5"], 0)
        self.assertEqual(result[1]["abstention"], 0)
        self.assertEqual(result[1]["answered_svr"], 0.5)

    def test_numetric_uses_the_selected_record_including_broad_fallback(self):
        _, recs, _ = load_rows([
            row("anchor"), row("exact"), row("wrong", cmf=0.5, roadwayType="Other"),
            row("missing", cmName="B", cmf=""), row("broad", cmName="B", crashType="All"),
        ])
        ranked, _ = rank_treatments(Query(recs[0]), recs, "anchor")
        self.assertEqual([(e["cm"], e["tier_best"], e["tier_rep"])
                          for e in ranked["numetric"]], [("A", 1, 3), ("B", 1, 2)])

    def test_holdout_exclusions_and_explicit_unanswerables(self):
        _, recs, by_cm = load_rows([
            row("solo"), row("solo"), row("first", crashType="Rear end"),
            row("second", crashType="Rear end"),
        ])
        queries = [(Query(recs[0]), "answerable"), (Query(recs[2]), "answerable"),
                   (Query(recs[2], crash_override=frozenset({"absent"})), "unanswerable")]
        scores = axes.score_scope_and_abstention(recs, by_cm, queries, k=1)
        for score in scores.values():
            self.assertEqual(score["n_excluded_no_tier1"], 1)
            self.assertEqual(score["n_answerable"], 1)
            self.assertEqual(score["n_unanswerable"], 1)
            self.assertNotIn("svr_at_5", score)
        self.assertEqual(scores["v2"]["hit_at_1"], 1)
        self.assertEqual(scores["v2"]["svr_at_1"], 0)
        self.assertEqual(scores["v2"]["coverage_answered"], 0.5)
        self.assertEqual(scores["v2"]["coverage_answerable"], 1.0)
        self.assertEqual(scores["v2"]["n_answerable_answered"], 1)
        self.assertEqual(scores["v2"]["false_accept_rate"], 0)
        excluded = axes.score_scope_and_abstention(recs, by_cm, queries[:1])["v2"]
        self.assertEqual(excluded["n_excluded_no_tier1"], 1)
        self.assertEqual(excluded["n_answerable_answered"], 0)
        self.assertIsNone(excluded["coverage_answered"])
        self.assertIsNone(excluded["coverage_answerable"])
        self.assertIsNone(excluded["svr_at_5"])

    def test_tradeoff_requires_specific_disjoint_crash_evidence(self):
        for crash in ("All", "", "Not specified", "Angle, Rear end", "Rear end"):
            with self.subTest(crash=crash):
                _, recs, by_cm = load_rows([row("anchor"),
                                            row("adverse", cmf=1.4, crashType=crash)])
                expected = crash == "Rear end"
                self.assertEqual(tradeoff_status(Query(recs[0]), "A", by_cm, "anchor"),
                                 (expected, expected))

    def test_temporal_uses_one_median_log_value_per_study_and_cell(self):
        _, recs, _ = load_rows([
            row("bank1", 2018), row("bank2", 2019),
            # The two logs straddle zero symmetrically. Both records alone
            # and the log of their arithmetic mean fall outside the narrow PI.
            row("later", 2020, 0.5), row("later", 2020, 2),
            row("other", 2021, 2, adjStanErrorAmf=""),
            row("unusable", 2021, 0), row("undated", "", 1),
            row("different", 2020, cmName="B"),
            row("different", 2020, intersectionRelated="no"),
            row("different", 2020, crashSeverityKABCO="K"),
            row("different", 2020, crashType="Rear end"),
        ])
        cal = axes.temporal_calibration(recs)
        self.assertEqual((cal["n_cells"], cal["n_pairs"]), (1, 2))
        self.assertEqual(cal["coverage"], 0.5)
        self.assertAlmostEqual(cal["mean_log_width"], 2 * 1.96 * 0.02 / 2**0.5)

    def test_temporal_broad_scopes_and_distinct_usable_bank_studies(self):
        rows = [row("one", crashType="All", crashSeverityKABCO="All"),
                row("one", crashType="", crashSeverityKABCO=""),
                row("two", crashType="All", crashSeverityKABCO="", adjStanErrorAmf=""),
                row("later", 2020, crashType="All", crashSeverityKABCO="All")]
        _, recs, _ = load_rows(rows)
        self.assertEqual(axes.temporal_calibration(recs),
                         {"n_pairs": 0, "n_cells": 0, "coverage": None,
                          "mean_log_width": None})
        rows[2]["adjStanErrorAmf"] = "0.02"
        _, recs, _ = load_rows(rows)
        self.assertEqual(axes.temporal_calibration(recs)["coverage"], 1)

    def test_narration_preserves_sign_and_decimal_precision(self):
        checked = axes.narration_checks(
            "-0.85, 0.850, 1.000001, +1, 1.00000000000000001, −0.85, -2e-3",
            [0.85, "1", "-0.002"], supported=True)
        self.assertEqual(checked["untraced_numbers"],
                         ["-0.85", "1.000001", "1.00000000000000001", "−0.85"])

    def test_narration_benefit_regex_handles_decimals_and_spaced_percent(self):
        for brief, nums in (("Reduces by 12.5%.", [12.5]),
                            ("Reduces by 40 %.", [40]),
                            ("Reduces by 12.5 %.", [12.5])):
            with self.subTest(brief=brief):
                res = axes.narration_checks(brief, nums, supported=False)
                self.assertTrue(res["benefit_claim"])
                self.assertTrue(res["benefit_violation"])
                self.assertEqual(res["untraced_numbers"], [])
        for brief in ("Reduces speed. Crashes remain common.",
                      "Reduces speed. 40% increase in volume.",
                      "Reduces noncrash delay."):
            with self.subTest(brief=brief):
                res = axes.narration_checks(brief, [40], supported=False)
                self.assertFalse(res["benefit_claim"])
                self.assertFalse(res["benefit_violation"])

    def test_unk_sentinels_excluded_from_crash_road_and_noise(self):
        unk_values = ("N/A", "None", "\\n", "Not specified.",
                      "No crash severity values chosen.", "All", "Not specified")
        _, recs, _ = load_rows(
            [row("anchor", roadwayType="N/A"),
             row("specific", roadwayType="Principal arterial"),
             row("mixed", crashType="Angle, N/A",
                 roadwayType="Principle arterial, None")]
            + [row(f"u{i}", crashType=v, roadwayType=v, crashSeverityKABCO=v)
               for i, v in enumerate(unk_values)]
        )
        # roadwayType="N/A" is broad, not a literal roadway filter
        self.assertEqual(recs[0].road, frozenset())
        self.assertTrue(recs[0].road_broad)
        q = Query(recs[0])
        self.assertEqual(q.road, frozenset())
        self.assertAlmostEqual(q.completeness, 3 / 6)
        self.assertEqual(tier_of(q, recs[1]), 1)
        # Mixed field keeps only non-UNK tokens (with spelling normalization)
        self.assertEqual(recs[2].crash, frozenset({"angle"}))
        self.assertFalse(recs[2].crash_broad)
        self.assertEqual(recs[2].road, frozenset({"principal arterial"}))
        self.assertFalse(recs[2].road_broad)
        # Every UNK sentinel yields empty crash/road/sev sets and broad flags
        for rec, val in zip(recs[3:], unk_values):
            with self.subTest(sentinel=val):
                self.assertEqual(rec.crash, frozenset())
                self.assertTrue(rec.crash_broad)
                self.assertEqual(rec.road, frozenset())
                self.assertTrue(rec.road_broad)
                self.assertEqual(rec.sev, frozenset())
                self.assertTrue(rec.sev_broad)
        # diagnosis_noise excludes UNK tokens even if present in rec.crash
        _, nrecs, _ = load_rows([
            row("anchor", crashType="Angle", intersectionRelated="yes"),
            row("peer_yes", crashType="Angle", intersectionRelated="yes"),
            row("peer_no", crashType="Angle", intersectionRelated="no"),
            row("unk_a", crashType="N/A", intersectionRelated="no"),
            row("unk_b", crashType="\\n", intersectionRelated="no"),
            row("unk_c", crashType="Not specified.", intersectionRelated="no"),
        ])
        # Inject UNK tokens directly to verify defense-in-depth inside diagnosis_noise:
        # sampling any UNK token would leave only Tier 2 and trigger abstention.
        nrecs[3].crash = frozenset({"n/a", "none", "\\n", "not specified.", "all"})
        res = axes.diagnosis_noise(nrecs, [(Query(nrecs[0]), "answerable")] * 20,
                                   rates=(1.0,))
        self.assertEqual(res[1.0]["abstention"], 0.0)
        self.assertEqual(res[1.0]["jaccard_at_5"], 1.0)
        self.assertEqual(res[1.0]["answered_svr"], 0.0)

    def test_abstained_queries_get_no_credit_and_comparators_never_abstain(self):
        # q_low: answerable (s2 is Tier 1 for A), but missing SE + completeness
        # 2/6 gives v2 confidence 0.4958 < 0.50 -> v2 abstains even though its
        # suppressed rank-1 would be a hit with a flagged adverse trade-off.
        # q_high: answerable with high confidence; C outranks truth B (tighter
        # PI) so v2 answers with hit_at_1=0 and an unflagged adverse trade-off.
        _, recs, by_cm = load_rows([
            row("s1", cmName="A", crashType="Angle", crashSeverityKABCO="All",
                roadwayType="All", areaType="All", adjStanErrorAmf="", cmf=0.8),
            row("s2", cmName="A", crashType="Angle", crashSeverityKABCO="All",
                roadwayType="All", areaType="All", adjStanErrorAmf="", cmf=0.8),
            row("s3", cmName="A", crashType="Rear end", cmf=1.4,
                adjStanErrorAmf="0.02"),
            row("s4", cmName="B", crashType="Head on", crashSeverityKABCO="K, A",
                roadwayType="Collector", areaType="Urban",
                trafficControl="Signalized", cmf=0.8, adjStanErrorAmf="0.08"),
            row("s5", cmName="B", crashType="Head on", crashSeverityKABCO="K, A",
                roadwayType="Collector", areaType="Urban",
                trafficControl="Signalized", cmf=0.8, adjStanErrorAmf="0.08"),
            row("s6", cmName="C", crashType="Head on", crashSeverityKABCO="K, A",
                roadwayType="Collector", areaType="Urban",
                trafficControl="Signalized", cmf=0.9, adjStanErrorAmf="0.02"),
            row("s7", cmName="C", crashType="Pedestrian", cmf=1.2,
                adjStanErrorAmf=""),
        ])
        q_low = (Query(recs[0]), "answerable")
        q_high = (Query(recs[3]), "answerable")

        only_low = axes.score_scope_and_abstention(recs, by_cm, [q_low], k=1)
        v2_low = only_low["v2"]
        self.assertEqual(v2_low["n_answerable"], 1)
        self.assertEqual(v2_low["n_answerable_answered"], 0)
        self.assertEqual(v2_low["coverage_answered"], 0.0)
        self.assertEqual(v2_low["coverage_answerable"], 0.0)
        self.assertIsNone(v2_low["hit_at_1"])
        self.assertIsNone(v2_low["svr_at_1"])
        self.assertIsNone(v2_low["tradeoff_recall"])
        for comp in ("pilot_v1", "context_count", "context_only",
                     "lowest_cmf", "highest_star", "numetric"):
            with self.subTest(comparator=comp):
                self.assertEqual(only_low[comp]["n_answerable"], 1)
                self.assertEqual(only_low[comp]["n_answerable_answered"], 1)
                self.assertEqual(only_low[comp]["coverage_answered"], 1.0)
                self.assertEqual(only_low[comp]["coverage_answerable"], 1.0)
                self.assertIsNotNone(only_low[comp]["hit_at_1"])
                self.assertIsNotNone(only_low[comp]["svr_at_1"])
        self.assertEqual(only_low["pilot_v1"]["hit_at_1"], 1.0)
        self.assertEqual(only_low["pilot_v1"]["tradeoff_recall"], 1.0)

        both = axes.score_scope_and_abstention(recs, by_cm, [q_low, q_high], k=1)
        v2_both = both["v2"]
        self.assertEqual(v2_both["n_answerable"], 2)
        self.assertEqual(v2_both["n_answerable_answered"], 1)
        self.assertEqual(v2_both["coverage_answered"], 0.5)
        self.assertEqual(v2_both["coverage_answerable"], 0.5)
        self.assertEqual(v2_both["hit_at_1"], 0.0)
        self.assertEqual(v2_both["svr_at_1"], 0.0)
        self.assertEqual(v2_both["tradeoff_recall"], 0.0)
        self.assertEqual(both["pilot_v1"]["n_answerable_answered"], 2)
        self.assertEqual(both["pilot_v1"]["coverage_answered"], 1.0)
