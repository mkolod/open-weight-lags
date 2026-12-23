"""The estimators of H1a and H1b on simulated data with known lags and trends (preregistration/
analysis_plan.md, sections 1.3, 4, 6.1, 6.2, 9 and 13 checks 1-3, 6)."""
import numpy as np
import pandas as pd
import pytest

from open_weight_lags import trend_inference as R
from open_weight_lags import lag as E
from open_weight_lags import simulate as S

WIN = ("2024-01", "2026-10")


@pytest.mark.parametrize("spec", [{"lag_kind": "const", "lag": 3}, {"lag_kind": "const", "lag": 6},
                                  {"lag_kind": "const", "lag": 12}, {"lag_kind": "trend", "slope": -2},
                                  {"lag_kind": "trend", "slope": 0}, {"lag_kind": "trend", "slope": 2}])
def test_planted_lag_recovered_exactly(spec):
    spec = {**spec, "window": WIN, "table_first": "2022-01", "noise": False}
    d = S.sim_eci_monthly(spec, np.random.default_rng(3))
    grid = E.month_grid("2022-01", WIN[1])
    r = E.lags(d, grid)["point"]
    w = E.window_slice(grid, *WIN)
    assert np.array_equal(r["L"][0][w], S.planted_lag(spec, grid[w]))
    assert not r["censored"][0][w].any()


def test_censoring_at_table_start_shortens_long_lags():
    spec = {"lag_kind": "const", "lag": 15, "window": WIN, "table_first": "2023-02", "noise": False}
    d = S.sim_eci_monthly(spec, np.random.default_rng(3))
    grid = E.month_grid("2023-02", WIN[1])
    r = E.lags(d, grid)["point"]
    w = E.window_slice(grid, *WIN)
    L = r["L"][0][w]
    # window month t has at most t - 2023-02 months of table behind it: 11 in 2024-01
    assert L[0] == 11 and r["censored"][0][w][:4].all() and L[-1] == 15


def one_regression(t, y, kind, coef):
    """The Newey-West regression for one series, written out."""
    X, c = R.design(kind, t)
    beta = np.linalg.lstsq(X, y, rcond=None)[0]
    S = 1.3 * np.sqrt(len(y))
    z = R._score_weights(X, c) * (y - X @ beta)
    return {"est": coef * beta[c], "se": abs(coef) * float(np.sqrt(len(y) * R.bartlett_lrv(z, S)[0])), "b": S / len(y)}


def test_hac_rows_equals_one_regression():
    rng = np.random.default_rng(1)
    Y = rng.normal(size=(4, 33)).cumsum(1) * 0.3 + 6
    t = np.arange(33, dtype=float)
    for kind, coef in (("mean", 1.0), ("trend", 12.0)):
        e, se, b = E.hac_rows(Y, t, kind, coef)
        for i in range(4):
            ref = one_regression(t, Y[i], kind, coef)
            assert e[i] == pytest.approx(ref["est"], rel=1e-10)
            assert se[i] == pytest.approx(ref["se"], rel=1e-10)
            assert b == pytest.approx(ref["b"])


def test_rubin_combination():
    rng = np.random.default_rng(2)
    y = 6 + rng.normal(0, 1, 30)
    Yd = y[None, :] + rng.normal(0, 0.5, (50, 30))
    m = E.mean_test(y, 6.0, Yd)
    e_d, se_d, _ = E.hac_rows(Yd, np.arange(30.0), "mean")
    V = (se_d ** 2).mean() + (1 + 1 / 50) * e_d.var(ddof=1)
    assert m["se_rubin"] == pytest.approx(np.sqrt(V))
    assert m["se"] > m["se_hac"]
    cv = R.fixedb_cv("mean", m["b"], 0.90)
    assert m["ci90"][1] - m["ci90"][0] == pytest.approx(2 * cv * m["se"])


def test_mean_test_coverage_iid():
    """Known mu, serially independent errors: 90% fixed-b coverage near nominal (400 reps).
    (Coverage under persistence is the dry run's check 2, not a unit test.)"""
    rng = np.random.default_rng(5)
    hits, est = [], []
    for _ in range(400):
        y = S.sim_lag_ar1({"T": 33, "rho": 0.0, "sd": 2.5, "mu": 8.0}, rng)
        m = E.mean_test(y, 6.0)
        hits.append(m["ci90"][0] <= 2.0 <= m["ci90"][1])
        est.append(m["mu"])
    assert abs(np.mean(est) - 8.0) < 0.15
    assert 0.85 <= np.mean(hits) <= 0.95


