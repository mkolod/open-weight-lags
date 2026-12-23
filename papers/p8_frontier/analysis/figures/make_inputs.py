"""Paper 8 (v14): tidy inputs for the figures, read from ../lag_record.json (sha256-checked).

Presentation code. No estimation and no data read: every number is a stored one. The only arithmetic:
lag = 6 + theta for the lag rows stored as theta; month index m -> calendar month (m mod 12) + 1 of year
(m div 12); a catch-up date = record month + tau months. Estimates carry 90% and 95% intervals only.

Usage (repo root): python papers/p8_frontier/analysis/figures/make_inputs.py [out_dir]
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

import pandas as pd

PAPER = Path(__file__).resolve().parents[2]
RECORD = PAPER / "analysis" / "lag_record.json"
SHA = "9d9dc7e7466914c74bdb2df4e641b862947325f0715e059fe71dc4705b5c0636"
REF = 6.0


def ym(m: int) -> str:
    return f"{m // 12:04d}-{m % 12 + 1:02d}-01"


def main(out: Path) -> None:
    raw = RECORD.read_bytes()
    if hashlib.sha256(raw).hexdigest() != SHA:
        raise SystemExit("lag_record.json differs from the recorded sha256")
    rec = json.loads(raw)
    d = rec["findings"]
    L, A = d["lead"], d["all_estimates"]
    out.mkdir(parents=True, exist_ok=True)

    # 1. frontier records and catch-up
    ev = A["catchup"]["events"]
    pd.DataFrame([{"record": ym(e["month"]), "caught": ym(e["month"] + e["tau"]), "level": e["level"],
                   "tau": e["tau"], "event": e["event"]} for e in ev]).to_csv(out / "records.csv", index=False)

    # 2. lag series
    lp, lr = A["lag_primary"], A["lag_robustness"]
    rows = []
    for name, ser in (("L_O", lp["series"]), ("L_F", lr["follower_L_F"]["series"]),
                      ("L_O^E", lr["epoch_rule_L_E"]["series"])):
        rows += [{"series": name, "month": m + "-01", "lag": v} for m, v in zip(lp["months"], ser)]
    pd.DataFrame(rows).to_csv(out / "lags.csv", index=False)
    _so = rec["v14"]["B1_joint"]["window_mean_q05_50_95"]  # Epoch's 500 joint samples (author decision, v14)
    pd.DataFrame([{"series": "L_O", "mean": REF + L["H1a"]["est"], "lo90": REF + L["H1a"]["ci90"][0],
                   "hi90": REF + L["H1a"]["ci90"][1], "score_lo": _so[0], "score_hi": _so[2]},
                  {"series": "L_F", "mean": REF + L["S1_level"]["est"], "lo90": REF + L["S1_level"]["ci90"][0],
                   "hi90": REF + L["S1_level"]["ci90"][1]}]).to_csv(out / "lag_means.csv", index=False)

    # 3. lag robustness
    names = [("primary", "Primary: ECI, all open-weight classes"),
             ("epoch_rule_L_E", "Epoch's catch-up rule (significance)"),
             ("unrestricted_open", "Unrestricted licenses only"),
             ("open_China", "Chinese open weights only"),
             ("open_United States", "US open weights only"),
             ("min_jump_records", "Records above the ECI CI width"),
             ("scale_lmarena", "LMArena rating"),
             ("scale_bench_arc_agi_2_external", "ARC-AGI-2"),
             ("scale_bench_frontiermath_tiers_1_3_v2", "FrontierMath tiers 1–3"),
             ("scale_bench_frontiermath_tier_4_v2", "FrontierMath tier 4"),
             ("scale_bench_live_bench_external", "LiveBench"),
             ("scale_bench_simplebench_external", "SimpleBench"),
             ("scale_bench_metr_time_horizons_external", "METR time horizons (aggregate)"),
             ("follower_L_F", "Other-lab followers L_F (open or closed)")]
    rows = []
    for i, (k, lab) in enumerate(names):
        if k == "primary":
            h, T = L["H1a"], L["H1a"]["T"]
        else:
            h = lr[k]["h1a_record"]
            T = h["T"]
        rows.append({"order": i, "label": f"{lab} (T = {T})", "estimate": REF + h["est"],
                     "lower_0.9": REF + h["ci90"][0], "upper_0.9": REF + h["ci90"][1],
                     "lower_0.95": REF + h["ci95"][0], "upper_0.95": REF + h["ci95"][1],
                     "group": "primary" if k == "primary" else ("follower" if k == "follower_L_F" else "robust")})
    pd.DataFrame(rows).to_csv(out / "lag_robustness.csv", index=False)

    # 4. catch-up: Kaplan-Meier and S6 posteriors
    km = A["catchup"]["km"]
    pd.DataFrame({"t": km["times"], "surv": km["surv"]}).to_csv(out / "km.csv", index=False)
    evd = pd.DataFrame(A["catchup"]["events"])
    pd.DataFrame({"t": evd.loc[evd.event == 0, "tau"].to_numpy(float)}).to_csv(out / "km_censored.csv", index=False)
    grid_t = list(range(0, 17, 4))
    pd.DataFrame({"t": grid_t, "at_risk": [int((evd.tau >= t).sum()) for t in grid_t]}).to_csv(out / "km_atrisk.csv", index=False)
    rows = []
    for pk, plab in (("mansfield_prior", "Mansfield prior"), ("weak_prior", "Weak prior")):
        s = A["S6"][pk]
        for g, glab, v in [("all", "Central-hazard waiting time", s["mean_catchup_months"])] + \
                [(g, f"{g.capitalize()} tercile", s["by_group"][g]) for g in ("low", "mid", "high")]:
            rows.append({"prior": plab, "group": glab, "estimate": v["median"],
                         "lower_0.9": v["ci90"][0], "upper_0.9": v["ci90"][1],
                         "lower_0.95": v["ci95"][0], "upper_0.95": v["ci95"][1]})
    pd.DataFrame(rows).to_csv(out / "s6.csv", index=False)
    print(f"wrote tidy inputs to {out}")


if __name__ == "__main__":
    main(Path(sys.argv[1]) if len(sys.argv) > 1 else PAPER / "figures" / "data")
