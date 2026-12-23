"""Paper 8 v13.2: the dry-run checks that use score noise, rerun with simulated intervals read as 90% intervals
(docs/decisions.md 2026-12-22). Check 1 (noisy-lag bias, coverage) and the step cells of check 2 (the ten H1a
candidates), same cells and seeds as the frozen dry run. The frozen modules are not edited. The old divisor must
reproduce the stored summaries first. Simulated data only; the design does not change.

Usage: PYTHONPATH=src python -m ailabor.analysis.p8post_v13_2_design
"""
from __future__ import annotations

import json
import time

import numpy as np

from ailabor.analysis import p8_dryrun as D
from ailabor.analysis import p8_estimators as E
from ailabor.analysis import p8_fix as X
from ailabor.analysis import p8_sim as S
from ailabor.analysis import p8post_v13_1 as V131

ROWS = S._rows


def rows_with(z: float):
    """The frozen `_rows` adds noise of sd hw / 1.96; pass it a rescaled width, then restore the interval."""
    def _rows(mm, val, acc, org, country, hw, rng, noise):
        d = ROWS(mm, val, acc, org, country, hw * V131.Z95_FROZEN / z, rng, noise)
        d["ci_low"], d["ci_high"] = d.eci - hw, d.eci + hw
        return d
    return _rows


def run(z: float, c: dict) -> dict:
    S._rows, E.eci_sd = rows_with(z), V131.sd_with(z)
    ref = c["inference"]["ref_lag"]
    lo, hi = c["check2"]["pass"]["cover90_lo"], c["check2"]["pass"]["cover90_hi"]
    out = {"check1": [], "check2_step": {}}
    for x in D.cells(1, c):
        r = [D.rep1(x, i, c) for i in range(D.reps_of(1, x, c))]
        err = np.array([a["Lbar_point"] - a["truth"] for a in r])
        out["check1"].append({"cell": x["cell"], "bias_point": float(err.mean()),
                              "cover90": float(np.mean([a["cover90"] for a in r]))})
    for x in D.cells(2, c):
        if x["kind"] != "step":
            continue
        th = D.step_mu(x, c)["mu"] - ref
        r = [X.rep2(x, i, c) for i in range(D.reps_of(2, x, c))]
        out["check2_step"][X._label2(x)] = {
            nm: {"rate": (p := float(np.mean([a[f"lo_{nm}"] <= th <= a[f"hi_{nm}"] for a in r]))),
                 "in_band": bool(lo <= p <= hi)} for nm in E.H1A_CANDIDATES}
    return out


def main() -> None:
    t0 = time.time()
    c = D.cfg()
    fix = json.loads((D.REPORT / "fix_summary.json").read_text())["check2"]
    old1 = {x["cell"]: x for x in json.loads((D.REPORT / "summary.json").read_text())["check1"]["noisy"]
            if x["estimate"] == "Lbar_point"}
    old = run(V131.Z95_FROZEN, c)
    ok = all(abs(x["bias_point"] - old1[x["cell"]]["bias"]) < 1e-9 for x in old["check1"]) and all(
        abs(v["rate"] - fix["cells"][k][nm]["rate"]) < 1e-9 for k, q in old["check2_step"].items() for nm, v in q.items())
    if not ok:
        raise SystemExit("the old divisor does not reproduce the stored dry run")
    print(f"old divisor reproduces the stored dry run ({time.time() - t0:.0f} s)", flush=True)
    new = run(V131.Z95_ONE_SIDED, c)
    cells = {k: v for k, v in fix["cells"].items() if v["criterion_cell"]}
    count = {nm: sum((new["check2_step"][k] if k in new["check2_step"] else v)[nm]["in_band"] for k, v in cells.items())
             for nm in E.H1A_CANDIDATES}
    out = {"exploratory": True, "computed_after_results": True,
           "spec": "docs/decisions.md 2026-12-22, Paper 8 v13.2 (logged before running)",
           "old_divisor_reproduces": True, "corrected": new, "criterion_cells": len(cells),
           "cells_in_band": count, "cells_in_band_frozen": {k: v["cells_in_band"] for k, v in fix["scores"].items()},
           "most_cells": max(count, key=count.get)}
    (V131.AN / "postfreeze/v13_2_design.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps({k: out[k] for k in ("cells_in_band", "cells_in_band_frozen", "most_cells")}, indent=1))
    print(json.dumps(new, indent=1), f"{time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
