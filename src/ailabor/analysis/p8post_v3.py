"""Checks of November 2026: cluster bootstrap of the median wait, size-adjusted interval, common windows. Copied unchanged from the internal repository; only the functions used
for the lag results are included."""
from __future__ import annotations

import numpy as np
import pandas as pd
from ailabor.analysis import p8_estimators as E
SEED = 20261111
REF = 6.0


def km_cluster_bootstrap(events: list[dict], B: int = 999, seed: int = SEED) -> dict:
    ev = pd.DataFrame(events)
    ev["cluster"] = np.where(ev.event == 1, ev.month + ev.tau, -1 - np.arange(len(ev)))
    groups = [g for _, g in ev.groupby("cluster")]
    rng = np.random.default_rng(seed)
    med, undefined = [], 0
    for _ in range(B):
        pick = rng.integers(0, len(groups), len(groups))
        s = pd.concat([groups[i] for i in pick])
        m = E.kaplan_meier(s.tau.to_numpy(float), s.event.to_numpy(int))["median"]
        if np.isfinite(m):
            med.append(m)
        else:
            undefined += 1
    med = np.asarray(med)
    return {"clusters": len(groups), "matched_months": int((ev.event == 1).groupby(ev.cluster).any().sum()),
            "B": B, "undefined_medians": undefined,
            "ci90": [float(np.quantile(med, 0.05)), float(np.quantile(med, 0.95))],
            "ci95": [float(np.quantile(med, 0.025)), float(np.quantile(med, 0.975))],
            "median_point": E.kaplan_meier(ev.tau.to_numpy(float), ev.event.to_numpy(int))["median"]}



def ewc_size_adjusted(rho: float, T: int, sd: float, reps: int = 20000, seed: int = SEED) -> dict:
    from ailabor.analysis import p8_sim as S
    rng = np.random.default_rng(seed)
    t = np.arange(T, dtype=float)
    ts = np.empty(reps)
    for i in range(reps):
        y = S.sim_lag_ar1({"T": T, "rho": rho, "sd": sd, "mu": REF}, rng)
        e = E._ewc(y - REF, t, "mean", 1.0, 0.90)
        est = (e["ci_ewc"][0] + e["ci_ewc"][1]) / 2
        ts[i] = est / e["se_ewc"]
    a = np.abs(ts)
    return {"rho": rho, "T": T, "reps": reps, "c90": float(np.quantile(a, 0.90)),
            "c95": float(np.quantile(a, 0.95)), "abs_t": a}



def common_window(fin: dict) -> dict:
    A = fin["all_estimates"]
    prim = pd.Series(A["lag_primary"]["series"], index=A["lag_primary"]["months"], dtype=float)
    out = {}
    for k, v in A["lag_robustness"].items():
        if not k.startswith("scale_bench"):
            continue
        b = pd.Series(v["series"], index=v.get("months", A["lag_primary"]["months"]), dtype=float)
        j = pd.concat([prim.rename("p"), b.rename("b")], axis=1).dropna()
        mp, mb = E.mean_test(j.p.to_numpy(), REF), E.mean_test(j.b.to_numpy(), REF)
        tp, tb = E.trend_test(j.p.to_numpy()), E.trend_test(j.b.to_numpy())
        out[k] = {"T": len(j), "first": str(j.index.min()), "last": str(j.index.max()),
                  "primary": {"mean": mp["mu"], "ci90": [REF + mp["ci_ewc"][0], REF + mp["ci_ewc"][1]],
                              "trend": tp["theta"], "trend_ci90": list(tp["ci_union90"])},
                  "benchmark": {"mean": mb["mu"], "ci90": [REF + mb["ci_ewc"][0], REF + mb["ci_ewc"][1]],
                                "trend": tb["theta"], "trend_ci90": list(tb["ci_union90"])}}
    return out