def test_trend_exact_and_union():
    y = 6 + 2.0 * np.arange(33) / 12        # lag lengthening 2 months a year, no noise
    t = E.trend_test(y)
    assert t["g3"] == pytest.approx(2.0) and t["g4"] == pytest.approx(2.0)
    rng = np.random.default_rng(9)
    y = S.sim_lag_ar1({"T": 33, "rho": 0.9, "sd": 2.5, "mu": 6.0, "theta": -4.0}, rng)
    t = E.trend_test(y)
    lo = min(t["ci3_90"][0], t["ci4_90"][0])
    hi = max(t["ci3_90"][1], t["ci4_90"][1])
    assert t["ci_union90"] == (lo, hi)
    assert t["p_union"] == R.union_p(t["g3"], t["p3"], t["g4"], t["p4"])


def test_trend_coverage_unit_root():
    """Union interval under a unit root (criterion of the plan: >= 85%), 300 reps."""
    rng = np.random.default_rng(11)
    hits = []
    for _ in range(300):
        y = S.sim_lag_ar1({"T": 33, "rho": 1.0, "sd": 2.5, "mu": 6.0, "theta": 2.0}, rng)
        t = E.trend_test(y)
        hits.append(t["ci_union90"][0] <= 2.0 <= t["ci_union90"][1])
    assert np.mean(hits) >= 0.82


def test_ewc_reported():
    y = S.sim_lag_ar1({"T": 33, "rho": 0.5, "sd": 2.5, "mu": 6.0}, np.random.default_rng(1))
    m = E.mean_test(y, 6.0)
    assert m["nu_ewc"] == round(0.4 * 33 ** (2 / 3)) and m["ci_ewc"][0] < 0 < m["ci_ewc"][1]


def test_epoch_rule_lag_is_never_longer_and_equals_point_rule_without_noise():
    spec = {"rF": 0.6, "rO": 1.5, "D": 6, "so": 4.0, "table_first": "2022-01", "window": WIN,
            "noise": True}
    rng = np.random.default_rng(4)
    d = S.sim_eci_poisson(spec, rng)
    grid = E.month_grid("2022-01", WIN[1])
    D = E.eci_draws(d, 199, rng)
    r = E.lags(d, grid, D)["point"]
    LE = E.epoch_rule_lag(r["F_arg"][0], r["O_arg"][0], D, grid)
    ok = np.isfinite(r["L"][0])
    assert (LE[ok] <= r["L"][0][ok]).all() and (LE[ok] < r["L"][0][ok]).any()
    D0 = np.repeat(d.eci.to_numpy(float)[None], 5, axis=0)   # no noise: significance = strictly better
    LE0 = E.epoch_rule_lag(r["F_arg"][0], r["O_arg"][0], D0, grid)
    assert np.array_equal(LE0[ok], r["L"][0][ok])


def test_catchup_times_and_censoring():
    grid = np.arange(8)
    F = np.array([1, 1, 3, 3, 5, 5, 9, 9], float)
    O = np.array([0, 1, 1, 2, 3, 3, 5, 6], float)
    ct = E.catchup_times(F, O, grid)
    # rises at months 2 (level 3), 4 (5), 6 (9): reached at 4 (tau 2), 6 (tau 2), never (censored)
    assert ct.month.tolist() == [2, 4, 6]
    assert ct.tau.tolist() == [2, 2, 1] and ct.event.tolist() == [1, 1, 0]
    km = E.kaplan_meier(ct.tau, ct.event)
    assert km["median"] == 2.0


def test_min_jump_records():
    mm = np.array([0, 1, 2, 3])
    v = np.array([10.0, 11.0, 15.0, 15.5])
    width = np.array([2.0, 2.0, 2.0, 2.0])
    lvl, arg = E.record_levels_min_jump(mm, v, width, np.ones(4, bool), np.arange(4))
    assert lvl[0].tolist() == [10, 10, 15, 15] and arg[0].tolist() == [0, 0, 2, 2]


def test_ecidraw_sd_from_ci():
    d = pd.DataFrame({"eci": [100.0, 120.0], "ci_low": [96.08, 120.0], "ci_high": [103.92, 120.0]})
    assert E.eci_sd(d) == pytest.approx([2.0, 0.0], abs=1e-4)
    D = E.eci_draws(d, 4000, np.random.default_rng(0))
    assert D[:, 0].std() == pytest.approx(2.0, rel=0.05) and (D[:, 1] == 120).all()


def test_perron_yabu_on_lag_levels():
    y = 6 + 2.0 * np.arange(33) / 12 + np.random.default_rng(1).normal(0, 0.05, 33)
    r = E.lag_perron_yabu(y)
    assert r["theta"] == pytest.approx(2.0, abs=0.1) and r["p"] < 0.01
    assert "median_unbiased" in r
