"""Power of the monitoring plan and the four-chain hierarchical model. Copied unchanged from the internal repository; only the functions used
for the lag results are included."""
from __future__ import annotations

import numpy as np
import pandas as pd
from scipy import stats
from ailabor.analysis import p8_estimators as E
SEED = 20261111
RHO = 0.68


def _ewc_t(y: np.ndarray, ref: float) -> float:
    t = np.arange(len(y), dtype=float)
    e = E._ewc(y - ref, t, "mean", 1.0, 0.90)
    return ((e["ci_ewc"][0] + e["ci_ewc"][1]) / 2) / e["se_ewc"]



def h1_design(sd: float, reps: int = 5000, null_reps: int = 20000) -> dict:
    from ailabor.analysis import p8_sim as S
    rng = np.random.default_rng(SEED)
    schedules = {"36": [36], "24,36": [24, 36], "18,36": [18, 36], "12,24,36": [12, 24, 36]}
    Ts = sorted({T for v in schedules.values() for T in v})
    null = {}
    for T in Ts:      # size-adjusted EWC: null |t| distribution at T, rho 0.68
        null[T] = np.sort(np.abs([_ewc_t(S.sim_lag_ar1({"T": T, "rho": RHO, "sd": sd, "mu": 6.0}, rng), 6.0)
                                  for _ in range(null_reps)]))
    cells = [("H1a", d, 0.0) for d in (0.0, 3.0, -3.0, 4.5, -4.5)] + [("H1b", 0.0, th) for th in (2.0, -2.0, 4.0, -4.0)]
    res = {k: {} for k in schedules}
    for kind, d, th in cells:
        hits = {k: 0 for k in schedules}
        hits_any = {k: 0 for k in schedules}
        for _ in range(reps):
            y = S.sim_lag_ar1({"T": max(Ts), "rho": RHO, "sd": sd, "mu": 6.0 + d, "theta": th}, rng)
            pa, pb = {}, {}
            for T in Ts:
                z = y[:T]
                ta = abs(_ewc_t(z, 6.0))
                pa[T] = (1 + len(null[T]) - np.searchsorted(null[T], ta, side="left")) / (len(null[T]) + 1)
                pb[T] = E.trend_test(z)["p_union"]
            for k, looks in schedules.items():
                a = 0.05 / len(looks)
                det_a = det_b = False
                for T in looks:
                    p1, p2 = pa[T], pb[T]
                    lo, hi = sorted([(p1, "a"), (p2, "b")])
                    rej = set()
                    if lo[0] <= a / 2:
                        rej.add(lo[1])
                        if hi[0] <= a:
                            rej.add(hi[1])
                    det_a |= "a" in rej
                    det_b |= "b" in rej
                hits[k] += det_a if kind == "H1a" else det_b
                hits_any[k] += det_a or det_b
        for k in schedules:
            res[k][f"{kind}|delta={d}|trend={th}"] = {"power": hits[k] / reps, "any_rejection": hits_any[k] / reps}
    for k in schedules:
        r = res[k]
        r["mean_power_at_Delta"] = float(np.mean([r["H1a|delta=3.0|trend=0.0"]["power"], r["H1a|delta=-3.0|trend=0.0"]["power"],
                                                 r["H1b|delta=0.0|trend=2.0"]["power"], r["H1b|delta=0.0|trend=-2.0"]["power"]]))
        r["size_any_under_null"] = r["H1a|delta=0.0|trend=0.0"]["any_rejection"]
    best = sorted(schedules, key=lambda k: (-round(res[k]["mean_power_at_Delta"], 3), len(schedules[k]), max(schedules[k])))[0]
    return {"schedules": {k: v for k, v in schedules.items()}, "results": res, "chosen": best,
            "reps": reps, "null_reps": null_reps, "rho": RHO, "sd": sd}



