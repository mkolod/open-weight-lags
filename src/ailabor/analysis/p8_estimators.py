"""Record curves, lags, waits, and the interval and test rules of the plan (sections 1.3, 4, 6, 7, 9). Copied unchanged from the internal repository; only the functions used
for the lag results are included."""
from __future__ import annotations

import numpy as np
import pandas as pd
from scipy import stats
from ailabor.analysis import p1_rates as R
OPEN_LABELS = ("Open weights (unrestricted)", "Open weights (restricted use)",
               "Open weights (non-commercial)")
PUBLIC_LABELS = ("API access", *OPEN_LABELS, "Hosted access (no API)")
OPEN_GROUP = "Open weights"
UNRESTRICTED = "Open weights (unrestricted)"


def classes(eci: pd.DataFrame, open_class: str = "all") -> pd.DataFrame:
    """Section 1.3 [Q2]: adds `public` (API, the three open-weight labels, hosted; "Limited
    access", "Unreleased", "Unknown" and missing are excluded) and `open` (accessibility group
    "Open weights"; open_class="unrestricted" keeps only the unrestricted label, the section 9
    robustness class). An open-weight model is publicly usable by construction."""
    d = eci.copy()
    acc = d["accessibility"].astype("string")
    d["public"] = acc.isin(PUBLIC_LABELS).fillna(False).astype(bool)
    if open_class == "all":
        grp = d["accessibility_group"].astype("string")
        d["open"] = ((grp == OPEN_GROUP) | acc.isin(OPEN_LABELS)).fillna(False).astype(bool)
    elif open_class == "unrestricted":
        d["open"] = (acc == UNRESTRICTED).fillna(False).astype(bool)
    else:
        raise ValueError(open_class)
    d["open"] = d["open"] & d["public"]
    return d



def to_month(dates) -> np.ndarray:
    p = pd.PeriodIndex(pd.to_datetime(pd.Series(dates)).dt.to_period("M"), freq="M")
    return (p.year * 12 + p.month - 1).to_numpy()



def month_label(m: int) -> str:
    return f"{m // 12:04d}-{m % 12 + 1:02d}"



def month_of(label: str) -> int:
    p = pd.Period(label, freq="M")
    return p.year * 12 + p.month - 1



def month_grid(first: str, last: str) -> np.ndarray:
    return np.arange(month_of(first), month_of(last) + 1)



def record_levels(mm: np.ndarray, V: np.ndarray, mask: np.ndarray, grid: np.ndarray
                  ) -> tuple[np.ndarray, np.ndarray]:
    """Section 1.3: the record curve max{V_m : model m in mask, month_m <= t} for every t in grid
    and every row (draw) of V, with the index of the model attaining it (-inf and -1 before the
    first model). Ties keep the first model to reach the level."""
    V = np.atleast_2d(np.asarray(V, float))
    B = V.shape[0]
    ok = np.asarray(mask, bool) & np.all(np.isfinite(V), axis=0)
    idx = np.flatnonzero(ok)
    T = len(grid)
    if len(idx) == 0:
        return np.full((B, T), -np.inf), np.full((B, T), -1)
    order = idx[np.argsort(mm[idx], kind="stable")]
    vs = V[:, order]
    cm = np.maximum.accumulate(vs, axis=1)
    prev = np.concatenate([np.full((B, 1), -np.inf), cm[:, :-1]], axis=1)
    pos = np.where(vs > prev, np.arange(len(order)), -1)
    argpos = np.maximum.accumulate(pos, axis=1)
    p = np.searchsorted(mm[order], grid, side="right") - 1
    pc = np.clip(p, 0, None)
    lvl = np.where(p >= 0, cm[:, pc], -np.inf)
    arg = np.where(p >= 0, order[argpos[:, pc]], -1)
    return lvl, arg



