#!/usr/bin/env python3
"""Run axes 1–4 on synthetic data or a user-downloaded CSV.

  python3 scripts/run_bench.py --synthetic
  CMF_CSV=/path/to/cmfclearinghouse.csv python3 scripts/run_bench.py
  python3 scripts/run_bench.py --data /path/to/cmfclearinghouse.csv --seed 20261217

The JSON report includes abstention at a fixed threshold. The standalone
axis 5 narration checker, TF-IDF and AURC are outside this run.
No Clearinghouse data is bundled. See DATA_RIGHTS.md.
"""
import argparse
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from bench import axes, synthetic  # noqa: E402
from bench.core import SEED, load, load_rows  # noqa: E402


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--data", default=None,
                    help="Clearinghouse CSV path (default: $CMF_CSV)")
    ap.add_argument("--synthetic", action="store_true",
                    help="use generated synthetic records instead of real data")
    ap.add_argument("--seed", type=int, default=SEED,
                    help="seed for generation and queries (diagnosis noise uses "
                         f"seed + {axes.NOISE_SEED_OFFSET})")
    ap.add_argument("--queries", type=int, default=200)
    args = ap.parse_args()

    if args.synthetic:
        source = "synthetic"
        rows, recs, by_cm = load_rows(synthetic.generate_records(args.seed))
    else:
        path = args.data or os.environ.get("CMF_CSV")
        if not path:
            ap.error("pass --synthetic, --data PATH, or set CMF_CSV "
                     "(download instructions: DATA_RIGHTS.md)")
        source = os.path.basename(path)
        rows, recs, by_cm = load(path)

    queries = axes.make_queries(recs, seed=args.seed, n=args.queries)
    noise = axes.diagnosis_noise(recs, queries, seed=args.seed + axes.NOISE_SEED_OFFSET)
    report = {
        "data": source,
        "seed": args.seed,
        "n_records": len(rows),
        "n_queries": len(queries),
        "axis1_scope_axis3_abstention": axes.score_scope_and_abstention(
            recs, by_cm, queries),
        "axis2_temporal_calibration": axes.temporal_calibration(recs),
        "axis4_diagnosis_noise": {str(p): v for p, v in noise.items()},
        "axis5_narration": "Not run. Call bench.axes.narration_checks with "
                           "a generated brief and evidence-card inputs.",
    }
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
