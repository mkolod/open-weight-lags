"""Paper 8 manuscript tables and number macros (v14.1), written from ../analysis/lag_record.json only.

lag_record.json holds a subset of the frozen run of 2026-11-06 01:24-01:34 UTC (tag prereg-p8-v1)
and of the post-freeze outputs, with the ECI interval corrected (see ../analysis/make_lag_record.py). Writes tables/*.tex. No estimation and no
new number: every value is a stored estimate, or arithmetic on stored values stated where it is used
(lag = 6 + theta; month index m is calendar month m mod 12 + 1 of year m div 12).

Usage (from this directory): python make_tables.py
"""
from __future__ import annotations

import hashlib
import json
import math
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
AN = HERE.parent / "analysis"
OUT = HERE / "tables"
RECORD_SHA = "9d9dc7e7466914c74bdb2df4e641b862947325f0715e059fe71dc4705b5c0636"
REF = 6.0  # H1a reference lag, months (prereg section 2)
MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()


def load() -> dict:
    raw = (AN / "lag_record.json").read_bytes()
    got = hashlib.sha256(raw).hexdigest()
    if got != RECORD_SHA:
        raise SystemExit(f"lag_record.json: sha256 {got} differs from the recorded {RECORD_SHA}")
    return json.loads(raw)


def f(x, d: int = 2, plus: bool = False) -> str:
    if x is None or (isinstance(x, float) and math.isnan(x)):
        return "--"
    s = f"{x:.{d}f}"
    if s.startswith("-"):
        return s[1:] if float(s) == 0 else "$-$" + s[1:]
    return ("$+$" + s) if plus and float(s) != 0 else s


def pval(p) -> str:
    if p is None:
        return "--"
    if p < 1e-3:
        e = int(math.floor(math.log10(p)))
        return f"\\ensuremath{{{p / 10**e:.1f}\\times10^{{{e}}}}}"
    return f"{p:.3f}"


def ci(pair, d: int = 2, shift: float = 0.0) -> str:
    return f"{f(pair[0] + shift, d)} to {f(pair[1] + shift, d)}"


def month(m: int) -> str:
    return f"{MONTHS[m % 12]} {m // 12}"


def write(name: str, body: str) -> None:
    OUT.mkdir(exist_ok=True)
    (OUT / name).write_text("% Written by make_tables.py from ../analysis/lag_record.json; do not edit.\n" + body)