def record_levels_min_jump(mm: np.ndarray, v: np.ndarray, width: np.ndarray, mask: np.ndarray,
                           grid: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Section 9 (H1a/H1b robustness): frontier records restricted to jumps larger than the ECI
    CI width. Models are taken in date order; a model becomes a new record only if its point
    ECI exceeds the current record by more than its own CI width (high - low). Point estimates
    only (one row)."""
    ok = np.asarray(mask, bool) & np.isfinite(v)
    idx = np.flatnonzero(ok)
    order = idx[np.argsort(mm[idx], kind="stable")]
    rec_m, rec_v, rec_i = [], [], []
    cur = -np.inf
    for i in order:
        w = width[i] if np.isfinite(width[i]) else 0.0
        if v[i] > cur + (w if np.isfinite(cur) else 0.0):
            cur = v[i]
            rec_m.append(mm[i])
            rec_v.append(v[i])
            rec_i.append(i)
    rec_m, rec_v, rec_i = map(np.asarray, (rec_m, rec_v, rec_i))
    p = np.searchsorted(rec_m, grid, side="right") - 1
    lvl = np.where(p >= 0, rec_v[np.clip(p, 0, None)] if len(rec_v) else -np.inf, -np.inf)
    arg = np.where(p >= 0, rec_i[np.clip(p, 0, None)] if len(rec_i) else -1, -1)
    return lvl[None, :], arg[None, :]



def follower_levels(mm: np.ndarray, V: np.ndarray, public: np.ndarray, org: np.ndarray,
                    grid: np.ndarray) -> np.ndarray:
    """Section 1.3: F_-l(t), the highest ECI among publicly usable models dated <= t from
    organisations other than the leader l(t) (the organisation attaining F(t)). Equal to the
    second-highest organisation record at t."""
    V = np.atleast_2d(np.asarray(V, float))
    orgs = pd.unique(pd.Series(org[public]).dropna())
    lv = np.stack([record_levels(mm, V, public & (org == o), grid)[0] for o in orgs])
    if len(orgs) < 2:
        return np.full(lv.shape[1:], -np.inf)
    return np.sort(lv, axis=0)[-2]



def lag_matrix(F: np.ndarray, O: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Section 1.3: L(t) = t - min{s <= t : F(s) >= O(t)} on the grid (rows = draws). 0 when the
    set's minimum is t itself (the same-month rule, section 4 item 2) or when O(t) is above every
    F(s), s <= t (a lag cannot be negative). NaN before the first follower model. The second
    array flags left-censoring (section 3.2): the minimum is the grid's first month, so the
    crossing may lie before the table starts."""
    F = np.atleast_2d(F)
    O = np.atleast_2d(O)
    T = F.shape[1]
    tri = np.tril(np.ones((T, T), bool))
    less = (F[:, None, :] < O[:, :, None]) & tri[None]
    sstar = less.sum(2)
    t = np.arange(T)[None, :]
    L = np.clip(t - sstar, 0, None).astype(float)
    valid = np.isfinite(O)
    L = np.where(valid, L, np.nan)
    cens = valid & (sstar == 0) & (t > 0) & (F[:, :1] > O)
    return L, cens



def eci_sd(eci: pd.DataFrame) -> np.ndarray:
    """Section 4, item 1 [Q10]: sd = (CI high - CI low) / (2 x 1.96); 0 where the CI is missing
    (the count of such models is reported by `lags`)."""
    sd = (eci["ci_high"].to_numpy(float) - eci["ci_low"].to_numpy(float)) / (2 * 1.959964)
    return np.where(np.isfinite(sd) & (sd > 0), sd, 0.0)



def eci_draws(eci: pd.DataFrame, B: int, rng: np.random.Generator) -> np.ndarray:
    """Section 4, item 1 [Q10]: B independent normal draws of every model's ECI (B x n)."""
    v = eci["eci"].to_numpy(float)
    return v[None, :] + eci_sd(eci)[None, :] * rng.standard_normal((B, len(v)))



def lags(eci: pd.DataFrame, grid: np.ndarray, draws: np.ndarray | None = None,
         which: str = "open", open_class: str = "all", subset: np.ndarray | None = None,
         min_jump: bool = False, score: str = "eci") -> dict:
    """Section 1.3 / 9: L_O(t) (which="open") or L_F(t) (which="follower") on `grid`, for the
    point estimates and (optionally) every row of `draws`. subset restricts the follower set
    (e.g. Chinese or US open-weight models only; the frontier is unchanged). min_jump: frontier
    records restricted to jumps above the CI width (point estimates only). score: the column
    holding the capability scale (ECI, Zhu theta, an LMArena rating or a single benchmark)."""
    d = classes(eci, open_class)
    mm = to_month(d["date"])
    pub = d["public"].to_numpy(bool)
    opn = d["open"].to_numpy(bool)
    if subset is not None:
        opn = opn & np.asarray(subset, bool)
    v = d[score].to_numpy(float)
    rows = {"point": v[None, :]}
    if draws is not None:
        rows["draws"] = draws
    out = {"grid": grid, "n_models": int(np.isfinite(v).sum()),
           "n_no_ci": int((eci_sd(d) == 0).sum()) if score == "eci" else None}
    for k, V in rows.items():
        if min_jump:
            if k != "point":
                continue
            width = (d["ci_high"] - d["ci_low"]).to_numpy(float)
            F, Farg = record_levels_min_jump(mm, v, width, pub, grid)
        else:
            F, Farg = record_levels(mm, V, pub, grid)
        if which == "open":
            Fol, Oarg = record_levels(mm, V, opn, grid)
        elif which == "follower":
            Fol, Oarg = follower_levels(mm, V, pub, d["organization"].to_numpy(object), grid), None
        else:
            raise ValueError(which)
        L, cens = lag_matrix(F, Fol)
        out[k] = {"F": F, "O": Fol, "L": L, "censored": cens, "F_arg": Farg, "O_arg": Oarg}
    return out



def window_slice(grid: np.ndarray, first: str, last: str) -> np.ndarray:
    return (grid >= month_of(first)) & (grid <= month_of(last))



def catchup_times(F: np.ndarray, O: np.ndarray, grid: np.ndarray, records: np.ndarray | None = None
                  ) -> pd.DataFrame:
    """Section 1.3 (event form): for each month s_e in which F rises (after the grid's first
    month), tau_e = min{t >= s_e : O(t) >= F(s_e)} - s_e, right-censored at the grid's last month
    (event = 0) if no open-weight model has reached F(s_e). records: optional boolean mask of
    grid months to keep (the min-jump robustness). One row of F and O (point estimates)."""
    F = np.asarray(F, float).ravel()
    O = np.asarray(O, float).ravel()
    T = len(F)
    rises = np.flatnonzero(np.r_[False, F[1:] > F[:-1]])
    if records is not None:
        rises = rises[np.asarray(records, bool)[rises]]
    rows = []
    for s in rises:
        hit = np.flatnonzero(O[s:] >= F[s])
        if len(hit):
            rows.append((grid[s], F[s], int(hit[0]), 1))
        else:
            rows.append((grid[s], F[s], int(T - 1 - s), 0))
    return pd.DataFrame(rows, columns=["month", "level", "tau", "event"])



def kaplan_meier(durations, events) -> dict:
    """Section 9 / 10.1 (S3, S6 context): Kaplan-Meier survival (lifelines) with its median and
    the 95% (log-log, lifelines default) interval of the median. Cross-checked against R
    survival::survfit in tests/crosscheck/test_p8_r.py."""
    from lifelines import KaplanMeierFitter
    from lifelines.utils import median_survival_times
    d = np.asarray(durations, float)
    e = np.asarray(events, int)
    if len(d) == 0:
        return {"n": 0, "median": np.nan}
    km = KaplanMeierFitter().fit(d, e)
    ci = median_survival_times(km.confidence_interval_)
    sf = km.survival_function_.iloc[:, 0]
    return {"n": len(d), "events": int(e.sum()), "median": float(km.median_survival_time_),
            "median_ci95": (float(ci.iloc[0, 0]), float(ci.iloc[0, 1])),
            "times": sf.index.to_numpy(float).tolist(), "surv": sf.to_numpy(float).tolist()}



def epoch_rule_lag(F_arg: np.ndarray, O_arg: np.ndarray, draws: np.ndarray, grid: np.ndarray,
                   p_sig: float = 0.05) -> np.ndarray:
    """Section 9, P8-AD2: L_O^E(t) = t - min{s <= t : Pr_b[ECI_o(t) > ECI_f(s)] < p_sig} with o(t)
    and f(s) the models attaining O(t) and F(s) on the point estimates and the B draws paired by
    draw; 0 if no such s. A model compared with itself is never significantly worse. A single
    series (no Rubin step)."""
    fa = np.asarray(F_arg).ravel()
    oa = np.asarray(O_arg).ravel()
    T = len(grid)
    out = np.full(T, np.nan)
    for t in range(T):
        o = oa[t]
        if o < 0:
            continue
        sig = []
        for s in range(t + 1):
            f = fa[s]
            if f < 0 or f == o:
                continue
            if np.mean(draws[:, o] > draws[:, f]) < p_sig:
                sig.append(s)
        out[t] = t - min(sig) if sig else 0.0
    return out



def hac_rows(Y: np.ndarray, t: np.ndarray, kind: str, coef: float = 1.0,
             bw_coef: float = 1.3) -> tuple[np.ndarray, np.ndarray, float]:
    """Paper 1's eq. (3)/(4) Newey-West estimator (p1_rates.hac_reg) applied to every row of Y at
    once: the tested coefficient of design(kind, t) times coef, its Bartlett HAC se with S =
    bw_coef sqrt(T) and the bandwidth ratio b = S/T. Equal to hac_reg row by row (unit test)."""
    Y = np.atleast_2d(np.asarray(Y, float))
    n = Y.shape[1]
    X, c = R.design(kind, t)
    beta = Y @ np.linalg.pinv(X).T
    U = Y - beta @ X.T
    a = R._score_weights(X, c)
    S = bw_coef * np.sqrt(n)
    se = np.sqrt(n * R.bartlett_lrv(U * a, S))
    return coef * beta[:, c], abs(coef) * se, S / n



def _ewc(y: np.ndarray, t: np.ndarray, kind: str, coef: float, level: float,
         nu_coef: float = 0.4) -> dict:
    n = len(y)
    X, c = R.design(kind, t)
    beta = np.linalg.lstsq(X, y, rcond=None)[0]
    u = y - X @ beta
    z = R._score_weights(X, c) * u
    nu = max(1, round(nu_coef * n ** (2 / 3)))
    se = abs(coef) * float(np.sqrt(n * R.ewc_lrv(z, nu)[0]))
    cv = stats.t.ppf(0.5 + level / 2, nu)
    cv95 = stats.t.ppf(0.975, nu)
    est = coef * beta[c]
    return {"se_ewc": se, "nu_ewc": nu, "ci_ewc": (est - cv * se, est + cv * se),
            "ci95_ewc": (est - cv95 * se, est + cv95 * se),
            "p_ewc": float(2 * stats.t.sf(abs(est / se), nu)) if se > 0 else np.nan}



def _rubin_se(e_d: np.ndarray, se_d: np.ndarray) -> tuple[float, float]:
    ok = np.isfinite(e_d) & np.isfinite(se_d)
    Bk = int(ok.sum())
    vb = float(e_d[ok].var(ddof=1))
    V = float((se_d[ok] ** 2).mean() + (1 + 1 / Bk) * vb)
    return float(np.sqrt(V)), float((1 + 1 / Bk) * vb / V)



def mean_test(y: np.ndarray, ref: float, Y_draws: np.ndarray | None = None,
              level: float = 0.90) -> dict:
    """Sections 6.1 and 6.3: y_t = mu + u_t, theta = mu_hat - ref; Newey-West S = 1.3 sqrt(T)
    with Paper 1's fixed-b critical values and p-value (design "mean"); with draws, Rubin's rule
    V = mean of the draws' HAC variances + (1 + 1/B) x between-draw variance (Paper 1 B12). EWC
    (nu = 0.4 T^(2/3), t(nu)) on the point series beside it."""
    y = np.asarray(y, float)
    keep = np.isfinite(y)
    y = y[keep]
    n = len(y)
    t = np.arange(n, dtype=float)
    est, se, b = hac_rows(y[None, :], t, "mean")
    mu, se_pt = float(est[0]), float(se[0])
    out = {"T": n, "mu": mu, "theta": mu - ref, "se_hac": se_pt, "b": b, "ref": ref}
    se_use = se_pt
    if Y_draws is not None:
        Yd = np.atleast_2d(Y_draws)[:, keep]
        e_d, se_d, _ = hac_rows(Yd, t, "mean")
        se_use, share = _rubin_se(e_d, se_d)
        out.update({"se_rubin": se_use, "share_between": share, "B": len(e_d),
                    "mean_draws": float(np.nanmean(e_d))})
    th = mu - ref
    out["se"] = se_use
    for lev in (level, 0.95):
        cv = R.fixedb_cv("mean", b, lev)
        out[f"ci{round(lev * 100)}"] = (th - cv * se_use, th + cv * se_use)
    out["p"] = R.fixedb_p("mean", b, th / se_use) if se_use > 0 else np.nan
    out.update(_ewc(y - ref, t, "mean", 1.0, level))
    return out

H1A_CANDIDATES = ("nw13_rubin", "nw_b0.25_rubin", "nw_b0.5_rubin", "nw_b1_rubin", "ewc_rubin",
                  "nw13_point", "nw_b0.25_point", "nw_b0.5_point", "nw_b1_point", "ewc_point")


def _mean_se_rows(Y: np.ndarray, kind: str, par: float) -> tuple[np.ndarray, np.ndarray]:
    """Row means of Y and their se for the mean design: Newey-West (kind "nw", bandwidth S = par)
    or EWC (kind "ewc", nu = par), Kiefer-Vogelsang scaling as hac_rows / _ewc."""
    Y = np.atleast_2d(np.asarray(Y, float))
    n = Y.shape[1]
    mu = Y.mean(1)
    z = (Y - mu[:, None]) / n
    lrv = R.bartlett_lrv(z, par) if kind == "nw" else R.ewc_lrv(z, int(par))
    return mu, np.sqrt(n * lrv)



def h1a_candidates(y: np.ndarray, ref: float, Y_draws: np.ndarray | None = None,
                   level: float = 0.90) -> dict:
    """Author decision 2026-11-02 (item 2; docs/decisions.md): the ten H1a interval candidates on
    one lag series. NW with S = 1.3 sqrt(T) (nw13) or S = bT (b 0.25, 0.5, 1), fixed-b critical
    values (p1_rates.fixedb_cv, design "mean"); EWC nu = round(0.4 T^(2/3)), t(nu). "_rubin": with
    draws, V = mean of the draws' variances by the same estimator + (1 + 1/B) between-draw
    variance; "_point": the point series alone. Returns {name: (lo, hi, se, cv)} for theta."""
    y = np.asarray(y, float)
    keep = np.isfinite(y)
    y = y[keep]
    n = len(y)
    th = float(y.mean()) - ref
    specs = {"nw13": ("nw", 1.3 * np.sqrt(n)), "nw_b0.25": ("nw", 0.25 * n),
             "nw_b0.5": ("nw", 0.5 * n), "nw_b1": ("nw", 1.0 * n),
             "ewc": ("ewc", max(1, round(0.4 * n ** (2 / 3))))}
    out = {}
    for name, (kind, par) in specs.items():
        cv = (R.fixedb_cv("mean", par / n, level) if kind == "nw"
              else float(stats.t.ppf(0.5 + level / 2, par)))
        se_pt = float(_mean_se_rows(y[None, :], kind, par)[1][0])
        se_rb = se_pt
        if Y_draws is not None:
            e_d, se_d = _mean_se_rows(np.atleast_2d(Y_draws)[:, keep], kind, par)
            se_rb = _rubin_se(e_d, se_d)[0]
        for suf, se in (("rubin", se_rb), ("point", se_pt)):
            out[f"{name}_{suf}"] = (th - cv * se, th + cv * se, se, cv)
    return out



def lag_rho1(y: np.ndarray) -> float:
    """Lag-1 autocorrelation of the demeaned series (biased autocovariances), the persistence
    used by ewc_coverage_at (author decision 2026-11-02, answer 2)."""
    y = np.asarray(y, float)
    v = y[np.isfinite(y)] - np.nanmean(y)
    return float(np.dot(v[1:], v[:-1]) / np.dot(v, v)) if np.dot(v, v) > 0 else np.nan



def ewc_coverage_at(rho_hat: float, T: int, table: list[dict]) -> dict:
    """Author decision 2026-11-02 (answer 2), reporting only: the dry-run coverage of H1a's EWC
    interval in the nearest check-2 AR(1) cell, by |rho - rho_hat|, then |T - T_hat|; ties go to
    the larger rho, then the larger T. rho_hat outside [min, max] of the grid is clamped and
    flagged. table rows: {"rho", "T", "rate", "mcse"}."""
    rs = sorted({float(r["rho"]) for r in table})
    r = float(np.clip(rho_hat, rs[0], rs[-1])) if np.isfinite(rho_hat) else np.nan
    if not np.isfinite(r):
        return {"rho_hat": rho_hat, "T": int(T), "coverage90": np.nan}
    best = min(table, key=lambda x: (round(abs(x["rho"] - r), 9), abs(x["T"] - T), -x["rho"],
                                     -x["T"]))
    return {"rho_hat": float(rho_hat), "T": int(T), "coverage90": float(best["rate"]),
            "mcse": float(best["mcse"]), "cell": {"rho": float(best["rho"]), "T": int(best["T"])},
            "clamped": bool(r != rho_hat), "note": "simulated (check 2 re-run, 2026-11-02); "
            "reporting only"}



def trend_test(y: np.ndarray, Y_draws: np.ndarray | None = None, level: float = 0.90) -> dict:
    """Section 6.2: theta_1b (months per year) from (3') L = a + theta t/12 + u and (4')
    Delta L = theta/12 + e, each with Paper 1's fixed-b Newey-West (Rubin over draws when
    given); the decision interval is the union of the two 90% intervals and its p-value Paper
    1's rule D4 (p1_rates.union_p)."""
    y = np.asarray(y, float)
    keep = np.isfinite(y)
    t = np.arange(len(y), dtype=float)[keep]
    y = y[keep]
    td, d = R.adjacent_diffs(t, y)
    out = {"T": len(y), "m": len(d)}
    parts = (("3", t, y, "trend", 12.0), ("4", td, d, "mean", 12.0))
    for k, tt, yy, kind, coef in parts:
        e, se, b = hac_rows(yy[None, :], tt, kind, coef)
        est, se_pt = float(e[0]), float(se[0])
        se_use = se_pt
        if Y_draws is not None:
            Yd = np.atleast_2d(Y_draws)[:, keep]
            if k == "3":
                ed, sed, _ = hac_rows(Yd, tt, kind, coef)
            else:
                Dd = np.diff(Yd, axis=1)[:, np.diff(t) == 1]
                ed, sed, _ = hac_rows(Dd, tt, kind, coef)
            se_use, share = _rubin_se(ed, sed)
            out[f"share_between{k}"] = share
        out.update({f"g{k}": est, f"se{k}_hac": se_pt, f"se{k}": se_use, f"b{k}": b})
        for lev in (level, 0.95):
            cv = R.fixedb_cv(kind, b, lev)
            out[f"ci{k}_{round(lev * 100)}"] = (est - cv * se_use, est + cv * se_use)
        out[f"p{k}"] = R.fixedb_p(kind, b, est / se_use) if se_use > 0 else np.nan
    out["theta"] = out["g3"]
    for lev in (90, 95):
        a, c = out[f"ci3_{lev}"], out[f"ci4_{lev}"]
        out[f"ci_union{lev}"] = (min(a[0], c[0]), max(a[1], c[1]))
    out["p_union"] = R.union_p(out["g3"], out["p3"], out["g4"], out["p4"])
    out.update(_ewc(y, t, "trend", 12.0, level))
    return out



def lag_perron_yabu(y: np.ndarray) -> dict:
    """Section 6.2 diagnostic: Paper 1's Perron-Yabu robust trend test (p1_rates.perron_yabu:
    Roy-Fuller corrected AR(1), super-efficient truncation, Prais-Winsten FGLS, normal critical
    values) on the lag in months (levels, no log); theta in months per year."""
    y = np.asarray(y, float)
    y = y[np.isfinite(y)]
    n = len(y)
    t = np.arange(n, dtype=float)
    X = np.column_stack([np.ones(n), t])
    u = y - X @ np.linalg.lstsq(X, y, rcond=None)[0]
    out = {}
    for name, tp in R.RF_TAU.items():
        rf = R.roy_fuller_alpha(u, tp)
        b, se = R._py_fgls(t, y, rf["alpha_used"])
        th, sth = 12 * b, 12 * se
        out[name] = {"theta": th, "se": sth, "t": th / sth if sth > 0 else np.nan,
                     "p": float(2 * stats.norm.sf(abs(th / sth))) if sth > 0 else np.nan, **rf}
    return {**out["upper_biased"], "version": "upper-biased (tau_.85)",
            "median_unbiased": out["median_unbiased"]}



def lag_unit_roots(y: np.ndarray) -> dict:
    """Section 6.1 pretest (rule 3a, diagnostic only): ADF, DF-GLS (constant; AIC lags) and KPSS
    (constant) on the lag in months (levels, no log), via arch."""
    from arch.unitroot import ADF, DFGLS, KPSS
    y = np.asarray(y, float)
    y = y[np.isfinite(y)]
    kmax = max(0, int(np.floor(len(y) ** (1 / 3))))
    out = {"n": len(y), "deterministic": "constant"}
    for name, f in (("adf", lambda: ADF(y, trend="c", max_lags=kmax, method="aic")),
                    ("dfgls", lambda: DFGLS(y, trend="c", max_lags=kmax, method="aic")),
                    ("kpss", lambda: KPSS(y, trend="c"))):
        try:
            r = f()
            out[name] = {"stat": float(r.stat), "p": float(r.pvalue), "lags": int(r.lags)}
        except Exception as e:  # noqa: BLE001 (constant series or too few points; reported)
            out[name] = {"error": str(e)[:200]}
    return out



def hier_hazard(tau: pd.DataFrame, prior_mu: tuple[float, float], prior_sigma_scale: float = 1.0,
                draws: int = 4000, burn: int = 4000, seed: int = 1) -> dict:
    """Section 10.1, S6 (HANDOFF decision 10): hierarchical exponential catch-up hazard across
    capability levels. tau: columns group, tau (months), event. log lambda_g = mu + sigma eta_g,
    eta_g ~ N(0, 1); mu ~ N(prior_mu) (centred on a Mansfield-type imitation speed, or weak);
    sigma ~ half-normal(prior_sigma_scale). Censored exponential likelihood
    sum_g d_g log lambda_g - lambda_g E_g. Adaptive random-walk Metropolis on (mu, log sigma,
    eta) (own code; recovery tested in tests/estimators/test_p8_secondary.py). Returns the
    posterior median catch-up time 1/lambda (overall: exp(-mu)) and by group, with 90%/95%
    intervals, the acceptance rate and the prior used."""
    g = tau.group.astype("category")
    G = len(g.cat.categories)
    codes = g.cat.codes.to_numpy()
    dsum = np.bincount(codes, weights=tau.event.to_numpy(float), minlength=G)
    esum = np.bincount(codes, weights=tau.tau.to_numpy(float), minlength=G)
    m0, s0 = prior_mu

    def logpost(z):
        mu, ls, eta = z[0], z[1], z[2:]
        sig = np.exp(ls)
        ll = mu + sig * eta
        lp = (dsum * ll - np.exp(ll) * esum).sum()
        lp += -0.5 * ((mu - m0) / s0) ** 2 - 0.5 * (eta ** 2).sum()
        lp += -0.5 * (sig / prior_sigma_scale) ** 2 + ls     # half-normal on sigma, Jacobian
        return lp

    rng = np.random.default_rng(seed)
    k = 2 + G
    z = np.r_[np.log(max(dsum.sum(), 0.5) / max(esum.sum(), 1e-9)), np.log(0.3), np.zeros(G)]
    lp = logpost(z)
    scale = 0.3 * np.ones(k)
    keep = np.empty((draws, k))
    acc = 0
    total = burn + draws
    for it in range(total):
        prop = z + scale * rng.standard_normal(k) / np.sqrt(k)
        lpp = logpost(prop)
        if np.log(rng.uniform()) < lpp - lp:
            z, lp = prop, lpp
            if it >= burn:
                acc += 1
            if it < burn:
                scale *= 1.01
        elif it < burn:
            scale *= 0.995
        if it >= burn:
            keep[it - burn] = z
    mu, sig = keep[:, 0], np.exp(keep[:, 1])
    lam_g = np.exp(mu[:, None] + sig[:, None] * keep[:, 2:])

    def summ(x):
        q = np.quantile(x, [0.025, 0.05, 0.5, 0.95, 0.975])
        return {"median": float(q[2]), "ci90": (float(q[1]), float(q[3])),
                "ci95": (float(q[0]), float(q[4]))}
    return {"prior_mu": list(prior_mu), "prior_sigma_scale": prior_sigma_scale,
            "mean_catchup_months": summ(np.exp(-mu)), "sigma": summ(sig),
            "by_group": {str(c): summ(1.0 / lam_g[:, i]) for i, c in enumerate(g.cat.categories)},
            "acceptance": acc / draws, "draws": draws}

LABELS = {"H1a": ("lag longer than six months", "lag shorter than six months", "about six months"),
          "H1b": ("lag lengthening", "lag shortening", "no trend of practical size"),
          "H1c": ("open weights cover most tasks", "the frontier is cheapest on most tasks",
                  "about half"),
          "H2": ("throughput accelerating", "throughput slowing",
                 "no acceleration of practical size"),
          "S": ("positive detected", "negative detected", "no difference of practical size")}


def decide(est: float, ci90: tuple, p_adj: float, delta: float, labels: tuple,
           alpha: float = 0.05) -> str:
    """Section 2: detected (with its sign) if the adjusted p < alpha (and, for union intervals,
    the decision interval excludes 0 on that side); no difference of practical size if the 90%
    interval lies inside (-delta, +delta); otherwise inconclusive."""
    pos, neg, flat = labels
    if not (np.isfinite(est) and np.isfinite(ci90[0]) and np.isfinite(ci90[1])):
        return "inconclusive"
    if np.isfinite(p_adj) and p_adj < alpha and (ci90[0] > 0 or ci90[1] < 0):
        return pos if ci90[0] > 0 else neg
    if -delta < ci90[0] and ci90[1] < delta:
        return flat
    return "inconclusive"



def family(results: dict, deltas: dict | None, method: str, alpha: float,
           labels: dict | None) -> dict:
    """Section 7: adjust p within a family (Holm for H1, BH for H2 and S1-S6) and label each
    member. results: name -> {"est", "ci90", "p"}. labels=None (S1-S6, section 10.1: "no
    confirmatory label"): q-values only."""
    names = list(results)
    p = np.array([results[k]["p"] for k in names], float)
    adj = R.holm(p) if method == "holm" else R.bh(p)
    out = {}
    for k, pa in zip(names, adj, strict=True):
        r = results[k]
        out[k] = {**r, "p_adj": float(pa), "method": method}
        if labels is not None:
            out[k]["label"] = decide(r["est"], r["ci90"], pa, deltas[k], labels[k], alpha)
            out[k]["position"] = R.margin_position(r["ci90"], deltas[k])
    return out
