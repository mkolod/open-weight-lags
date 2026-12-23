"""Simulated score tables and lag series for the design checks. Copied unchanged from the internal repository; only the functions used
for the lag results are included."""
from __future__ import annotations

import numpy as np
import pandas as pd
from ailabor.analysis import p8_estimators as E
K0, K_SLOPE = 100.0, 2.0          # ECI level at 2023-02 and points per month (assumption)
CLOSED_ORGS = ["LabA", "LabB", "LabC", "LabD", "LabE"]
OPEN_ORGS = {"OpenCN1": "China", "OpenCN2": "China", "OpenUS1": "United States",
             "OpenUS2": "United States", "OpenFR": "France"}
HW_RANGE = (2.0, 6.0)             # CI half-width, ECI points [layout]


def K(m: np.ndarray | float) -> np.ndarray:
    return K0 + K_SLOPE * (np.asarray(m, float) - E.month_of("2023-02"))



def planted_lag(spec: dict, months: np.ndarray) -> np.ndarray:
    """Check 1 / 6: the planted lag in whole months. const: spec["lag"]; trend: 6 + slope x
    (months since the window's first month)/12, rounded half away from zero."""
    if spec["lag_kind"] == "const":
        return np.full(len(months), float(spec["lag"]))
    w0 = E.month_of(spec["window"][0])
    x = 6.0 + spec["slope"] * (months - w0) / 12.0
    return np.floor(x + 0.5)



def _rows(mm, val, acc, org, country, hw, rng, noise):
    obs = val + (rng.normal(0, 1, len(val)) * hw / 1.959964 if noise else 0.0)
    grp = np.where(pd.Series(acc).str.startswith("Open weights"), "Open weights",
                   np.where(pd.Series(acc).isin(["API access", "Hosted access (no API)"]),
                            "Closed weights", "Other"))
    return pd.DataFrame({"model": [f"m{i}" for i in range(len(mm))],
                         "date": pd.PeriodIndex([E.month_label(int(m)) for m in mm],
                                                freq="M").to_timestamp() + pd.Timedelta(days=14),
                         "eci": obs, "eci_true": val, "ci_low": obs - hw, "ci_high": obs + hw,
                         "organization": org, "country": country, "accessibility": acc,
                         "accessibility_group": grp})



def sim_eci_monthly(spec: dict, rng: np.random.Generator) -> pd.DataFrame:
    """Checks 1 and 6 (exact design): one frontier record a month at K(m) (API access), one
    open-weight model a month at K(m - L(m)), filler closed models below the frontier, and
    non-public models ("Limited access", "Unreleased", "Unknown") above it, which the classes must
    exclude. The table starts at spec["table_first"] (2023-02 = the real table's first month in
    check 6)."""
    grid = E.month_grid(spec["table_first"], spec["window"][1])
    n = len(grid)
    Lp = planted_lag(spec, grid)
    o_acc = rng.choice(list(E.OPEN_LABELS), n)
    o_org = rng.choice(list(OPEN_ORGS), n)
    parts = [
        (grid, K(grid), np.full(n, "API access"), rng.choice(CLOSED_ORGS, n)),
        (grid, K(grid - Lp), o_acc, o_org),
        (grid, K(grid) - np.abs(rng.normal(0, 10, n)) - 1, np.full(n, "API access"),
         rng.choice(CLOSED_ORGS, n)),
        (grid, K(grid) + 5 + np.abs(rng.normal(0, 5, n)),
         rng.choice(["Limited access", "Unreleased", "Unknown"], n), rng.choice(CLOSED_ORGS, n)),
    ]
    mm = np.concatenate([p[0] for p in parts])
    val = np.concatenate([p[1] for p in parts])
    acc = np.concatenate([p[2] for p in parts])
    org = np.concatenate([p[3] for p in parts])
    country = np.array([OPEN_ORGS.get(o, "United States") for o in org])
    hw = rng.uniform(*HW_RANGE, len(mm))
    return _rows(mm, val, acc, org, country, hw, rng, spec.get("noise", False))



