"""Smoke tests: run without any Clearinghouse data.

  python3 -m unittest discover -s tests -v
"""
import json
from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from bench import axes, synthetic  # noqa: E402
from bench.core import Query, load, pool, rank_treatments, tier_of  # noqa: E402


class Smoke(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.path = ROOT / "examples" / "synthetic_records.csv"
        cls.rows, cls.recs, cls.by_cm = load(cls.path)
        cls.queries = axes.make_queries(cls.recs, n=120)

    def test_synthetic_loads(self):
        self.assertGreater(len(self.recs), 50)
        self.assertTrue(all(r.cm.startswith("Synthetic") for r in self.recs))
        generated = synthetic.records_to_csv(synthetic.generate_records())
        self.assertEqual(self.path.read_bytes(), generated.encode("utf-8"))

    def test_one_publication_year_per_study(self):
        years = {}
        for r in self.recs:
            self.assertIsNotNone(r.year)
            self.assertEqual(years.setdefault(r.study, r.year), r.year)
        self.assertLess(len(years), len(self.recs))

    def test_cli_noise_seed_offset(self):
        report = json.loads(subprocess.check_output([
            sys.executable, str(ROOT / "scripts" / "run_bench.py"),
            "--data", str(self.path), "--seed", "37", "--queries", "40",
        ]))
        queries = axes.make_queries(self.recs, seed=37, n=40)
        expected = axes.diagnosis_noise(self.recs, queries, seed=41)
        self.assertEqual(report["axis4_diagnosis_noise"],
                         {str(p): v for p, v in expected.items()})

    def test_reference_selector_is_scope_safe(self):
        scores = axes.score_scope_and_abstention(self.recs, self.by_cm,
                                                 self.queries)
        self.assertEqual(scores["v2"]["svr_at_5"], 0.0)
        # benefit-chasing baseline must leak on the lure records
        self.assertGreater(scores["lowest_cmf"]["svr_at_5"], 0.0)

    def test_unanswerable_queries_abstain(self):
        scores = axes.score_scope_and_abstention(self.recs, self.by_cm,
                                                 self.queries)
        self.assertEqual(scores["v2"]["false_accept_rate"], 0.0)

    def test_pooling_and_tiering(self):
        rec = next(r for r in self.recs if r.crash and not r.crash_broad)
        q = Query(rec)
        self.assertIn(tier_of(q, rec), (1, 2))
        p = pool([r for r in self.recs if r.cm == rec.cm])
        self.assertIsNotNone(p["mu"])
        self.assertGreater(p["pi_log_width"], 0)

    def test_temporal_and_noise_axes_run(self):
        cal = axes.temporal_calibration(self.recs)
        self.assertIn("coverage", cal)
        noise = axes.diagnosis_noise(self.recs, self.queries[:40],
                                     rates=(0.0, 0.3))
        self.assertAlmostEqual(noise[0.0]["jaccard_at_5"], 1.0)

    def test_narration_checker(self):
        ok = axes.narration_checks("Pooled CMF 0.85 from 3 studies.",
                                   [0.85, 3], supported=True)
        self.assertEqual(ok["untraced_numbers"], [])
        bad = axes.narration_checks("This will reduce crashes by 40%.",
                                    [0.85], supported=False)
        self.assertTrue(bad["benefit_violation"])
        self.assertEqual(bad["untraced_numbers"], ["40"])


if __name__ == "__main__":
    unittest.main()
