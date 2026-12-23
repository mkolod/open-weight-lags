"""Newey-West and EWC variances, fixed-b critical values, the union rule, Holm and Benjamini-Hochberg. Copied unchanged from the internal repository; only the functions used
for the lag results are included."""
from __future__ import annotations

from functools import lru_cache
import numpy as np
from scipy import stats


def adjacent_diffs(t: np.ndarray, y: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Section 6.1, eq. (4): differences of adjacent months only. First differences of adjacent
    months only; returns (t of the later month, Delta y)."""
    ok = np.diff(t) == 1
    return t[1:][ok], np.diff(y)[ok]



def bartlett_lrv(z: np.ndarray, S: float) -> np.ndarray:
    """Section 6.1, eq. (3). Bartlett long-run variance of z along the last axis, weights 1 - j/S
    for j < S, with
    autocovariances divided by T (Kiefer-Vogelsang convention). z is not demeaned (OLS scores
    already sum to zero)."""
    z = np.atleast_2d(z)
    T = z.shape[-1]
    n = 1 << int(np.ceil(np.log2(2 * T)))
    f = np.fft.rfft(z, n)
    ac = np.fft.irfft(f * np.conj(f), n)[..., :T] / T
    j = np.arange(T)
    w = np.clip(1.0 - j / S, 0.0, None) if S > 0 else (j == 0).astype(float)
    return ac[..., 0] + 2.0 * (ac[..., 1:] * w[1:]).sum(-1)



def ewc_lrv(z: np.ndarray, B: int) -> np.ndarray:
    """Section 6.1 (EWC alongside eq. 3). Equal-weighted cosine LRV (Lazarus-Lewis-Stock-Watson
    2018): mean of B squared cosine
    projections sqrt(2/T) sum_t z_t cos(pi j (t - 1/2) / T)."""
    z = np.atleast_2d(z)
    T = z.shape[-1]
    t = np.arange(1, T + 1)
    C = np.sqrt(2.0 / T) * np.cos(np.pi * np.outer(np.arange(1, B + 1), t - 0.5) / T)
    return ((z @ C.T) ** 2).mean(-1)



def design(kind: str, t: np.ndarray) -> tuple[np.ndarray, int]:
    """Sections 6.1 and 7, eqs. (3)-(6). Regressors and the index of the tested coefficient. mean:
    (4); trend: (3) and (6);
    quad: (5) with tau = (t - mean t) / 12."""
    one = np.ones_like(t, dtype=float)
    if kind == "mean":
        return one[:, None], 0
    if kind == "trend":
        return np.column_stack([one, t]), 1
    if kind == "quad":
        tau = (t - t.mean()) / 12.0
        return np.column_stack([one, tau, tau**2]), 2
    raise ValueError(kind)



def _score_weights(X: np.ndarray, c: int) -> np.ndarray:
    """Row c of (X'X)^-1 X': beta_c - beta_c0 = a'u, and the HAC variance is T * LRV(a_t u_t)."""
    return np.linalg.solve(X.T @ X, X.T)[c]

FIXEDB_CACHE = "data/interim/p1/fixedb_null.npz"   # derived, deterministic (seeded); see warm()


@lru_cache(maxsize=1)
def fixedb_settings() -> tuple[int, int, int]:
    """Section 6.1: (T, reps, seed) of the fixed-b null simulation, read from
    config/p1_prereg.yaml (inference.fixedb_sim), so the frozen config governs them."""
    import yaml

    from ailabor.utils import io
    c = yaml.safe_load((io.ROOT / "config" / "p1_prereg.yaml").read_text())["inference"]
    f = c["fixedb_sim"]
    return int(f["T"]), int(f["reps"]), int(f["seed"])



def _params_key() -> str:
    T, reps, seed = fixedb_settings()
    return f"params|T={T}|reps={reps}|seed={seed}"



@lru_cache(maxsize=1)
def _disk_cache() -> dict:
    """The on-disk cache, used only if it was built with the configured settings."""
    from ailabor.utils import io
    f = io.ROOT / FIXEDB_CACHE
    if not f.exists():
        return {}
    with np.load(f) as z:
        d = {k: z[k] for k in z.files}
    if _params_key() not in d:
        return {}
    return {k: v for k, v in d.items() if not k.startswith("params|")}



def _key(kind: str, b: float) -> str:
    return f"{kind}|{b:.6f}"



@lru_cache(maxsize=256)
def fixedb_null(kind: str, b: float) -> np.ndarray:
    """Section 6.1: sorted |t| under the fixed-b null (see _fixedb_sim), from the on-disk cache
    when present (and built with the configured settings)."""
    hit = _disk_cache().get(_key(kind, b))
    return hit if hit is not None else _fixedb_sim(kind, b)



def _fixedb_sim(kind: str, b: float, T: int | None = None, reps: int | None = None,
                seed: int | None = None) -> np.ndarray:
    """Section 6.1 (fixed-b critical values, Kiefer-Vogelsang 2005). Sorted |t| under the fixed-b
    null: Bartlett NW t-statistic for the tested coefficient of
    `design(kind)` at bandwidth S = b T, with iid N(0,1) errors and T large (the fixed-b limit is
    the same for any error process satisfying an FCLT). Used for critical values and p-values.
    T, reps and seed default to config inference.fixedb_sim."""
    T0, reps0, seed0 = fixedb_settings()
    T, reps, seed = T or T0, reps or reps0, seed or seed0
    rng = np.random.default_rng(seed)
    t = np.arange(T, dtype=float)
    X, c = design(kind, t)
    a = _score_weights(X, c)
    M = np.eye(T) - X @ np.linalg.solve(X.T @ X, X.T)
    out = []
    for k in range(0, reps, 5000):
        u = rng.standard_normal((min(5000, reps - k), T))
        uh = u @ M
        lrv = bartlett_lrv(uh * a, b * T)
        out.append(np.abs(u @ a) / np.sqrt(T * lrv))
    return np.sort(np.concatenate(out))



def fixedb_cv(kind: str, b: float, level: float = 0.90) -> float:
    """Section 6.1: fixed-b two-sided critical value, the level quantile of |t|. Two-sided critical
    value: the level quantile of |t|."""
    null = fixedb_null(kind, round(b, 6))
    return float(np.quantile(null, level))



def fixedb_p(kind: str, b: float, tstat: float) -> float:
    """Section 6.1: fixed-b p-value, the simulated tail share of |t|."""
    null = fixedb_null(kind, round(b, 6))
    k = len(null) - np.searchsorted(null, abs(tstat), side="left")
    return float((k + 1) / (len(null) + 1))



def union_p(est_a: float, p_a: float, est_b: float, p_b: float) -> float:
    """Section 2 / 6.1 [B9]: p-value consistent with the union interval. Two-sided p of a
    symmetric test is twice the one-sided p in the direction of the estimate; the union excludes
    0 only if both tests reject in the same direction, so p = max(p_a, p_b) when the estimates
    share a sign and 1 when they do not."""
    if not (np.isfinite(p_a) and np.isfinite(p_b)):
        return np.nan
    if np.sign(est_a) != np.sign(est_b):
        return 1.0
    return float(max(p_a, p_b))



def hac_reg(t: np.ndarray, y: np.ndarray, kind: str, coef: float, cfg_inf: dict,
            level: float = 0.90) -> dict:
    """Section 6.1, eqs. (3)-(6). OLS of y on design(kind, t); the tested coefficient times `coef`
    is the estimand (e.g.
    -12 for g). Returns NW fixed-b, EWC and Andrews-bandwidth inference for it."""
    n = len(y)
    X, c = design(kind, t)
    beta = np.linalg.lstsq(X, y, rcond=None)[0]
    u = y - X @ beta
    a = _score_weights(X, c)
    z = a * u
    S = cfg_inf.get("nw_bandwidth_coef", 1.3) * np.sqrt(n)
    b = S / n
    se = float(np.sqrt(n * bartlett_lrv(z, S)[0]))
    est = coef * beta[c]
    se_e = abs(coef) * se
    cv = fixedb_cv(kind, b, level)
    p = fixedb_p(kind, b, est / se_e) if se_e > 0 else np.nan
    nu = max(1, round(cfg_inf.get("ewc_nu_coef", 0.4) * n ** (2 / 3)))
    se_ewc = abs(coef) * float(np.sqrt(n * ewc_lrv(z, nu)[0]))
    cv_ewc = stats.t.ppf(0.5 + level / 2, nu)
    # Andrews (1991) AR(1) plug-in bandwidth for the Bartlett kernel, normal critical values.
    rho = float(np.clip(np.corrcoef(z[:-1], z[1:])[0, 1], -0.97, 0.97)) if n > 3 else 0.0
    a1 = 4 * rho**2 / ((1 - rho) ** 2 * (1 + rho) ** 2)
    S_and = max(1.0, 1.1447 * (a1 * n) ** (1 / 3))
    se_and = abs(coef) * float(np.sqrt(n * bartlett_lrv(z, S_and)[0]))
    zc = stats.norm.ppf(0.5 + level / 2)
    return {"est": float(est), "se": se_e, "b": b, "S": S, "cv": cv,
            "ci": (est - cv * se_e, est + cv * se_e), "p": p,
            "se_ewc": se_ewc, "nu_ewc": nu, "ci_ewc": (est - cv_ewc * se_ewc, est + cv_ewc * se_ewc),
            "p_ewc": float(2 * stats.t.sf(abs(est / se_ewc), nu)) if se_ewc > 0 else np.nan,
            "S_andrews": S_and, "se_andrews": se_and,
            "ci_andrews": (est - zc * se_and, est + zc * se_and),
            "resid": u, "beta": beta, "n": n}



def holm(p: np.ndarray) -> np.ndarray:
    """Section 2 [B16]: Holm step-down adjusted p-values (NaN entries stay NaN and do not count).
    Holm step-down adjusted p-values (NaN entries stay NaN and do not count)."""
    p = np.asarray(p, float)
    out = np.full_like(p, np.nan)
    ok = np.isfinite(p)
    q = p[ok]
    n = len(q)
    order = np.argsort(q)
    adj = np.maximum.accumulate((n - np.arange(n)) * q[order])
    res = np.empty(n)
    res[order] = np.minimum(adj, 1.0)
    out[ok] = res
    return out



def bh(p: np.ndarray) -> np.ndarray:
    """Section 9: Benjamini-Hochberg q-values for the secondary sets (NaN entries stay NaN).
    Benjamini-Hochberg q-values (NaN entries stay NaN)."""
    p = np.asarray(p, float)
    out = np.full_like(p, np.nan)
    ok = np.isfinite(p)
    q = p[ok]
    n = len(q)
    if n == 0:
        return out
    order = np.argsort(q)
    v = q[order] * n / np.arange(1, n + 1)
    v = np.minimum.accumulate(v[::-1])[::-1]
    res = np.empty(n)
    res[order] = np.minimum(v, 1.0)
    out[ok] = res
    return out



def margin_position(ci, delta) -> dict | None:
    """Section 2a / ES rule 3a(4): where an interval lies relative to 0 and (-delta, +delta).
    excludes_zero: "+" (lower bound > 0), "-" (upper bound < 0) or "none"; inside: within
    (-delta, +delta); beyond: "+" (lower bound >= delta), "-" (upper bound <= -delta) or "none".
    None when the interval or delta is missing."""
    if ci is None or delta is None or not (np.isfinite(ci[0]) and np.isfinite(ci[1])):
        return None
    lo, hi = float(ci[0]), float(ci[1])
    return {"excludes_zero": "+" if lo > 0 else "-" if hi < 0 else "none",
            "inside": bool(-delta < lo and hi < delta),
            "beyond": "+" if lo >= delta else "-" if hi <= -delta else "none"}

RF_A = 10.0
RF_TAU = {"median_unbiased": -2.18, "upper_biased": -2.95}


def roy_fuller_C(tau: float, T: int, tau_pct: float, r: int = 2, a: float = RF_A) -> float:
    """C(tau) of PSY (2017) eq. 11 with p_T = 0 (see roy_fuller_alpha). When sqrt(c1) < a
    (T < a^2 / (1 + r), about 33 here) the source's third interval is empty and its second and
    fourth overlap on (-a, -sqrt(c1)]; the second (written first) takes precedence there. The
    choice matters only for tau below about -8, where the correction is small."""
    c1 = (1 + r) * T
    c2 = ((1 + r) * T - tau_pct**2 * (1 + T)) / (tau_pct * (a + tau_pct) * (1 + T))
    if tau > tau_pct:
        return -tau
    if tau > -a:
        return tau / T - (1 + r) / (tau + c2 * (tau + a))
    if tau > -np.sqrt(c1):
        return tau / T - (1 + r) / tau
    return 0.0



def roy_fuller_alpha(u: np.ndarray, tau_pct: float, r: int = 2, a: float = RF_A) -> dict:
    """Section 6.1 (robust trend test). Roy-Fuller bias-corrected AR(1) coefficient of the
    OLS-detrended series u (PSY 2017 eq. 11 with p_T = 0): alpha_M = alpha + C(tau) se(alpha),
    tau = (alpha - 1) / se(alpha) from OLS of u_t on u_{t-1}, and
      C = -tau                                         if tau > tau_pct
      C = tau / T - (1 + r) / (tau + c2 (tau + a))     if -a < tau <= tau_pct
      C = tau / T - (1 + r) / tau                      if -sqrt(c1) < tau <= -a
      C = 0                                            if tau <= -sqrt(c1)
    with c1 = (1 + r) T and c2 = [(1 + r) T - tau_pct^2 (1 + T)] / [tau_pct (a + tau_pct)(1 + T)]
    (C is continuous at tau_pct and at -a). Then the super-efficient alpha_MS = alpha_M if
    |alpha_M - 1| > T^(-1/2), else 1 (capped at 1)."""
    T = len(u)
    x, z = u[:-1], u[1:]
    alpha = float(x @ z / (x @ x))
    e = z - alpha * x
    se = float(np.sqrt((e @ e) / (len(z) - 1) / (x @ x)))
    tau = (alpha - 1) / se
    alpha_m = alpha + roy_fuller_C(tau, T, tau_pct, r, a) * se
    alpha_ms = 1.0 if abs(alpha_m - 1) <= T ** -0.5 else min(alpha_m, 1.0)
    return {"alpha_ols": alpha, "se": se, "tau": float(tau), "alpha_rf": float(alpha_m),
            "alpha_used": float(alpha_ms)}



def _py_fgls(t: np.ndarray, y: np.ndarray, alpha: float) -> tuple[float, float]:
    """Prais-Winsten FGLS of y on [1, t] with AR(1) coefficient alpha (first differences when
    alpha = 1); returns (slope, se) with the residual variance averaged over the residuals (PSY
    2017, omega^2 with p_T = 0)."""
    X = np.column_stack([np.ones(len(y)), t])
    if alpha >= 1.0:
        dy, dt = np.diff(y), np.diff(t)
        b = float((dt @ dy) / (dt @ dt))
        e = dy - b * dt
        return b, float(np.sqrt((e @ e) / len(e) / (dt @ dt)))
    w = np.sqrt(1 - alpha**2)
    yq = np.r_[w * y[0], y[1:] - alpha * y[:-1]]
    Xq = np.vstack([w * X[0], X[1:] - alpha * X[:-1]])
    b = np.linalg.lstsq(Xq, yq, rcond=None)[0]
    e = yq - Xq @ b
    V = (e @ e) / len(e) * np.linalg.inv(Xq.T @ Xq)
    return float(b[1]), float(np.sqrt(V[1, 1]))
