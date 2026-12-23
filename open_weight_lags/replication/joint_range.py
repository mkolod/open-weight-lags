"""Rebuild the range of the mean lag over Epoch's 500 joint samples (paper, Section 3.3). Standard library only.

Input: input/eci_scores_<date>.csv and input/eci_samples_<date>.csv.gz. The second file holds the member capability_samples of
Epoch AI's eci_bootstraps.json (CC BY 4.0): one row per sample, one column per model, rounded here to six decimals. In each sample a
model keeps its score in all months, both record curves are rebuilt, and the 34 lags are averaged. Percentiles interpolate linearly.

    python joint_range.py                      # 3 November 2026: 5.23 to 8.38 months, median 6.15
    python joint_range.py --date 2026-11-12    # 12 November 2026: 4.94 to 6.38 months, median 5.59
"""
from __future__ import annotations

import argparse
import csv
import gzip
import json
from pathlib import Path

from lag_table import FIRST, LAST, OPEN, START, number, read

HERE = Path(__file__).resolve().parent


def percentile(x: list[float], q: float) -> float:
    x = sorted(x)
    k = q * (len(x) - 1)
    i = int(k)
    return x[i] if i + 1 == len(x) else x[i] + (k - i) * (x[i + 1] - x[i])


def mean_lags(rows: list[dict], samples: list[dict]) -> tuple[list[float], list[int]]:
    """The mean lag and the June 2024 lag in each sample."""
    months = list(range(number(START), number(LAST) + 1))
    by: dict[int, list[tuple[str, bool]]] = {t: [] for t in months}
    for r in rows:
        if r["month"] in by:
            by[r["month"]].append((r["id"], r["license"] in OPEN))
    means, june = [], []
    for s in samples:
        F: list[float] = []
        f = o = float("-inf")
        lag = {}
        for i, t in enumerate(months):
            for name, is_open in by[t]:
                v = s[name]
                f = max(f, v)
                if is_open:
                    o = max(o, v)
            F.append(f)
            if t >= number(FIRST):
                lag[t] = i - next(k for k, level in enumerate(F) if level >= o)
        means.append(sum(lag.values()) / len(lag))
        june.append(lag[number("2024-06")])
    return means, june


def main(argv: list[str] | None = None) -> dict:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--date", default="2026-11-03", choices=["2026-11-03", "2026-11-12"])
    a = p.parse_args(argv)
    rows, _ = read(HERE / f"input/eci_scores_{a.date}.csv")
    with gzip.open(HERE / f"input/eci_samples_{a.date}.csv.gz", "rt", encoding="utf-8", newline="") as fh:
        samples = [{k: float(v) for k, v in r.items()} for r in csv.DictReader(fh)]
    means, june = mean_lags(rows, samples)
    out = {"file": a.date, "samples": len(samples), "mean_lag_p5_p50_p95": [round(percentile(means, q), 4) for q in (0.05, 0.5, 0.95)],
           "june_2024_share_10_or_more": sum(x >= 10 for x in june) / len(june)}
    print(json.dumps(out, indent=1))
    return out


if __name__ == "__main__":
    main()