def main() -> None:
    R = load()
    d = R["findings"]
    dev1 = R["deviation1"]
    L, A = d["lead"], d["all_estimates"]
    lp, lr = A["lag_primary"], A["lag_robustness"]
    M: dict[str, str] = {}

    def cir(a, d=3):
        return f"{f(a[0], d)} to {f(a[1], d)}"

    # ---- H1a, H1b --------------------------------------------------------------------------------
    h1a, h1b = L["H1a"], L["H1b"]
    M.update(
        LagMean=f(REF + h1a["est"]), LagTheta=f(h1a["est"], 2, True),
        LagNinety=ci(h1a["ci90"], 2, REF), LagNinetyFive=ci(h1a["ci95"], 2, REF),
        LagNinetyLo=f(REF + h1a["ci90"][0]), LagNinetyHi=f(REF + h1a["ci90"][1]),
        LagP=pval(h1a["p"]), LagHolm=pval(h1a["p_adj"]), LagSE=f(h1a["se"]["se"], 2), LagNu=str(h1a["se"]["nu"]),
        LagT=str(h1a["T"]), LagModels=str(h1a["n_models"]), LagNoCI=str(lp["n_no_ci"]),
        LagPower=f(h1a["power_at_delta"]["+"], 3), LagMDE=f(h1a["mde"], 1),
        LagNWNinety=ci(h1a["nw_fixedb_rubin"]["ci90"], 2, REF), LagNWNinetyFive=ci(h1a["nw_fixedb_rubin"]["ci95"], 2, REF),
        LagNWP=pval(h1a["nw_fixedb_rubin"]["p"]), LagNWse=f(h1a["nw_fixedb_rubin"]["se"]),
        LagShareBetween=f(100 * lp["h1a"]["share_between"], 0), LagMeanDraws=f(lp["h1a"]["mean_draws"]),
        LagCensored=str(lp["censored_months"]),
        TrendEst=f(h1b["est"], 2), TrendNinety=ci(h1b["ci90"]), TrendNinetyFive=ci(h1b["ci95"]),
        TrendP=pval(h1b["p"]), TrendHolm=pval(h1b["p_adj"]),
        TrendLevNinety=ci(lp["h1b"]["ci3_90"]), TrendLevP=pval(lp["h1b"]["p3"]),
        TrendDiff=f(lp["h1b"]["g4"]), TrendDiffNinety=ci(lp["h1b"]["ci4_90"]), TrendDiffP=pval(lp["h1b"]["p4"]),
        PYtheta=f(lp["perron_yabu"]["theta"]), PYp=pval(lp["perron_yabu"]["p"]),
        ADF=f(lp["unit_roots"]["adf"]["stat"]), ADFp=pval(lp["unit_roots"]["adf"]["p"]),
        DFGLS=f(lp["unit_roots"]["dfgls"]["stat"]), DFGLSp=pval(lp["unit_roots"]["dfgls"]["p"]),
        KPSS=f(lp["unit_roots"]["kpss"]["stat"], 3), KPSSp=pval(lp["unit_roots"]["kpss"]["p"]),
        RhoHat=f(dev1["rho_hat"]), DevCov=f(dev1["coverage90"], 3), DevMCSE=f(dev1["mcse"], 3),
        DevCellRho=f(dev1["cell"]["rho"], 1), DevCellT=str(dev1["cell"]["T"]),
        LagFirst=f(lp["series"][0], 0), LagMax=f(max(lp["series"]), 0), LagMin=f(min(lp["series"]), 0),
        LagLast=f(lp["series"][-1], 0),
        LagSecondHalf=f(sum(lp["series"][17:]) / len(lp["series"][17:]), 1),
        LagFirstHalf=f(sum(lp["series"][:17]) / 17, 1),
    )

    # ---- lag robustness ----------------------------------------------------------------------------
    names = {
        "follower_L_F": "Other-lab follower lag $L_F$ (open or closed; S1)",
        "epoch_rule_L_E": "Epoch's catch-up rule $L_O^E$ (significance, paired draws)",
        "unrestricted_open": "Unrestricted open-weight licenses only",
        "open_China": "Chinese open-weight models only",
        "open_United States": "US open-weight models only",
        "min_jump_records": "Frontier records larger than the ECI CI width only",
        "scale_lmarena": "LMArena text-arena rating (human preference)",
        "scale_bench_frontiermath_tiers_1_3_v2": "FrontierMath tiers 1--3",
        "scale_bench_frontiermath_tier_4_v2": "FrontierMath tier 4",
        "scale_bench_arc_agi_2_external": "ARC-AGI-2",
        "scale_bench_live_bench_external": "LiveBench",
        "scale_bench_simplebench_external": "SimpleBench",
        "scale_bench_metr_time_horizons_external": "METR time horizons (Epoch's copy; aggregate lag only)",
    }
    rows = ["\\textbf{Primary} $L_O$ (ECI, all open-weight classes) & "
            f"\\textbf{{{M['LagMean']}}} & {M['LagNinety']} & {M['LagP']} & {ci(lp['h1a']['ci90'], 2, REF)} & "
            f"{f(lp['h1b']['theta'])} & {ci(lp['h1b']['ci_union90'])} & {lp['h1a']['T']} \\\\ \\midrule"]
    for k, lab in names.items():
        v = lr[k]
        rec = v["h1a_record"]
        cen = v.get("censored_months")
        cen_s = "\\textsuperscript{a}" if cen else ""
        rows.append(f"{lab}{cen_s} & {f(REF + rec['est'])} & {ci(rec['ci90'], 2, REF)} & {pval(rec['p'])} & "
                    f"{ci(rec['nw_fixedb_rubin']['ci90'], 2, REF)} & {f(v['h1b']['theta'])} & "
                    f"{ci(v['h1b']['ci_union90'])} & {rec['T']} \\\\")
    write("lagrob.tex", "\n".join(rows) + "\n")
    key = {"follower_L_F": "LF", "epoch_rule_L_E": "LE", "unrestricted_open": "Unres", "open_China": "China",
           "open_United States": "US", "min_jump_records": "Jump", "scale_lmarena": "Arena",
           "scale_bench_metr_time_horizons_external": "METR", "scale_bench_simplebench_external": "Simple",
           "scale_bench_live_bench_external": "Live", "scale_bench_arc_agi_2_external": "Arc",
           "scale_bench_frontiermath_tiers_1_3_v2": "FMa", "scale_bench_frontiermath_tier_4_v2": "FMb"}
    for k, nm in key.items():
        rec = lr[k]["h1a_record"]
        M[nm + "Mean"] = f(REF + rec["est"])
        M[nm + "Ninety"] = ci(rec["ci90"], 2, REF)
        M[nm + "NinetyFive"] = ci(rec["ci95"], 2, REF)
        M[nm + "P"] = pval(rec["p"])
        M[nm + "Trend"] = f(lr[k]["h1b"]["theta"])
        M[nm + "TrendNinety"] = ci(lr[k]["h1b"]["ci_union90"])
        M[nm + "T"] = str(rec["T"])
    M["METRCensored"] = str(lr["scale_bench_metr_time_horizons_external"]["censored_months"])

    # ---- follower lag S1 and catch-up -------------------------------------------------------------
    s1, s1t = L["S1_level"], L["S1_trend"]
    M.update(FolMean=f(REF + s1["est"]), FolNinety=ci(s1["ci90"], 2, REF), FolNinetyFive=ci(s1["ci95"], 2, REF),
             FolP=pval(s1["p"]), FolNWNinety=ci(s1["nw_fixedb_rubin"]["ci90"], 2, REF),
             FolNWP=pval(s1["nw_fixedb_rubin"]["p"]),
             FolTrend=f(s1t["est"]), FolTrendNinety=ci(s1t["ci90"]), FolTrendP=pval(s1t["p"]))
    cu = A["catchup"]
    ev = cu["events"]
    km = cu["km"]
    M.update(KMn=str(km["n"]), KMevents=str(km["events"]), KMmedian=f(km["median"], 0),
             KMci=f"{f(km['median_ci95'][0], 0)} to {f(km['median_ci95'][1], 0)}",
             KMcens=str(km["n"] - km["events"]),
             FrontierFirst=f(ev[0]["level"], 1), FrontierLast=f(ev[-1]["level"], 1),
             FrontierFirstMonth=month(ev[0]["month"]), FrontierLastMonth=month(ev[-1]["month"]))
    X = R["v14"]
    base = X["B2_files"]["rows"]["i_nov3_full"]["events"]
    rows = []
    for e, b, r in zip(ev, base, X["A_alone"]["events"], strict=True):
        if month(e["month"]) != month(int(b["month"][:4]) * 12 + int(b["month"][5:]) - 1) or b["model"] != r["record"]:
            raise SystemExit("record tables differ")
        tau = f"{e['tau']}" if e["event"] else f"open after {e['tau']}"
        oth = f"{r['tau']}" if r["event"] else f"open after {r['tau']}"
        rows.append(f"{month(e['month'])} & {b['model']} & {f(e['level'], 2)} & {tau} & {oth} \\\\")
    write("supp_catchup.tex", "\n".join(rows) + "\n")
    s6 = A["S6"]
    for pk, nm in (("mansfield_prior", "Mans"), ("weak_prior", "Weak")):
        mc = s6[pk]["mean_catchup_months"]
        M[nm + "Med"] = f(mc["median"], 1)
        M[nm + "Ninety"] = ci(mc["ci90"], 1)
        M[nm + "NinetyFive"] = ci(mc["ci95"], 1)
        for g in ("low", "mid", "high"):
            gg = s6[pk]["by_group"][g]
            M[nm + g.capitalize()] = f(gg["median"], 1)
            M[nm + g.capitalize() + "Ninety"] = ci(gg["ci90"], 1)
        M[nm + "Sigma"] = f(s6[pk]["sigma"]["median"], 2)
        M[nm + "Acc"] = f(s6[pk]["acceptance"], 2)
        M[nm + "Draws"] = f"{s6[pk]['draws']:,}"

    # ---- headline table ------------------------------------------------------------------------------
    def pw_(h):
        p = h.get("power_at_delta")
        return "--" if not p else (f(p["+"], 2) if p["+"] == p["-"] else f"{f(p['+'], 2)} / {f(p['-'], 2)}")
    rows = [
        f"H1a mean lag (months) & \\textbf{{{M['LagMean']}}} & {M['LagNinety'].replace(' to ', '--')} & {M['LagNinetyFive'].replace(' to ', '--')} & {M['LagP']} & {M['LagHolm']} & 3 & {pw_(h1a)} & \\lab{{{h1a["label"]}}} \\\\",
        f"H1b trend (months/year) & \\textbf{{{M['TrendEst']}}} & {M['TrendNinety'].replace(' to ', '--')} & {M['TrendNinetyFive'].replace(' to ', '--')} & {M['TrendP']} & {M['TrendHolm']} & 2 & {pw_(h1b)} & \\lab{{{h1b['label']}}} \\\\",
    ]
    write("headline.tex", "\n".join(rows) + "\n")

    # ---- post-freeze analyses -----------------------------------------------------------------------
    v3 = R["v3"]
    kc = v3["item4_km_cluster"]
    M.update(KMclNinety=cir(kc["ci90"], 0), KMclNinetyFive=cir(kc["ci95"], 0), KMclClusters=str(kc["clusters"]),
             KMclUndef=str(kc["undefined_medians"]))
    ea = v3["item5_ewc_size_adjusted"]
    M.update(SAcNinety=f(ea["c90"], 2), SAcNinetyFive=f(ea["c95"], 2), SAnom=f(ea["nominal_c90_t4"], 2),
             SANinety=cir(ea["ci90"], 2), SANinetyFive=cir(ea["ci95"], 2), SAp=pval(ea["p_size_adjusted"]),
             SAreps=f"{ea['reps']:,}")
    names9 = {"scale_bench_live_bench_external": "LiveBench", "scale_bench_frontiermath_tiers_1_3_v2": "FrontierMath 1--3",
              "scale_bench_frontiermath_tier_4_v2": "FrontierMath 4", "scale_bench_arc_agi_2_external": "ARC-AGI-2",
              "scale_bench_metr_time_horizons_external": "METR time horizons", "scale_bench_simplebench_external": "SimpleBench"}
    rows = []
    for k, lab in names9.items():
        v = v3["item9_common_window"][k]
        rows.append(f"{lab} & {v['first']}--{v['last']} ({v['T']}) & {f(v['benchmark']['mean'])} & {cir(v['benchmark']['ci90'], 2)} & "
                    f"{f(v['primary']['mean'])} & {cir(v['primary']['ci90'], 2)} & {f(v['benchmark']['trend'])} & {cir(v['benchmark']['trend_ci90'], 2)} \\\\")
    write("supp_common.tex", "\n".join(rows) + "\n")
    t1 = v3["item10_tipping_h1"]
    M.update(TipAnec=f(t1["H1a"]["detect_abs_necessary"], 1), TipAsure=f(t1["H1a"]["detect_abs_sure"], 1),
             TipBnec=f(t1["H1b"]["detect_abs_necessary"], 1), TipBsure=f(t1["H1b"]["detect_abs_sure"], 1))
    M["InvOrgless"] = str(v3["eci_models_without_org"])
    v6 = R["v6"]
    hz = v6["item3_hier_4chains"]
    rh = [x["rhat_split"] for pr in hz.values() for x in pr.values()]
    es = [x["ess_bulk"] for pr in hz.values() for x in pr.values()]
    M.update(HzRhatMax=f(max(rh), 3), HzEssMin=f(min(es), 0), HzMansWait=f(hz["mansfield_prior"]["central_hazard_wait"]["median_4chains"], 1),
             HzWeakWait=f(hz["weak_prior"]["central_hazard_wait"]["median_4chains"], 1),
             HzMansWaitMC=f(hz["mansfield_prior"]["central_hazard_wait"]["mcse_median"], 2))
    rows = []
    for pr, lab in (("mansfield_prior", "Mansfield"), ("weak_prior", "Weak")):
        for q, x in hz[pr].items():
            qq = q.replace("_", " ")
            rows.append(f"{lab} & {qq} & {f(x['median_4chains'], 2)} & {cir(x['ci90'], 2)} & {f(x['rhat_split'], 3)} & {f(x['ess_bulk'], 0)} & {f(x['mcse_median'], 3)} \\\\")
    write("supp_hier.tex", "\n".join(rows) + "\n")
    h1d = v6["item2_h1_design"]["results"]["36"]
    M.update(MonHaPow=f(h1d["H1a|delta=3.0|trend=0.0"]["power"], 2), MonHaPowBig=f(h1d["H1a|delta=4.5|trend=0.0"]["power"], 2))

    so = R["v12"]["C3_score_only"]
    M.update(SoMed=f(so["q05_50_95"][1], 2), SoLo=f(so["q05_50_95"][0], 2), SoHi=f(so["q05_50_95"][2], 2), SoMean=f(so["draws_mean"], 2),
             SoLoTwo=f(so["q025_975"][0], 2), SoHiTwo=f(so["q025_975"][1], 2), SoB=str(so["B"]),
             SoBelow=f(100 * (1 - so["share_draws_above_point"]), 0))
    lc_ = R["v12_2"]["lag_correlated"]
    M.update(LcOrgLo=f(lc_["organization"]["q05_50_95"][0], 2), LcOrgHi=f(lc_["organization"]["q05_50_95"][2], 2),
             LcYrLo=f(lc_["release_year"]["q05_50_95"][0], 2), LcYrHi=f(lc_["release_year"]["q05_50_95"][2], 2))

    # ---- v13.2: exploratory numbers and the design rerun --------------------------------------------
    x, dg = R["v13_2"]["exploratory"], R["v13_2"]["design"]
    x6, jn, js = x["records_matched_within"]["6"], x["june_2024"], x["window_mean_joint_samples"]
    bias = [-c["bias_point"] for c in dg["corrected"]["check1"]]
    M.update(XWithin=str(x6["matched"]), XJudged=str(x6["judged"]), XSlope=f(x["lag_slope_ls"]["from_2024_07"]["slope"], 2, True),
             XGap=f(jn["gap"], 1), XJuneMed=f(jn["lag_draws"]["q05_50_95"][1], 0),
             XJuneShare=f(100 * jn["lag_draws"]["share_10_or_more"], 0),
             XJuneJoint=f(100 * jn["lag_joint_samples"]["share_10_or_more"], 0),
             XJointLo=f(js["q05_50_95"][0]), XJointMed=f(js["q05_50_95"][1]), XJointHi=f(js["q05_50_95"][2]),
             DBiasLo=f(min(bias)), DBiasHi=f(max(bias)), DNwCells=str(dg["cells_in_band"]["nw13_rubin"]),
             DEwcCells=str(dg["cells_in_band"]["ewc_point"]), DCells=str(dg["criterion_cells"]))
    for nm, vint in (("Old", "file_2026_11_03"), ("New", "file_2026_11_12")):
        for w, k in (("Sep", "from_2024_09_12"), ("Four", "from_2024"), ("Three", "from_2023")):
            M[f"Eci{nm}{w}"] = f(x["eci_frontier_trend"][vint]["public"][k]["slope"], 1)
            M[f"Eci{nm}{w}Se"] = f(x["eci_frontier_trend"][vint]["public"][k]["se"], 1)

    # ---- v14: exploratory calculations after the outside review ---------------------------------------
    al_, j1, rw = X["A_alone"], X["B1_joint"], X["B2_files"]["rows"]
    fr, fx, n12 = j1["records_reselected"], j1["records_fixed"], X["B2_files"]["nov12_samples"]
    b3, b4 = X["B3_rule"], X["B4_median"]

    def rng(q, k=1, d=0):
        return f"{f(k * q['q05_50_95'][0], d)}--{f(k * q['q05_50_95'][2], d)}"
    M.update(OthMed=f(al_["median"], 0), OthMatched=str(al_["matched"]), OthMonth=str(al_["within1"]),
             OthMax=str(max(e["tau"] for e in al_["events"] if e["event"])),
             JtN=str(j1["checks"]["samples"]), JtRec=rng(fr["records"]), JtRecMed=f(fr["records"]["q05_50_95"][1], 0),
             JtShare=rng(fr["share_within6"], 100), JtShareMed=f(100 * fr["share_within6"]["q05_50_95"][1], 0),
             JtHalf=f(100 * fr["share_of_draws_below_half"], 0), JtMed=rng(fr["median"]), JtUndef=str(fr["median"]["undefined"]),
             JtLateLo=f(j1["mean_from_2024_07_q05_50_95"][0]), JtLateHi=f(j1["mean_from_2024_07_q05_50_95"][2]),
             FxShare=rng(fx["share_within6"], 100), FxShareMed=f(100 * fx["share_within6"]["q05_50_95"][1], 0), FxMed=rng(fx["median"]),
             FxHalf=f(100 * fx["share_of_draws_below_half"], 0),
             LateMean=f(rw["i_nov3_full"]["mean_from_2024_07"]), NewMean=f(rw["iv_nov12_full"]["mean"]),
             NewCommon=f(rw["iii_nov12_common"]["mean"]), NewLate=f(rw["iv_nov12_full"]["mean_from_2024_07"]),
             NewJune=f(rw["iv_nov12_full"]["june_2024"], 0), NewLo=f(n12["window_mean_q05_50_95"][0]),
             NewHi=f(n12["window_mean_q05_50_95"][2]), NewMed=f(n12["window_mean_q05_50_95"][1]),
             NewJuneShare=f(100 * n12["june_2024_share_10_or_more"], 0),
             RuleDiff=f(b3["window"]["difference"]), RuleMayPt=f(b3["jan_may_2026"]["point"]), RuleMay=f(b3["jan_may_2026"]["approximation"]),
             RuleMayDiff=f(b3["jan_may_2026"]["difference"]), RuleJoint=f(b3["window"]["approximation_joint_samples"]),
             RuleMayJoint=f(b3["jan_may_2026"]["approximation_joint_samples"]),
             HalfMost=str(b4["at_most_within6"]), SevenLeast=str(b4["at_least_within7"]), LastTwelve=f(b4["mean_last_12"]),
             EarlyMean=f(b4["mean_jan_jun_2024"], 1), EarlySum=f(b4["lag_months_jan_jun_2024"], 0), LagSum=f(b4["lag_months"], 0))
    labs = {"i_nov3_full": "3 November, all models", "ii_nov3_common": "3 November, models in both files",
            "iii_nov12_common": "12 November scores, same models, 3 November dates and labels", "iv_nov12_full": "12 November, all models"}
    write("supp_files.tex", "\n".join(
        f"{lab} & {r['models']} & {f(r['mean'])} & {f(r['mean_from_2024_07'])} & {f(r['june_2024'], 0)} & {r['matched']} of {r['records']} & "
        f"{r['within6']} of {r['judged']} & {f(r['median'], 0)} \\\\" for k, lab in labs.items() for r in [rw[k]]) + "\n")

    # ---- main-text bibliography without verification notes (v7: notes live in the supplement) ----
    bib = (HERE / "references.bib").read_text()
    out_b, i_ = [], 0
    while True:
        k = bib.find("note = {", i_)
        if k < 0:
            out_b.append(bib[i_:])
            break
        out_b.append(bib[i_:k])
        depth, j_ = 0, k + len("note = ")
        while True:
            ch = bib[j_]
            depth += ch == "{"
            depth -= ch == "}"
            j_ += 1
            if depth == 0:
                break
        i_ = j_
    clean = "".join(out_b).replace(",\n}}", "}}").replace(",\n  }", "\n  }")
    (HERE / "references_main.bib").write_text("% Written by make_tables.py from references.bib without the verification notes; do not edit.\n" + clean)

    # ---- macros --------------------------------------------------------------------------------------
    # only the macros the manuscripts use
    tex = "".join((HERE / n).read_text() for n in ("paper.tex", "supplement.tex", "../popsci/popsci.tex"))
    used = set(re.findall(r"\\([A-Za-z]+)", tex))
    M = {k: v for k, v in M.items() if k in used}
    lines = []
    for k, v in sorted(M.items()):
        if not k.isalpha():
            raise SystemExit(f"macro name {k!r} must be letters only")
        lines.append(f"\\newcommand{{\\{k}}}{{{v}}}")
    write("macros.tex", "\n".join(lines) + "\n")
    print(f"wrote {len(M)} macros and tables to {OUT}")


if __name__ == "__main__":
    main()
