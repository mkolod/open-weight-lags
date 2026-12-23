"""The comparison of ten intervals for the mean lag. Copied unchanged from the internal repository; only the functions used
for the lag results are included."""
from __future__ import annotations

import json
from pathlib import Path
import numpy as np
from ailabor.analysis import p8_dryrun as D
from ailabor.analysis import p8_estimators as E
from ailabor.analysis import p8_sim as S


def rep2(cell: dict, r: int, c: dict) -> dict:
    """Regenerate check 2's replication r exactly as p8_dryrun.rep2 and compute the candidates."""
    k = c["check2"]
    ref = c["inference"]["ref_lag"]
    rng = np.random.default_rng([cell["seed"], r])
    if cell["kind"] == "ar1":
        y = S.sim_lag_ar1({"T": cell["T"], "rho": cell["rho"], "sd": k["sd"], "mu": k["mu"]}, rng)
        Yd = None
    else:
        st = k["step"]
        win = D.window(cell["T"])
        first = E.month_label(E.month_of(win[0]) - st["table_lead"])
        d = S.sim_eci_poisson({**cell, "window": win, "table_first": first, "noise": True}, rng)
        grid = E.month_grid(first, win[1])
        Dr = E.eci_draws(d, st["B_mc"], rng)
        res = E.lags(d, grid, Dr)
        w = E.window_slice(grid, *win)
        y, Yd = res["point"]["L"][0][w], res["draws"]["L"][:, w]
    cand = E.h1a_candidates(y, ref, Yd)
    out = {"mu": float(np.nanmean(y))}
    for name, (lo, hi, se, cv) in cand.items():
        out[f"lo_{name}"], out[f"hi_{name}"], out[f"se_{name}"] = lo, hi, se
    return out



def _label2(x: dict) -> str:
    if x["kind"] == "ar1":
        s = f"AR(1) rho {x['rho']:g}, T {x['T']}"
        return s + (" (look)" if x.get("look") else "")
    return f"step {x['name']}, T {x['T']}"



def ewc_table(path: Path | None = None) -> list[dict]:
    """Check-2 AR(1) coverage of the EWC point-series interval (not looks), for
    p8_estimators.ewc_coverage_at; read from dryrun/fix_summary.json."""
    s = json.loads((path or D.REPORT / "fix_summary.json").read_text())
    out = []
    for k, v in s["check2"]["cells"].items():
        if k.startswith("AR(1)") and "look" not in k:
            rho, T = k.removeprefix("AR(1) rho ").split(", T ")
            out.append({"rho": float(rho), "T": int(T), "rate": v["ewc_point"]["rate"],
                        "mcse": v["ewc_point"]["mcse"]})
    return out
