"""The correction of the score intervals (90%, not 95%). Copied unchanged from the internal repository; only the functions used
for the lag results are included."""
from __future__ import annotations

import json
import numpy as np
from ailabor.analysis import p8_analysis as A
from ailabor.analysis import p8_estimators as E
from ailabor.analysis import p8_load as Ld
from ailabor.analysis import p8_looks as LK
from ailabor.analysis import p8_run as R
from ailabor.analysis import p8post_v12_2 as V122
from ailabor.utils import io
Z95_FROZEN = 1.959964
Z95_ONE_SIDED = 1.6448536269514722      # normal 0.95 quantile: a 90% interval is 2 x this x sd wide
AN = io.ROOT / "papers" / "p8_frontier" / "analysis"
ECI_SHA = "8c460ae734c58c09134773e2c362a56e65421175c0bba7cf8b23bc3857fef02a"
TOL = 1e-9


def sd_with(z: float):
    def eci_sd(eci):
        sd = (eci["ci_high"].to_numpy(float) - eci["ci_low"].to_numpy(float)) / (2 * z)
        return np.where(np.isfinite(sd) & (sd > 0), sd, 0.0)
    return eci_sd



def plain(x):
    """Plain JSON types; NaN becomes null, as in the frozen findings writer."""
    return json.loads(json.dumps(x, default=lambda v: v.tolist() if hasattr(v, "tolist") else str(v)),
                      parse_constant=lambda _: None)



def run(eci, alt: dict, c: dict, z: float) -> dict:
    """run_all's lag part, the score-only summary (p8post_v12), the correlated draws (p8post_v12_2)
    and the H1 tipping points (p8post_v3 item 10), all with sd = width / (2 z)."""
    E.eci_sd = sd_with(z)
    cut = R.cutoff()
    w_ = c["windows"]
    grid = E.month_grid(w_["eci_table_first"], cut)
    w = E.window_slice(grid, w_["h1"]["first"], cut)
    B = c["inference"]["B"]
    rng = np.random.default_rng(c["inference"]["seed"])
    main = A._lag_block(eci, grid, w, B, rng, 6.0)
    rob = {"follower_L_F": A._lag_block(eci, grid, w, B, rng, 6.0, which="follower"),
           "unrestricted_open": A._lag_block(eci, grid, w, B, rng, 6.0, open_class="unrestricted")}
    for k in ("China", "United States"):
        rob[f"open_{k}"] = A._lag_block(eci, grid, w, B, rng, 6.0, subset=(eci.country == k).to_numpy())
    rob["min_jump_records"] = A._lag_block(eci, grid, w, 0, rng, 6.0, min_jump=True)
    for k, t in alt.items():
        rob[f"scale_{k}"] = A._lag_block(t, grid, w, 0, rng, 6.0)
    raw = main["_raw"]["point"]
    LE = E.epoch_rule_lag(raw["F_arg"][0], raw["O_arg"][0], main["_draws"], grid)[w]
    rob["epoch_rule_L_E"] = {"series": LE.tolist(), "h1a": E.mean_test(LE, 6.0), "h1b": E.trend_test(LE)}
    for v in rob.values():
        v["h1a_record"] = A._summ(v["h1a"], "ewc")
    ct = E.catchup_times(raw["F"][0], raw["O"][0], grid)
    fam = E.family({"H1a": A._summ(main["h1a"], "ewc"), "H1b": A._summ(main["h1b"], "union")}, A.DELTA, "holm",
                   0.05, {k: E.LABELS[k] for k in ("H1a", "H1b")})
    s1 = {"S1_level": A._summ(rob["follower_L_F"]["h1a"], "ewc"), "S1_trend": A._summ(rob["follower_L_F"]["h1b"], "union")}
    means = np.nanmean(main["_raw"]["draws"]["L"][:, w], axis=1)
    pt = float(np.mean(main["series"]))
    score = {"B": len(means), "point_mean": pt, "draws_mean": float(means.mean()),
             "q05_50_95": np.percentile(means, [5, 50, 95]).tolist(),
             "q025_975": np.percentile(means, [2.5, 97.5]).tolist(),
             "min_max": [float(means.min()), float(means.max())], "sd": float(means.std(ddof=1)),
             "share_draws_above_point": float((means > pt).mean()), "T": len(main["series"])}
    frozen_eci = Ld.eci
    Ld.eci = lambda c_, raw=None: eci          # the pinned vintage, not the newest pull
    try:
        corr = V122.correlated_lag(c)
    finally:
        Ld.eci = frozen_eci
    return plain({
        "lead": {**fam, **s1},
        "lag_primary": {k: v for k, v in main.items() if not k.startswith("_")},
        "lag_robustness": {k: {kk: vv for kk, vv in v.items() if not kk.startswith("_")} for k, v in rob.items()},
        "catchup": {"events": ct.to_dict("records"), "km": E.kaplan_meier(ct.tau, ct.event)},
        "score_only": score, "lag_correlated": corr,
        "tipping_h1": LK.tipping_h1({"h1a": main["h1a"], "h1b": main["h1b"]})})



def diffs(new, old, path: str = "") -> list:
    """Every leaf of `old` that also exists in `new` and differs by more than TOL; missing keys are listed."""
    if isinstance(old, dict) and isinstance(new, dict):
        out = []
        for k, v in old.items():
            out += diffs(new[k], v, f"{path}.{k}") if k in new else [(f"{path}.{k}", "missing", v)]
        return out
    if isinstance(old, list) and isinstance(new, list) and len(old) == len(new):
        return [x for i, (a, b) in enumerate(zip(new, old, strict=True)) for x in diffs(a, b, f"{path}[{i}]")]
    if isinstance(old, (int, float)) and isinstance(new, (int, float)):
        same = abs(new - old) <= TOL
        return [] if same else [(path, new, old)]
    return [] if new == old else [(path, new, old)]
