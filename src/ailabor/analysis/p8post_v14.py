"""Paper 8 v14: exploratory calculations after the outside review of v13.2 (docs/decisions.md 2026-12-22, logged before
running). No label, no test; no stored estimate is replaced. First reproduces the stored series, records and joint-sample range.

Usage: PYTHONPATH=src python -m ailabor.analysis.p8post_v14 <raw data dir>
"""
from __future__ import annotations

import io as _io
import json
import sys
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd

from ailabor.analysis import p8_estimators as E
from ailabor.analysis import p8_load as Ld
from ailabor.analysis import p8_run as R
from ailabor.analysis import p8post_v13_1 as V131
from ailabor.analysis.p8post_v13_2 import SHA, read

AN = V131.AN
BOOT = "epoch_capabilities_index/eci_bootstraps.json"
INPUTS = "epoch_capabilities_index/processed_data_for_eci.csv"


def samples(hub: Path, eci: pd.DataFrame) -> tuple[np.ndarray, dict]:
    with zipfile.ZipFile(hub) as z:
        d = json.loads(z.read(BOOT))
    S = pd.DataFrame(d["model"]["capability_samples"], columns=d["model"]["names"])
    J = S.reindex(columns=eci.model).to_numpy(float)
    q = np.percentile(J, [5, 95], axis=0)
    chk = {"member": BOOT, "samples": len(S), "names_unique": bool(S.columns.is_unique),
           "names_equal_score_table": set(S.columns) == set(eci.model), "missing_values": int(np.isnan(J).sum()),
           "models_without_spread": eci.model[J.std(axis=0) < 1e-9].tolist(),
           "max_gap_to_published_interval": float(np.nanmax(np.abs(q - eci[["ci_low", "ci_high"]].to_numpy(float).T)))}
    if not chk["names_unique"] or not chk["names_equal_score_table"] or chk["missing_values"]:
        raise SystemExit(f"joint samples: {chk}")
    return J, chk


def waits(ev: pd.DataFrame, last: int) -> dict:
    """ev: month, tau, event. Judged: matched, or followed for six months."""
    tau, e, m = (ev[k].to_numpy() for k in ("tau", "event", "month"))
    hit = (e == 1) & (tau <= 6)
    old = last - m >= 6
    med = E.kaplan_meier(tau, e)["median"]
    return {"records": len(ev), "matched": int(e.sum()), "within6": int(hit.sum()),
            "judged": int(((e == 1) | (tau >= 6)).sum()), "within6_followed": int((hit & old).sum()),
            "followed": int(old.sum()), "median": float(med), "zero": int(((e == 1) & (tau == 0)).sum())}


def dist(x) -> dict:
    """Percentiles by order statistics; an undefined value (inf or nan) counts as above any number."""
    x = np.asarray(x, float)
    x = np.sort(np.where(np.isfinite(x), x, np.inf))
    q = [float(x[int(np.ceil(p * len(x))) - 1]) for p in (0.05, 0.5, 0.95)]
    return {"n": len(x), "undefined": int(np.isinf(x).sum()), "q05_50_95": q, "min_max": [float(x[0]), float(x[-1])]}


def summarize(rows: list[dict]) -> dict:
    d = pd.DataFrame(rows)
    out = {k: dist(d[k]) for k in ("records", "median")}
    out["share_within6"] = dist(d.within6 / d.judged)
    out["share_within6_followed"] = dist(d.within6_followed / d.followed)
    out["within6"] = dist(d.within6)
    out["share_of_draws_below_half"] = float((d.within6 / d.judged < 0.5).mean())
    out["median_counts"] = {str(k): int(v) for k, v in d["median"].value_counts(dropna=False).sort_index().items()}
    out["draws_with_zero_waits"] = int((d.zero > 0).sum())
    return out


def describe(eci: pd.DataFrame, grid: np.ndarray, w: np.ndarray) -> dict:
    p = E.lags(eci, grid)["point"]
    F, O, L = (p[k][0] for k in ("F", "O", "L"))
    ev = E.catchup_times(F, O, grid)
    lab = [E.month_label(m) for m in grid[w]]
    fa, oa = p["F_arg"][0], p["O_arg"][0]
    first = [int(np.flatnonzero(F >= O[t])[0]) if (F[: t + 1] >= O[t]).any() else int(t) for t in w]
    return {"models": int(eci.eci.notna().sum()), "mean": float(L[w].mean()), "mean_from_2024_07": float(L[w][6:].mean()),
            "june_2024": float(L[w][lab.index("2024-06")]), "series": L[w].tolist(), "months": lab, **waits(ev, grid[-1]),
            "open_best": [eci.model[oa[t]] for t in w], "first_reached_by": [eci.model[fa[s]] for s in first],
            "events": [{"month": E.month_label(r.month), "model": eci.model[fa[np.flatnonzero(grid == r.month)[0]]],
                        "level": float(r.level), "tau": int(r.tau), "event": int(r.event)} for r in ev.itertuples()]}


