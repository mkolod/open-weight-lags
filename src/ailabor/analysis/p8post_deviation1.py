"""Paper 8, proposed deviation 1 (docs/decisions.md 2026-11-05; pending the author): H1a's
dry-run EWC coverage at the real lag series' persistence (author answer 2, 2026-11-02), which the
frozen run did not write because `p8_load.load_all` does not pass `h1a_coverage_table`.

Computed outside the frozen run from findings.yaml with the frozen functions, unchanged:
`p8_estimators.lag_rho1`, `p8_estimators.ewc_coverage_at`, `p8_fix.ewc_table`. Reporting only.
The name is outside p8_run's frozen glob (p8_*.py).

Run: python -m ailabor.analysis.p8post_deviation1
"""
from __future__ import annotations

import json

import numpy as np
import yaml

from ailabor.analysis import p8_estimators as E
from ailabor.analysis import p8_fix
from ailabor.utils import io

FINDINGS = io.ROOT / "papers" / "p8_frontier" / "analysis" / "findings.yaml"
OUT = io.ROOT / "papers" / "p8_frontier" / "analysis" / "postfreeze" / "deviation1_h1a_coverage.json"


def coverage_at_persistence(series: list, T: int, table: list[dict]) -> dict:
    return E.ewc_coverage_at(E.lag_rho1(np.asarray(series, float)), int(T), table)


def main() -> dict:
    f = yaml.safe_load(FINDINGS.read_text())
    lp = f["all_estimates"]["lag_primary"]
    r = coverage_at_persistence(lp["series"], lp["h1a"]["T"], p8_fix.ewc_table())
    out = {"deviation": "1 (proposed, pending the author; docs/decisions.md 2026-11-05)",
           "item": "H1a coverage_at_persistence (author answer 2, 2026-11-02)", **r}
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(out, indent=1) + "\n")
    return out


if __name__ == "__main__":
    print(json.dumps(main(), indent=1))
