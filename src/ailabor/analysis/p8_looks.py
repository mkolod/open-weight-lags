"""Tipping points of the plan's first look (section 14). Copied unchanged from the internal repository; only the functions used
for the lag results are included."""
from __future__ import annotations

import numpy as np
from scipy import stats
from ailabor.analysis import p8_analysis as A
L_LOOKS = 3
ALPHA_H1 = 0.05


def _bh_levels(alpha: float, L: int, m: int) -> tuple[float, float]:
    """Inside BH (or Holm) over m members at alpha/L, a member is surely detected at
    p <= alpha/(L m) and can be detected only at p <= alpha/L (the bounds of the step rule)."""
    return alpha / (L * m), alpha / L



def tipping_t(se: float, df: float | None, delta: float, alpha: float, L: int = L_LOOKS,
              m: int = 2) -> dict:
    """Thresholds on a look's estimate (distance from the null) with a t(df) or (df None) normal
    reference and known se: 'detected' needs |est| >= cv(a) se, with a between alpha/(L m) (sure)
    and alpha/L (necessary); 'no difference of practical size' needs the 90% interval inside
    (-delta, delta), |est| < delta - cv90 se, reachable only if that is positive."""
    ppf = (lambda p: stats.t.ppf(p, df)) if df is not None else stats.norm.ppf
    a_sure, a_need = _bh_levels(alpha, L, m)
    half = delta - ppf(0.95) * se
    return {"detect_abs_sure": float(ppf(1 - a_sure / 2) * se),
            "detect_abs_necessary": float(ppf(1 - a_need / 2) * se),
            "no_difference_abs_below": float(half) if half > 0 else None,
            "se": float(se), "df": df, "alpha_sure": a_sure, "alpha_necessary": a_need}

T_LOOK_H1 = 12


def tipping_h1(first: dict, T_new: int = T_LOOK_H1, L: int = L_LOOKS,
               alpha: float = ALPHA_H1) -> dict:
    """A6 (2026-11-02): H1 tipping points for a look on T_new new months. The look's se is the
    first run's se x sqrt(T_first/T_new) (constant long-run variance). first: the first run's
    h1a (mean_test, EWC of record) and h1b (trend_test) results.
    H1a: thresholds on |est - 6| with the EWC reference t(nu) at T_new (nu = round(0.4 T^(2/3))).
    H1b: the union rule detects only if both members' intervals exclude 0; stated for a common
    estimate g3 = g4 = est (labelled), with each member's fixed-b critical value at b = 1.3
    sqrt(T_new)/T_new and its scaled se; the binding member sets each threshold."""
    from ailabor.analysis import p1_rates as R
    a, b = first["h1a"], first["h1b"]
    k = float(np.sqrt(a["T"] / T_new))
    nu = max(1, round(0.4 * T_new ** (2 / 3)))
    out = {"T_first": int(a["T"]), "T_new": T_new, "scale": k,
           "H1a": {**tipping_t(a["se_ewc"] * k, nu, A.DELTA["H1a"], alpha, L, 2),
                   "reference": 6.0}}
    a_sure, a_need = _bh_levels(alpha, L, 2)
    bw = 1.3 * np.sqrt(T_new) / T_new
    kb = float(np.sqrt(b["T"] / T_new))
    se = {"3": b["se3"] * kb, "4": b["se4"] * kb}
    kinds = {"3": "trend", "4": "mean"}

    def thr(level):
        return max(R.fixedb_cv(kinds[m], bw, level) * se[m] for m in se)
    half = A.DELTA["H1b"] - thr(0.90)
    out["H1b"] = {"detect_abs_sure": float(thr(1 - a_sure)),
                  "detect_abs_necessary": float(thr(1 - a_need)),
                  "no_difference_abs_below": float(half) if half > 0 else None,
                  "se3": se["3"], "se4": se["4"], "b": bw, "alpha_sure": a_sure,
                  "alpha_necessary": a_need, "assumption": "g3 = g4 = est"}
    return out