def alone(eci: pd.DataFrame, grid: np.ndarray, events: list[dict]) -> dict:
    d = E.classes(eci)
    mm, by = E.to_month(d.date), d.set_index("model")
    rows = []
    for e in events:
        s, org = E.month_of(e["month"]), by.organization[e["model"]]
        k = d.public.to_numpy() & d.organization.notna().to_numpy() & (d.organization != org).to_numpy() & (d.eci >= e["level"]).to_numpy()
        k &= (mm <= grid[-1])
        t = int(mm[k].min()) if k.any() else None
        if t is not None and t < s:
            raise SystemExit("a rival reached a record before it was set")
        rows.append({"month": s, "record": e["model"], "organization": org, "tau": (t if t is not None else grid[-1]) - s,
                     "event": int(t is not None),
                     "matched_by": d.model[np.flatnonzero(k & (mm == t))].tolist() if t is not None else []})
    v = pd.DataFrame(rows)
    out = waits(v, grid[-1])
    out["within1"] = int(((v.event == 1) & (v.tau <= 1)).sum())
    out["km"] = E.kaplan_meier(v.tau, v.event)
    out["events"] = v.assign(month=[E.month_label(m) for m in v.month]).to_dict("records")
    return out


def main() -> None:
    raw = Path(sys.argv[1])
    hub = read(raw / "epoch_benchmarks/2026-11-02/benchmark_data.zip", SHA["hub_2026_11_03"])
    hub12 = read(raw / "epoch_benchmarks/2026-11-12/benchmark_data.zip", SHA["hub_2026_11_12"])
    c = R.cfg()
    cut = R.cutoff()
    rec = json.loads((AN / "lag_record.json").read_text())
    al = rec["findings"]["all_estimates"]
    grid = E.month_grid(c["windows"]["eci_table_first"], cut)
    w = np.arange(len(grid))[E.window_slice(grid, c["windows"]["h1"]["first"], cut)]
    a, b = Ld.eci(c, hub), Ld.eci(c, hub12)

    base = describe(a, grid, w)
    stored = [(e["month"], e["tau"], e["event"]) for e in al["catchup"]["events"]]
    if base["series"] != al["lag_primary"]["series"] or \
            [(E.month_of(e["month"]), e["tau"], e["event"]) for e in base["events"]] != stored:
        raise SystemExit("the point series or the records differ from the stored ones")
    out = {"exploratory": True, "computed_after_results_and_review": True, "spec": "docs/decisions.md 2026-12-22, Paper 8 v14",
           "inputs_sha256": {k: SHA[k] for k in ("hub_2026_11_03", "hub_2026_11_12")}}
    out["A_alone"] = alone(a, grid, base["events"])

    # B1
    J, chk = samples(hub, a)
    res = E.lags(a, grid, J)["draws"]
    mj = res["L"][:, w].mean(axis=1)
    if not np.allclose(np.percentile(mj, [5, 50, 95]), rec["v13_2"]["exploratory"]["window_mean_joint_samples"]["q05_50_95"], atol=1e-9):
        raise SystemExit("the joint-sample range differs from the stored one")
    free = [waits(E.catchup_times(f, o, grid), grid[-1]) for f, o in zip(res["F"], res["O"], strict=True)]
    pos = {m: i for i, m in enumerate(a.model)}
    rm = np.array([E.month_of(e["month"]) for e in base["events"]])
    ri = np.array([pos[e["model"]] for e in base["events"]])
    fixed = []
    for i in range(len(J)):
        rows = []
        for m, k in zip(rm, ri, strict=True):
            s = int(m - grid[0])
            h = np.flatnonzero(res["O"][i, s:] >= J[i, k])
            rows.append((m, int(h[0]) if len(h) else len(grid) - 1 - s, int(len(h) > 0)))
        fixed.append(waits(pd.DataFrame(rows, columns=["month", "tau", "event"]), grid[-1]))
    out["B1_joint"] = {"checks": chk, "point": {k: base[k] for k in ("records", "matched", "within6", "judged", "within6_followed", "followed", "median")},
                       "window_mean_q05_50_95": np.percentile(mj, [5, 50, 95]).tolist(),
                       "mean_from_2024_07_q05_50_95": np.percentile(res["L"][:, w][:, 6:].mean(axis=1), [5, 50, 95]).tolist(),
                       "records_reselected": summarize(free), "records_fixed": summarize(fixed)}

    # B2
    both = a.model.isin(b.model)
    a2 = a[both].reset_index(drop=True)
    new = b.set_index("model").eci
    a3 = a2.assign(eci=a2.model.map(new).to_numpy(float))
    rows = {"i_nov3_full": base, "ii_nov3_common": describe(a2, grid, w), "iii_nov12_common": describe(a3, grid, w),
            "iv_nov12_full": describe(b, grid, w)}
    moved = {}
    for k in ("ii_nov3_common", "iii_nov12_common", "iv_nov12_full"):
        r = rows[k]
        moved[k] = [{"month": m, "lag_i": base["series"][j], "lag": r["series"][j], "open_i": base["open_best"][j], "open": r["open_best"][j],
                     "first_i": base["first_reached_by"][j], "first": r["first_reached_by"][j]}
                    for j, m in enumerate(base["months"]) if r["series"][j] != base["series"][j]]
    J12, chk12 = samples(hub12, b)
    r12 = E.lags(b, grid, J12)["draws"]
    m12 = r12["L"][:, w].mean(axis=1)
    out["B2_files"] = {"rows": rows, "months_that_move": moved, "nov12_samples": {
        "checks": chk12, "window_mean_q05_50_95": np.percentile(m12, [5, 50, 95]).tolist(),
        "june_2024_share_10_or_more": float((r12["L"][:, w[5]] >= 10).mean()),
        "records_reselected": summarize([waits(E.catchup_times(f, o, grid), grid[-1]) for f, o in zip(r12["F"], r12["O"], strict=True)])}}

    # B3
    P, S = np.array(base["series"]), np.array(al["lag_robustness"]["epoch_rule_L_E"]["series"])
    pt = E.lags(a, grid)["point"]
    SJ = E.epoch_rule_lag(pt["F_arg"][0], pt["O_arg"][0], J, grid)[w]
    jm = slice(base["months"].index("2026-01"), base["months"].index("2026-05") + 1)
    out["B3_rule"] = {n: {"point": float(P[s].mean()), "approximation": float(S[s].mean()), "difference": float((P[s] - S[s]).mean()),
                          "approximation_joint_samples": float(SJ[s].mean()), "point_values": P[s].tolist() if n != "window" else None,
                          "approximation_values": S[s].tolist() if n != "window" else None}
                      for n, s in (("window", slice(None)), ("jan_may_2026", jm))}
    out["B3_rule"]["joint_series"] = SJ.tolist()

    # B4
    ev = pd.DataFrame(base["events"])
    obs, cen = ev.tau[ev.event == 1].to_numpy(), ev.tau[ev.event == 0].to_numpy()
    lo = np.sort(np.r_[obs, cen + 1])          # an unresolved wait is at least one month longer than its follow-up
    hi = np.sort(np.r_[obs, np.full(len(cen), 999)])
    y24 = ev[ev.month >= "2024-01"]
    k = (len(ev) + 1) // 2 - 1
    out["B4_median"] = {"ordered_median_lowest": int(lo[k]), "ordered_median_highest": int(hi[k]), "censored_followup": sorted(cen.tolist()),
                        "waits_below6_equal6_equal7": [int((obs < 6).sum()), int((obs == 6).sum()), int((obs == 7).sum())],
                        "at_most_within6": int((obs <= 6).sum() + (cen < 6).sum()), "at_least_within7": int((obs <= 7).sum()),
                        "from_2024": {"records": len(y24), "within6": int(((y24.event == 1) & (y24.tau <= 6)).sum()),
                                      "judged": int(((y24.event == 1) | (y24.tau >= 6)).sum()),
                                      "at_most_within6": int(((y24.event == 1) & (y24.tau <= 6)).sum() + ((y24.event == 0) & (y24.tau < 6)).sum())},
                        "lag_months": float(P.sum()), "lag_months_jan_jun_2024": float(P[:6].sum()), "mean_jan_jun_2024": float(P[:6].mean()),
                        "mean_last_12": float(P[-12:].mean()), "min_max_from_2024_07": [float(P[6:].min()), float(P[6:].max())]}

    # C (list only) and D
    oa = base["open_best"]
    first = [m for i, m in enumerate(oa) if i == 0 or m != oa[i - 1]]
    d = a.set_index("model")
    out["C_open_records"] = [{"model": m, "date": str(d.date[m].date()), "eci": float(d.eci[m]), "organization": d.organization[m],
                              "license": d.accessibility[m]} for m in first]
    with zipfile.ZipFile(hub) as z:
        x = pd.read_csv(_io.BytesIO(z.read(INPUTS)))
    out["D_inputs"] = {"cells": len(x), "benchmarks": int(x.benchmark.nunique()), "cells_by_benchmark": x.benchmark.value_counts().to_dict()}
    out = V131.plain(out)
    (AN / "postfreeze/v14_exploratory.json").write_text(json.dumps(out, indent=1) + "\n")


if __name__ == "__main__":
    main()
