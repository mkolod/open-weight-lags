"""The design's simulation checks 1 and 2. Copied unchanged from the internal repository; only the functions used
for the lag results are included."""
from __future__ import annotations

import numpy as np
import yaml
from ailabor.analysis import p8_estimators as E
from ailabor.analysis import p8_sim as S
from ailabor.utils import io
CFG_FILE = io.ROOT / "config" / "p8_dryrun.yaml"
REPORT = io.ROOT / "papers" / "p8_frontier" / "analysis" / "dryrun"


def cfg() -> dict:
    return yaml.safe_load(CFG_FILE.read_text())



def window(T: int) -> tuple[str, str]:
    a = E.month_of("2024-01")
    return "2024-01", E.month_label(a + T - 1)



def cells(check: int, c: dict) -> list[dict]:
    k = c[f"check{check}"]
    out = []
    if check == 1:
        out = [dict(x) for x in k["cells"]]
    elif check == 2:
        out = [{"kind": "ar1", "T": T, "rho": r} for T in k["T"] for r in k["rho"] + k["rho_extra"]]
        out += [{"kind": "ar1", "T": T, "rho": r, "look": True} for T in k["looks"]["T"]
                for r in k["looks"]["rho"]]
        out += [{"kind": "step", "T": T, **s} for T in k["T"] for s in k["step"]["cells"]]
    elif check == 3:
        out = [{"T": T, "rho": r, "theta": th} for T in k["T"] for r in k["rho"]
               for th in k["theta"]]
        out += [{"T": T, "rho": r, "theta": 0.0, "look": True} for T in k["looks"]["T"]
                for r in k["looks"]["rho"]]
    elif check == 4:
        out = [{"kappa_open": x} for x in k["kappa_open"]]
    elif check == 5:
        out = [{"series": s, "process": p, "delta": d} for s in k["series"] for p in k["process"]
               for d in k["delta"]]
        out += [{"series": "a", "process": p, "delta": d, "phi": f} for f in k["h2a_phi"]
                for p in k["process"] for d in k["delta"]]
    elif check == 6:
        out = [{"design": "monthly", "lag": L} for L in k["lags"]]
        out += [{"design": "step", "lag": L} for L in k["lags"]]
    for i, x in enumerate(out):
        x["cell"] = i
        x["seed"] = int(k["seed"]) + 1000 * i
    return out



def reps_of(check: int, cell: dict, c: dict) -> int:
    k = c[f"check{check}"]
    if check == 1:
        return int(k["reps_noisy"])
    if check == 6 and cell["design"] == "monthly":
        return 1
    return int(k["reps"])



def _cover(ci, x):
    return bool(ci[0] <= x <= ci[1])



def rep1(cell: dict, r: int, c: dict) -> dict:
    """Check 1 (noisy part): synthetic monthly table with ECI noise at the simulated CI widths;
    bias of the window-mean lag (point estimates and mean over draws) against the planted mean."""
    k = c["check1"]
    rng = np.random.default_rng([cell["seed"], r])
    spec = {**cell, "window": window(k["T"]), "table_first": k["table_first"], "noise": True}
    d = S.sim_eci_monthly(spec, rng)
    grid = E.month_grid(k["table_first"], spec["window"][1])
    D = E.eci_draws(d, k["B_mc"], rng)
    res = E.lags(d, grid, D)
    w = E.window_slice(grid, *spec["window"])
    truth = float(S.planted_lag(spec, grid[w]).mean())
    m = E.mean_test(res["point"]["L"][0][w], c["inference"]["ref_lag"], res["draws"]["L"][:, w])
    return {"truth": truth, "Lbar_point": m["mu"], "Lbar_draws": m["mean_draws"],
            "se": m["se"], "se_hac": m["se_hac"], "b": m["b"],
            "cover90": _cover(m["ci90"], truth - m["ref"]), "cover95": _cover(m["ci95"], truth - m["ref"])}

_TRUTH: dict = {}


def step_mu(cell: dict, c: dict) -> dict:
    key = (cell["rF"], cell["rO"], cell["D"], cell["so"])
    if key not in _TRUTH:
        st = c["check2"]["step"]
        _TRUTH[key] = S.step_truth({**cell, "table_first": "2000-01"}, st["truth_segments"],
                                   st["truth_seed"])
    return _TRUTH[key]
