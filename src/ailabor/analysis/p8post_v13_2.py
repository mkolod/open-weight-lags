"""Paper 8 v13.2: exploratory numbers added after the results were seen (docs/decisions.md 2026-12-22).

No label, no test; no stored estimate is replaced. Reads the vintage-of-record ECI file, Epoch's 12 November file and
METR's Time Horizon 1.1 file. First checks that the point series equals the stored one.

Usage: PYTHONPATH=src python -m ailabor.analysis.p8post_v13_2 <raw data dir>
"""
from __future__ import annotations

import hashlib
import io as _io
import json
import sys
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

from ailabor.analysis import p8_estimators as E
from ailabor.analysis import p8_load as Ld
from ailabor.analysis import p8_run as R
from ailabor.analysis import p8post_v13_1 as V131

AN = V131.AN
SHA = {"hub_2026_11_03": V131.ECI_SHA,
       "hub_2026_11_12": "eec321045298159cbef0a47b4a72b2b5bf425eba8a6b10ef7f5c6aacb2bb0765",
       "metr": "aae31902"}


def read(path: Path, sha: str) -> Path:
    if not hashlib.sha256(path.read_bytes()).hexdigest().startswith(sha):
        raise SystemExit(f"{path} is not the recorded file")
    return path


def year(d) -> np.ndarray:
    d = pd.to_datetime(d)
    return (d.dt.year + (d.dt.dayofyear - 1) / 365.25).to_numpy(float)


def ols(x, y) -> dict:
    x, y = np.asarray(x, float), np.asarray(y, float)
    X = np.c_[np.ones_like(x), x]
    b = np.linalg.lstsq(X, y, rcond=None)[0]
    e = y - X @ b
    se = float(np.sqrt(e @ e / (len(x) - 2) * np.linalg.inv(X.T @ X)[1, 1]))
    return {"slope": float(b[1]), "se": se, "n": len(x)}


def records(t, v) -> np.ndarray:
    """Positions of the records by release date; on one date the best model comes first."""
    best, keep = -np.inf, []
    for i in np.lexsort((-np.asarray(v), np.asarray(t))):
        if v[i] > best:
            best = v[i]
            keep.append(i)
    return np.array(keep)


def dist(x) -> dict:
    x = np.asarray(x, float)
    return {"n": int(np.isfinite(x).sum()), "q05_50_95": np.nanpercentile(x, [5, 50, 95]).tolist()}


def trends(eci: pd.DataFrame) -> dict:
    out = {}
    for name, d in (("public", E.classes(eci).query("public")), ("all_labels", eci)):
        d = d[d.eci.notna()].reset_index(drop=True)
        k = records(year(d.date), d.eci.to_numpy(float))
        t, v = year(d.date)[k], d.eci.to_numpy(float)[k]
        out[name] = {w: ols(t[t >= t0], v[t >= t0])
                     for w, t0 in (("from_2024_09_12", 2024 + 255 / 366), ("from_2024", 2024.0), ("from_2023", 2023.0))}
        out[name]["last_record"] = str(d.model.iloc[k[-1]])
    return out


def metr(path: Path, hub: Path, eci: pd.DataFrame) -> dict:
    raw = yaml.safe_load(path.read_text())
    m = pd.DataFrame([(k, pd.Timestamp(str(v["release_date"])), v["metrics"]["p50_horizon_length"]["estimate"])
                      for k, v in raw["results"].items()], columns=["model", "date", "h"])
    t, h = year(m.date), m.h.to_numpy(float)
    out = {"published_days": raw["doubling_time_in_days"], "above_16h": m.model[m.h > 960].tolist()}
    for name, keep in (("all_horizons", h > 0), ("without_above_16h", h <= 960)):
        tt, hh = t[keep], np.log2(h[keep])
        k = records(tt, hh)
        out[name] = {}
        for w, t0 in (("from_2019", 0.0), ("from_2023", 2023.0), ("from_2024", 2024.0)):
            s = ols(tt[k][tt[k] >= t0], hh[k][tt[k] >= t0])
            lo, hi = s["slope"] + 1.645 * s["se"], s["slope"] - 1.645 * s["se"]
            out[name][w] = {"months": 12 / s["slope"], "ci90": [12 / lo, 12 / hi], "days": 365.25 / s["slope"], "n": s["n"]}
    with zipfile.ZipFile(hub) as z:
        ext = pd.read_csv(_io.BytesIO(z.read("metr_time_horizons_external.csv")))
        meta = pd.read_csv(_io.BytesIO(z.read("model_metadata.csv"))).dropna(subset=["model_version"])
    ext = ext[ext["METR version"].astype(str).str.contains("1.1", regex=False)]
    ext = ext.assign(group=ext["Model version"].map(dict(zip(meta.model_version, meta.model_group, strict=True))))
    j = pd.concat([eci.groupby("model").eci.max(),
                   np.log2(ext.dropna(subset=["group"]).groupby("group")["Time horizon"].max())],
                  axis=1, join="inner").dropna()
    s = ols(j.iloc[:, 0], j.iloc[:, 1])
    out["doublings_per_eci_point"] = {**s, "correlation": float(np.corrcoef(j.iloc[:, 0], j.iloc[:, 1])[0, 1])}
    return out