def sim_eci_poisson(spec: dict, rng: np.random.Generator, first: str | None = None,
                    last: str | None = None) -> pd.DataFrame:
    """Checks 2 and 6 (step-function version): frontier records arrive Poisson (rate rF a month)
    at K(m); closed non-record models Poisson(3) at K(m) - |N(0, 10)|; open-weight models
    Poisson(rO) at K(m - D) - |N(0, so)|; non-public models Poisson(0.5) anywhere. Models are
    simulated from 36 months before the table's first month, and only those dated in the table
    (from spec["table_first"]) are kept, so a long lag can be left-censored as in the real
    table."""
    first = first or spec["table_first"]
    last = last or spec["window"][1]
    m0, m1 = E.month_of(first), E.month_of(last)
    hist = np.arange(m0 - 36, m1 + 1)
    mm, val, acc, org = [], [], [], []

    def add(ms, vs, a, o):
        mm.extend(ms)
        val.extend(vs)
        acc.extend(a)
        org.extend(o)
    for m in hist:
        k = rng.poisson(spec["rF"])
        add([m] * k, K(np.full(k, m)), ["API access"] * k, rng.choice(CLOSED_ORGS, k))
        k = rng.poisson(3)
        add([m] * k, K(np.full(k, m)) - np.abs(rng.normal(0, 10, k)) - 1, ["API access"] * k,
            rng.choice(CLOSED_ORGS, k))
        k = rng.poisson(spec["rO"])
        add([m] * k, K(np.full(k, m - spec["D"])) - np.abs(rng.normal(0, spec["so"], k)),
            rng.choice(list(E.OPEN_LABELS), k), rng.choice(list(OPEN_ORGS), k))
        k = rng.poisson(0.5)
        add([m] * k, K(np.full(k, m)) + rng.normal(0, 10, k),
            rng.choice(["Limited access", "Unreleased", "Unknown"], k), rng.choice(CLOSED_ORGS, k))
    mm, val, acc, org = map(np.asarray, (mm, val, acc, org))
    keep = mm >= m0
    mm, val, acc, org = mm[keep], val[keep], acc[keep], org[keep]
    country = np.array([OPEN_ORGS.get(o, "United States") for o in org])
    hw = rng.uniform(*HW_RANGE, len(mm))
    return _rows(mm, val, acc, org, country, hw, rng, spec.get("noise", True))



def step_truth(spec: dict, segments: int = 200, seed: int = 7) -> dict:
    """Check 2 (step-function cells): the stationary mean of L_O(t) under the Poisson process,
    from `segments` independent noiseless stretches of 156 months (2000-01 to 2012-12, models
    from 36 months before), each after a 60-month burn-in: the pooled mean and its Monte Carlo
    standard error (between-segment)."""
    rng = np.random.default_rng(seed)
    s = {**spec, "noise": False}
    grid = E.month_grid("2000-01", "2012-12")
    means = []
    for _ in range(segments):
        d = sim_eci_poisson(s, rng, "2000-01", "2012-12")
        L = E.lags(d, grid)["point"]["L"][0]
        means.append(np.nanmean(L[60:]))
    means = np.asarray(means)
    return {"mu": float(means.mean()), "mcse": float(means.std(ddof=1) / np.sqrt(len(means))),
            "segments": segments, "seed": seed}



def sim_lag_ar1(spec: dict, rng: np.random.Generator) -> np.ndarray:
    """Checks 2 and 3: L_O(t) = mu + theta t/12 + u_t with u_t AR(1) (persistence rho; rho = 1 a
    random walk started at 0) and marginal sd spec["sd"] (innovation sd sd sqrt(1 - rho^2); for
    rho = 1 the innovation sd of rho = 0.9)."""
    T, rho, sd = spec["T"], spec["rho"], spec["sd"]
    if rho >= 1:
        e = rng.normal(0, sd * np.sqrt(1 - 0.9 ** 2), T)
        u = np.cumsum(e)
    else:
        se = sd * np.sqrt(1 - rho ** 2)
        u = np.empty(T)
        u[0] = rng.normal(0, sd)
        for i in range(1, T):
            u[i] = rho * u[i - 1] + rng.normal(0, se)
    t = np.arange(T)
    return spec["mu"] + spec.get("theta", 0.0) * t / 12.0 + u
