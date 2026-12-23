"""Mean lag under correlated score errors. Copied unchanged from the internal repository; only the functions used
for the lag results are included."""
from __future__ import annotations

import numpy as np
import pandas as pd


def correlated_lag(c) -> dict:
    from ailabor.analysis import p8_estimators as E
    from ailabor.analysis import p8_load as Ld
    from ailabor.analysis import p8_run as R
    cut = R.cutoff()
    w_ = c["windows"]
    grid = E.month_grid(w_["eci_table_first"], cut)
    w = E.window_slice(grid, w_["h1"]["first"], cut)
    eci = Ld.eci(c)
    sd = E.eci_sd(eci)
    v = eci["eci"].to_numpy(float)
    B = c["inference"]["B"]
    out = {}
    for nm, grp in (("organization", eci["organization"].fillna("_none").astype(str).to_numpy()),
                    ("release_year", pd.to_datetime(eci["date"]).dt.year.astype(str).to_numpy())):
        rng = np.random.default_rng([8008, 22])
        g, gi = np.unique(grp, return_inverse=True)
        f = rng.standard_normal((B, len(g)))[:, gi]
        u = rng.standard_normal((B, len(v)))
        draws = v[None, :] + sd[None, :] * (np.sqrt(0.5) * f + np.sqrt(0.5) * u)
        r = E.lags(eci, grid, draws)
        means = np.nanmean(r["draws"]["L"][:, w], axis=1)
        out[nm] = {"q05_50_95": [float(x) for x in np.percentile(means, [5, 50, 95])], "mean": float(means.mean())}
    return out
