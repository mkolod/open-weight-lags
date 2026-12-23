"""Simulated coverage of H1a's EWC interval at the real lag series' persistence (deviation 1; the plan, section 6.1).

The frozen run wrote this item as null; it was computed afterwards with the frozen functions `lag.lag_rho1`,
`lag.ewc_coverage_at` and `interval_comparison.ewc_table`. Reporting only.
"""
from __future__ import annotations

import numpy as np

from open_weight_lags import lag as E


def coverage_at_persistence(series: list, T: int, table: list[dict]) -> dict:
    return E.ewc_coverage_at(E.lag_rho1(np.asarray(series, float)), int(T), table)
