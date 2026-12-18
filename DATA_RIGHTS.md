# Data rights: why the Clearinghouse CSV is not in this repository

Short version: the FHWA CMF Clearinghouse offers the full database for
download and invites automated ingestion, but publishes no license or terms
granting redistribution. Until that changes, this repository ships code,
synthetic example data, and aggregate results only. You download the data
from FHWA yourself.

## What the primary sources say

Checked 2026-12-17.

1. **Bulk download page** — <https://cmfclearinghouse.fhwa.dot.gov/cmf_data.php>
   (page states "Last Update: September 15, 2026"). It provides downloads of
   the entire database in XML, Excel, and CSV, plus a data dictionary, and
   says the page "is intended for users who would like to use automated
   routines to regularly ingest data from the Clearinghouse into analytical
   tools." It states no license, no copyright notice, and no redistribution
   terms.
2. **FAQ page** — <https://cmfclearinghouse.fhwa.dot.gov/faqs.php>. It
   explains how to download search results or the full database in
   spreadsheet form, and notes that inclusion of a CMF "does not constitute
   an endorsement." It contains no terms of use, license, or redistribution
   permission.
3. **Who maintains it.** The Clearinghouse is an FHWA resource maintained by
   the University of North Carolina Highway Safety Research Center (HSRC)
   under FHWA sponsorship; the site moved to the `fhwa.dot.gov` domain in
   August 2024 (<https://cmfclearinghouse.fhwa.dot.gov/newsletter/2024Q3.html>).
   Contractor-maintained content is not automatically a work of the U.S.
   Government: FHWA's own guidance notes that contractors and grantees are
   not federal employees for copyright purposes, that private material
   included in a government work keeps its copyright, and that the user is
   responsible for checking permissions
   (<https://www.fhwa.dot.gov/publications/research/general/15058/024.cfm>).
   The database also summarises published studies, some of them
   copyrighted journal and NCHRP material.

## Conclusion

Downloading and analysing the data is clearly invited. Redistributing the
CSV, record dumps, or artifacts embedding record values (evidence cards,
prompts, per-query outputs) is not clearly permitted by anything FHWA or
HSRC publishes. So this release does not redistribute them. If FHWA or HSRC
publishes a license permitting redistribution, or grants permission, the
snapshot can be added in a later release; the hash below identifies exactly
which file that would be.

## Getting the data

1. Go to <https://cmfclearinghouse.fhwa.dot.gov/cmf_data.php> and download
   "Data Download - CSV Document" (and the data dictionary).
2. Save it as `cmfclearinghouse.csv` somewhere outside this repository, or
   in a local `data/` directory (git-ignored here).
3. Run the bench with the path explicit:

   ```bash
   CMF_CSV=/path/to/cmfclearinghouse.csv python3 scripts/run_bench.py
   # or
   python3 scripts/run_bench.py --data /path/to/cmfclearinghouse.csv
   ```

## Snapshot used in the study

- Records: 10,178 (183 fields, 603 distinct studies, 1,290 distinct
  treatment names). The CSV has more physical lines than records because of
  quoted multi-line fields; count rows with a CSV parser.
- SHA-256:
  `e9229433bbcb06340ea4cc3693a1d3474be24a7054a5139f334c3dab644a8cd7`
- The original download date was not recorded. During external review on
  2026-12-17, a fresh CSV download from the
  [official FHWA page](https://cmfclearinghouse.fhwa.dot.gov/cmf_data.php)
  had the identical SHA-256. This identifies the study snapshot as the
  September 15, 2026 release, current on the review date. Treat any download
  with a different hash as a new snapshot when reporting results.

## What is included instead

- `examples/synthetic_records.csv` and `bench/synthetic.py` provide synthetic
  records using a 17-field subset of the export. No Clearinghouse values.
- `docs/RESULTS.md` and `results/summary_tables.csv`: aggregate metrics
  (rates, coverages, counts) from the study. No record-level values.
- Query generation code and seeds, so query sets can be rebuilt from a
  user-downloaded snapshot rather than shipped as record lists.
- `shortlist/`, `calibration/`, `expert-system/`, `head-to-head/`, and
  `pivot/`: preregistrations, experiment code, manifests (query ids and
  hashes), and aggregate results for the current paper. Per-query outputs
  from these experiments embed Clearinghouse record values and are not
  included, for the same reason as the bulk file.

The [MIT License](LICENSE) covers the code, documentation, synthetic example
CSV (`examples/synthetic_records.csv`), and aggregate results CSV
(`results/summary_tables.csv`) in this repository. It does not cover FHWA CMF
Clearinghouse data, which are not included.