def main() -> None:
    raw = Path(sys.argv[1])
    hub = read(raw / "epoch_benchmarks/2026-11-02/benchmark_data.zip", SHA["hub_2026_11_03"])
    hub12 = read(raw / "epoch_benchmarks/2026-11-12/benchmark_data.zip", SHA["hub_2026_11_12"])
    th = read(raw / "metr_horizons/2026-11-12/benchmark_results_1_1.yaml", SHA["metr"])
    c = R.cfg()
    w_, cut = c["windows"], R.cutoff()
    rec = json.loads((AN / "lag_record.json").read_text())
    al = rec["findings"]["all_estimates"]
    eci = Ld.eci(c, hub)
    grid = E.month_grid(w_["eci_table_first"], cut)
    w = np.flatnonzero(np.isin(grid, grid[E.window_slice(grid, w_["h1"]["first"], cut)]))
    E.eci_sd = V131.sd_with(V131.Z95_ONE_SIDED)
    D = E.eci_draws(eci, c["inference"]["B"], np.random.default_rng(c["inference"]["seed"]))
    res = E.lags(eci, grid, D)
    F, Op, L = (res["point"][k][0] for k in ("F", "O", "L"))
    if not np.allclose(L[w], al["lag_primary"]["series"], atol=1e-9):
        raise SystemExit("the point series differs from the stored one")
    score = np.nanmean(res["draws"]["L"][:, w], axis=1)
    if not np.allclose(np.percentile(score, [5, 50, 95]), rec["v12"]["C3_score_only"]["q05_50_95"], atol=1e-9):
        raise SystemExit("the draws differ from the stored ones")

    ev = al["catchup"]["events"]
    within = {}
    for k in (6, 7):
        judged = [e for e in ev if e["event"] or e["tau"] >= k]
        within[str(k)] = {"matched": sum(e["event"] and e["tau"] <= k for e in ev), "judged": len(judged)}
    reach = {str(k): int((Op[w] >= F[w - k]).sum()) for k in (6, 7, 8)}
    jul = int(np.flatnonzero(grid[w] == E.month_of("2024-07"))[0])
    t = np.arange(len(w)) / 12
    jun, mar = (int(np.flatnonzero(grid == E.month_of(m))[0]) for m in ("2024-06", "2023-03"))
    hw = (eci.ci_high - eci.ci_low).to_numpy(float) / 2

    with zipfile.ZipFile(hub) as z:
        bs = json.loads(z.read("epoch_capabilities_index/eci_bootstraps.json"))["model"]
    S = pd.DataFrame(bs["capability_samples"], columns=bs["names"])
    J = S.reindex(columns=eci.model).to_numpy(float)
    if np.isnan(J).any() or S.columns.duplicated().any():
        raise SystemExit("the joint samples do not cover the models one to one")
    LJ = E.lags(eci, grid, J)["draws"]["L"]
    mj = np.nanmean(LJ[:, w], axis=1)
    pt = float(np.mean(L[w]))

    def june(x):
        return {**dist(x), "share_10_or_more": float((x >= 10).mean())}

    out = V131.plain({
        "exploratory": True, "computed_after_results": True,
        "spec": "docs/decisions.md 2026-12-22, Paper 8 v13.2 (logged before running)", "inputs_sha256": SHA,
        "records_matched_within": within, "months_open_reaches_frontier_k_months_earlier": {**reach, "T": len(w)},
        "lag_slope_ls": {"window": ols(t, L[w]), "from_2024_07": ols(t[jul:], L[w][jul:])},
        "june_2024": {"open_score": float(Op[jun]), "march_2023_record": float(F[mar]), "gap": float(F[mar] - Op[jun]),
                      "median_ci90_half_width": float(np.nanmedian(hw)), "lag_draws": june(res["draws"]["L"][:, jun]),
                      "lag_joint_samples": june(LJ[:, jun])},
        "window_mean_joint_samples": {**dist(mj), "share_below_point": float((mj < pt).mean())},
        "eci_frontier_trend": {"file_2026_11_03": trends(eci), "file_2026_11_12": trends(Ld.eci(c, hub12))},
        "metr": metr(th, hub12, Ld.eci(c, hub12))})
    (AN / "postfreeze/v13_2_exploratory.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
