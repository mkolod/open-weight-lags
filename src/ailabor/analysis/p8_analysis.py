"""One lag definition: point series, intervals, trend. Copied unchanged from the internal repository; only the functions used
for the lag results are included."""
from __future__ import annotations

import pandas as pd
from ailabor.analysis import p8_estimators as E
DELTA = {"H1a": 3.0, "H1b": 2.0, "H1c": 0.10, "H2a": 0.10, "H2b": 0.10, "H2c": 0.10}


def _lag_block(table: pd.DataFrame, grid, w, B: int, rng, ref: float, **kw) -> dict:
    """H1a and H1b on one lag definition: point series, Rubin over ECI draws (draws only on the
    ECI scale with CIs), censoring counts, unit-root diagnostics."""
    draws = E.eci_draws(table, B, rng) if B else None
    r = E.lags(table, grid, draws, **kw)
    Lp = r["point"]["L"][0][w]
    Ld = r["draws"]["L"][:, w] if "draws" in r else None
    return {"series": Lp.tolist(), "months": [E.month_label(int(m)) for m in grid[w]],
            "h1a": E.mean_test(Lp, ref, Ld), "h1b": E.trend_test(Lp, Ld),
            "perron_yabu": E.lag_perron_yabu(Lp),
            "censored_months": int(r["point"]["censored"][0][w].sum()),
            "unit_roots": E.lag_unit_roots(Lp), "n_models": r["n_models"], "n_no_ci": r["n_no_ci"],
            "_raw": r, "_draws": draws}



def _summ(res: dict, kind: str) -> dict:
    if kind == "mean":
        return {"est": res["theta"], "ci90": res["ci90"], "ci95": res["ci95"], "p": res["p"],
                "se": res["se"], "T": res["T"]}
    if kind == "ewc":      # H1a's interval of record since 2026-11-02 (item 2 fallback)
        return {"est": res["theta"], "ci90": res["ci_ewc"], "ci95": res["ci95_ewc"],
                "p": res["p_ewc"], "se": res["se_ewc"], "nu": res["nu_ewc"], "T": res["T"],
                "nw_fixedb_rubin": {k: res[k] for k in ("ci90", "ci95", "p", "se")}}
    return {"est": res["theta"], "ci90": res["ci_union90"], "ci95": res["ci_union95"],
            "p": res["p_union"], "se3": res["se3"], "se4": res["se4"], "T": res["T"]}
