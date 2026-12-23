"""Paper 8: the stand-alone script rebuilds the paper's monthly lags and records from Epoch's score table."""
import importlib
import json
import sys
from pathlib import Path

P = Path(__file__).resolve().parents[2] / "papers/p8_frontier"
sys.path.insert(0, str(P / "replication"))
T = importlib.import_module("lag_table")
G = importlib.import_module("joint_range")


def test_recovers_the_paper(tmp_path):
    s = T.main(["--out", str(tmp_path)])
    assert s["input_is_file_of_record"]
    assert (s["months"], s["lag_months"], s["records"], s["matched"]) == (34, 212, 19, 15)
    assert (s["matched_within_six"], s["judged_at_six_months"]) == (7, 17)
    for f in ("monthly_lag.csv", "records.csv", "summary.json"):
        assert (tmp_path / f).read_text() == (P / "replication/output" / f).read_text()


def test_equals_the_stored_record():
    monthly, records = T.tables(T.read(P / "replication/input/eci_scores_2026-11-03.csv")[0])
    al = json.loads((P / "analysis/lag_record.json").read_text())["findings"]["all_estimates"]
    assert [r["lag_months"] for r in monthly] == al["lag_primary"]["series"]
    assert [(T.number(r["record_month"]), r["score"], r["wait_months"], 1 - r["censored"]) for r in records] == \
        [(e["month"], e["level"], e["tau"], e["event"]) for e in al["catchup"]["events"]]


def test_12_november_equals_the_exploratory_row():
    monthly, records = T.tables(T.read(P / "replication/input/eci_scores_2026-11-12.csv")[0])
    r = json.loads((P / "analysis/lag_record.json").read_text())["v14"]["B2_files"]["rows"]["iv_nov12_full"]
    assert [x["lag_months"] for x in monthly] == r["series"]
    assert [x["wait_months"] for x in records] == [e["tau"] for e in r["events"]]


def test_a_small_case():
    def m(i, month, score, lic):
        return {"id": i, "date": month + "-01", "month": T.number(month), "score": score, "organization": i, "license": lic}
    api, op = "API access", "Open weights (unrestricted)"
    rows = [m("a", "2023-03", 100.0, api), m("b", "2024-02", 110.0, api), m("c", "2023-02", 90.0, op), m("d", "2024-05", 100.0, op)]
    monthly, records = T.tables(rows)
    lag = {r["month"]: r["lag_months"] for r in monthly}
    assert (lag["2024-04"], lag["2024-05"], lag["2024-06"]) == (14, 14, 15)
    assert [(r["model"], r["wait_months"], r["censored"]) for r in records] == [("a", 14, 0), ("b", 32, 1)]


def test_release_date_sensitivity():
    """Epoch's entry "GPT-4 Turbo (Nov 2023)" dated 6 November 2023, not 25 January 2024."""
    for vintage, total, june in (("2026-11-03", 212, 15), ("2026-11-12", 202, 7)):
        rows = T.read(P / f"replication/input/eci_scores_{vintage}.csv")[0]
        for r in rows:
            if r["id"] == "GPT-4 Turbo (Nov 2023)":
                r.update(date="2023-11-06", month=T.number("2023-11"))
        monthly, records = T.tables(rows)
        assert (sum(r["lag_months"] for r in monthly), monthly[5]["lag_months"]) == (total, june)
        assert (sum(r["matched_within_six"] for r in records), sum(r["judged_at_six_months"] for r in records)) == (6, 17)


def test_joint_samples_equal_the_stored_ranges():
    v = json.loads((P / "analysis/lag_record.json").read_text())["v14"]
    for date, want in (("2026-11-03", v["B1_joint"]["window_mean_q05_50_95"]),
                       ("2026-11-12", v["B2_files"]["nov12_samples"]["window_mean_q05_50_95"])):
        got = G.main(["--date", date])["mean_lag_p5_p50_p95"]
        assert all(abs(a - b) < 1e-4 for a, b in zip(got, want, strict=True))