def hier_draws(tau: pd.DataFrame, prior_mu, prior_sigma_scale=1.0, draws=4000, burn=4000, seed=1):
    """The frozen p8_estimators.hier_hazard sampler, line for line, returning the draws."""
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
        lp += -0.5 * (sig / prior_sigma_scale) ** 2 + ls
        return lp

    rng = np.random.default_rng(seed)
    k = 2 + G
    z = np.r_[np.log(max(dsum.sum(), 0.5) / max(esum.sum(), 1e-9)), np.log(0.3), np.zeros(G)]
    lp = logpost(z)
    scale = 0.3 * np.ones(k)
    keep = np.empty((draws, k))
    for it in range(burn + draws):
        prop = z + scale * rng.standard_normal(k) / np.sqrt(k)
        lpp = logpost(prop)
        if np.log(rng.uniform()) < lpp - lp:
            z, lp = prop, lpp
            if it < burn:
                scale *= 1.01
        elif it < burn:
            scale *= 0.995
        if it >= burn:
            keep[it - burn] = z
    return keep, list(g.cat.categories)



def _split_rhat(x: np.ndarray) -> float:
    n = x.shape[1] // 2
    ch = np.vstack([x[:, :n], x[:, n:2 * n]])
    m, n = ch.shape
    B = n * ch.mean(1).var(ddof=1)
    W = ch.var(1, ddof=1).mean()
    return float(np.sqrt(((n - 1) / n * W + B / n) / W))



def _ess(x: np.ndarray) -> float:
    m, n = x.shape
    xc = x - x.mean(1, keepdims=True)
    acov = np.array([np.mean([np.dot(c[:n - t], c[t:]) / n for c in xc]) for t in range(n)])
    var = (n - 1) / n * x.var(1, ddof=1).mean() + x.mean(1).var(ddof=1) if m > 1 else acov[0]
    rho = 1 - (x.var(1, ddof=1).mean() - acov) / var
    s, t = 0.0, 1
    while t + 1 < n:
        pair = rho[t] + rho[t + 1]
        if pair < 0:
            break
        s += pair
        t += 2
    return float(m * n / (1 + 2 * s))



def hier_4chains(fin: dict, cfg_seed: int, priors: dict) -> dict:
    ev = pd.DataFrame(fin["all_estimates"]["catchup"]["events"])
    g = ev.assign(group=pd.qcut(ev.level, 3, labels=["low", "mid", "high"]).astype(str))
    out = {}
    for name, key in (("mansfield_prior", "mansfield"), ("weak_prior", "weak")):
        pr = tuple(priors[key])
        chains = []
        for s in (cfg_seed, 2, 3, 4):
            d, cats = hier_draws(g[["group", "tau", "event"]], pr, seed=s)
            chains.append(d)
        X = np.stack(chains)                  # chains x draws x params
        frozen = fin["all_estimates"]["S6"][name]["mean_catchup_months"]["median"]
        if not abs(float(np.median(np.exp(-X[0][:, 0]))) - frozen) < 1e-9:
            raise SystemExit(f"{name}: chain 1 does not reproduce the frozen posterior")
        qty = {"mu": X[:, :, 0], "log_sigma": X[:, :, 1], "central_hazard_wait": np.exp(-X[:, :, 0])}
        for i, c in enumerate(cats):
            qty[f"eta_{c}"] = X[:, :, 2 + i]
            qty[f"wait_{c}"] = 1.0 / np.exp(X[:, :, 0] + np.exp(X[:, :, 1]) * X[:, :, 2 + i])
        res = {}
        for q, x in qty.items():
            ess = _ess(x)
            med = float(np.median(x))
            sd = float(x.std())
            dens = stats.gaussian_kde(x.ravel())(med)[0]
            res[q] = {"median_4chains": med, "rhat_split": _split_rhat(x), "ess_bulk": ess,
                      "mcse_median": float(np.sqrt(0.25 / ess) / dens) if dens > 0 else None,
                      "ci90": [float(np.quantile(x, 0.05)), float(np.quantile(x, 0.95))]}
        out[name] = res
    return out
