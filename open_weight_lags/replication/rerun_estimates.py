"""Rerun the paper's lag estimates from Epoch's published scores and compare them with the stored ones.

Usage (repository root):
  PYTHONPATH=src python open_weight_lags/replication/rerun_estimates.py                      # needs only this repository
  PYTHONPATH=src python open_weight_lags/replication/rerun_estimates.py --hub benchmark_data.zip --lmarena text_full.parquet

The first form covers every row that reads the Epoch Capabilities Index. The second adds the single benchmarks and
LMArena; it needs the files whose hashes data/provenance.jsonl gives, and Epoch overwrites its zip at each update.
Stops with exit code 1 if any number differs from open_weight_lags/analysis/lag_record.json by more than 1e-6.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import tempfile
import zipfile
from pathlib import Path

import numpy as np
import yaml

from open_weight_lags import load as Ld
from open_weight_lags import settings as R
from open_weight_lags import coverage_at_persistence as CP
from open_weight_lags import interval_comparison
from open_weight_lags import november_checks as NC
from open_weight_lags import monitoring_and_chains as MC
from open_weight_lags import corrected_draws as CD
from open_weight_lags import paths as io

P = io.ROOT / "open_weight_lags"
TOL = 1e-6


def score_zip(folder: Path) -> Path:
    """The released score table under the name and path the loader expects."""
    z = folder / "benchmark_data.zip"
    with zipfile.ZipFile(z, "w") as f:
        f.write(P / "replication/input/eci_scores_2026-11-03.csv", Ld.ECI_MEMBER)
    return z


def close(new, old, path="") -> list:
    """Leaves of `new` that are missing from `old` or differ by more than TOL."""
    if isinstance(new, dict):
        return [x for k, v in new.items() for x in (close(v, old[k], f"{path}.{k}") if k in old else [f"{path}.{k} missing"])]
    if isinstance(new, (list, tuple)):
        if len(new) != len(old):
            return [f"{path} length"]
        return [x for i, (a, b) in enumerate(zip(new, old, strict=True)) for x in close(a, b, f"{path}[{i}]")]
    if isinstance(new, (int, float)) and isinstance(old, (int, float)):
        return [] if abs(new - old) <= TOL * max(1.0, abs(old)) else [f"{path}: {new} against {old}"]
    return [] if new == old else [f"{path}: {new} against {old}"]


def run(hub: Path | None = None, arena: Path | None = None) -> tuple[dict, dict]:
    """(rerun, stored), both limited to what the inputs allow."""
    rec = json.loads((P / "analysis/lag_record.json").read_text())
    al = rec["findings"]["all_estimates"]
    c = R.cfg()
    alt = {}
    if hub:
        if hashlib.sha256(hub.read_bytes()).hexdigest() != CD.ECI_SHA:
            raise SystemExit("the zip is not Epoch's file of 3 November 2026")
        pc = yaml.safe_load((io.ROOT / "config/inference_and_benchmarks.yaml").read_text())
        alt = {**({"lmarena": Ld.lmarena(c, arena)} if arena else {}), **Ld.benchmarks(pc, hub)}
    with tempfile.TemporaryDirectory() as t:
        eci = Ld.eci(c, hub or score_zip(Path(t)))
    new = CD.run(eci, alt, c, CD.Z95_ONE_SIDED)
    lead = {}
    for k, v in new.pop("lead").items():
        s = rec["findings"]["lead"][k]
        lead[k] = {q: x for q, x in v.items() if q in s and q != "se"}
    out = {"lead": lead, **new}
    old = {"lead": rec["findings"]["lead"], "lag_primary": al["lag_primary"], "lag_robustness": al["lag_robustness"],
           "catchup": al["catchup"], "score_only": rec["v12"]["C3_score_only"], "lag_correlated": rec["v12_2"]["lag_correlated"],
           "tipping_h1": rec["v3"]["item10_tipping_h1"]}
    # later checks that start from the stored series and records
    out["km_cluster"], old["km_cluster"] = NC.km_cluster_bootstrap(al["catchup"]["events"]), rec["v3"]["item4_km_cluster"]
    out["common_window"], old["common_window"] = NC.common_window(rec["findings"]), rec["v3"]["item9_common_window"]
    sd = yaml.safe_load((io.ROOT / "config/dryrun.yaml").read_text())["check2"]["sd"]
    ew, st = NC.ewc_size_adjusted(0.68, 34, sd), rec["findings"]["lead"]["H1a"]
    half = ew["c90"] * st["se"]["se"]
    out["ewc_size_adjusted"], old["ewc_size_adjusted"] = {"ci90": [6 + st["est"] - half, 6 + st["est"] + half]}, rec["v3"]["item5_ewc_size_adjusted"]
    out["hier_4chains"] = MC.hier_4chains(rec["findings"], c["inference"]["seed"], c["secondary"]["s6_prior"])
    old["hier_4chains"] = rec["v6"]["item3_hier_4chains"]
    lp = al["lag_primary"]
    out["coverage"] = CP.coverage_at_persistence(lp["series"], lp["h1a"]["T"], interval_comparison.ewc_table())
    old["coverage"] = rec["deviation1"]
    return CD.plain(out), old


def leaves(x) -> int:
    if isinstance(x, dict):
        return sum(map(leaves, x.values()))
    return sum(map(leaves, x)) if isinstance(x, list) else 1


def main() -> None:
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("--hub", type=Path)
    a.add_argument("--lmarena", type=Path)
    o = a.parse_args()
    new, old = run(o.hub, o.lmarena)
    bad = close(new, old)
    print("\n".join(bad[:40]))
    m = np.mean(new["lag_primary"]["series"])
    print(f"mean lag {m:.2f}; {leaves(new)} values compared, {len(bad)} differ; lag definitions: {', '.join(new['lag_robustness'])}")
    raise SystemExit(bool(bad))


if __name__ == "__main__":
    main()
