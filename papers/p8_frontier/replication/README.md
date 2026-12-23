# Rebuild the lag from the published scores

`python lag_table.py` reads `input/eci_scores_2026-11-03.csv` and writes `output/monthly_lag.csv` (34 months), `output/records.csv`
(19 records) and `output/summary.json` (totals and sha256 hashes). It needs Python 3.10 or later and nothing else. It recovers
212 lag-months over 34 months (mean 6.24) and 7 of the 17 records that can be judged matched within six months.

`python joint_range.py` rebuilds the range of the mean lag over Epoch's 500 joint samples: 5.23 to 8.38 months on the 3 November file. With
`--date 2026-11-12` it gives 4.94 to 6.38. It reads `input/eci_samples_<date>.csv.gz`, Epoch's model scores per sample (member
`epoch_capabilities_index/eci_bootstraps.json`, field `capability_samples`), reshaped to one column per model and rounded to six decimals.

The two score tables are copies of `epoch_capabilities_index/eci_scores.csv` in Epoch AI's `benchmark_data.zip`, retrieved on 3 November
2026 (zip sha256 8c460ae734...) and 12 November 2026 (eec3210452...). Source: Epoch AI, "Capabilities & benchmarking", epoch.ai/benchmarks,
CC BY 4.0. They hold Epoch's index only; no withheld file is needed. Epoch overwrites the zip at each update.

`rerun_estimates.py` reruns the paper's estimators on the same table and compares every result with `../analysis/lag_record.json`; it needs
the Python environment of the repository (see the main README).

A model's ID is Epoch's model name, which is unique in the table. `license` is Epoch's accessibility label.
Tests: `tests/estimators/test_p8_lag_table.py`.
