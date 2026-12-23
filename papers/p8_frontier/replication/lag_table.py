"""Rebuild the paper's 34 monthly lags and its record table from Epoch's published score table. Standard library only.

Input: Epoch AI's ECI score table (CC BY 4.0), member epoch_capabilities_index/eci_scores.csv of benchmark_data.zip as
retrieved on 3 November 2026, 07:11 UTC. A copy is in input/. This script shares no code with the paper's own.

    python lag_table.py                         # input/eci_scores_2026-11-03.csv -> output/
    python lag_table.py --input FILE --out DIR  # another score table, or the zip itself

Rules (paper, Section 3). Publicly usable: API access, hosted access, or open weights of any license. Months are calendar months of
release. F(t) and O(t): highest score of any publicly usable, or any open-weight, model released by the end of month t. Lag:
t minus the first month in which F reached O(t). Record: a month in which F rose (the table's first month, February 2023, is
the starting level). Wait: months from a record until O reached it; "censored" if it had not by October 2026.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
MEMBER = "epoch_capabilities_index/eci_scores.csv"
SHA_NOV3 = "01dc8746fa5638e7c01e86dea1d332e98e0b3c22e33e8fa251e2c9422fd17ba5"
START, FIRST, LAST = "2023-02", "2024-01", "2026-10"
OPEN = {"Open weights (unrestricted)", "Open weights (restricted use)", "Open weights (non-commercial)"}
PUBLIC = OPEN | {"API access", "Hosted access (no API)"}


def number(month: str) -> int:
    y, m = month.split("-")[:2]
    return int(y) * 12 + int(m) - 1


def label(n: int) -> str:
    return f"{n // 12:04d}-{n % 12 + 1:02d}"


def read(path: Path) -> tuple[list[dict], str]:
    raw = zipfile.ZipFile(path).read(MEMBER) if path.suffix == ".zip" else path.read_bytes()
    rows = [{"id": r["Model"], "date": r["date"], "month": number(r["date"]), "score": float(r["eci"]),
             "organization": r["Organization"], "license": r["Model accessibility"]}
            for r in csv.DictReader(io.StringIO(raw.decode("utf-8"))) if r["date"] and r["eci"]]
    return [r for r in rows if r["license"] in PUBLIC], hashlib.sha256(raw).hexdigest()


def best(rows: list[dict], month: int) -> list[dict]:
    """All models holding the highest score by the end of the month, earliest release first; empty before the first model."""
    seen = [r for r in rows if r["month"] <= month]
    top = max((r["score"] for r in seen), default=None)
    return sorted((r for r in seen if r["score"] == top), key=lambda r: (r["month"], r["date"]))


def tables(rows: list[dict]) -> tuple[list[dict], list[dict]]:
    opens = [r for r in rows if r["license"] in OPEN]
    months = range(number(START), number(LAST) + 1)
    F, O = ({t: best(x, t) for t in months} for x in (rows, opens))

    def level(b: list[dict]) -> float:
        return b[0]["score"] if b else float("-inf")

    monthly = []
    for t in range(number(FIRST), number(LAST) + 1):
        o = O[t][0]
        s = next(k for k in months if level(F[k]) >= o["score"])
        f = F[s][0]
        monthly.append({"month": label(t), "lag_months": t - s, "open_model": o["id"], "open_date": o["date"], "open_score": o["score"],
                        "open_license": o["license"], "open_ties": "; ".join(r["id"] for r in O[t][1:]),
                        "first_reached": label(s), "reached_by": f["id"], "reached_by_date": f["date"], "reached_by_score": f["score"],
                        "reached_by_license": f["license"], "reached_by_ties": "; ".join(r["id"] for r in F[s][1:]),
                        "frontier_model": F[t][0]["id"], "frontier_score": F[t][0]["score"],
                        "left_censored": int(s == months[0])})
    records = []
    for t in months[1:]:
        if level(F[t]) <= level(F[t - 1]):
            continue
        f = F[t][0]
        hit = next((k for k in range(t, months[-1] + 1) if level(O[k]) >= f["score"]), None)
        m = O[hit][0] if hit is not None else {}
        wait = (hit if hit is not None else months[-1]) - t
        records.append({"record_month": label(t), "model": f["id"], "organization": f["organization"], "date": f["date"], "score": f["score"],
                        "license": f["license"], "ties": "; ".join(r["id"] for r in F[t][1:]), "wait_months": wait,
                        "censored": int(hit is None), "matched_month": label(hit) if hit is not None else "",
                        "matched_by": m.get("id", ""), "matched_by_date": m.get("date", ""), "matched_by_score": m.get("score", ""),
                        "matched_by_license": m.get("license", ""), "judged_at_six_months": int(hit is not None or wait >= 6),
                        "matched_within_six": int(hit is not None and wait <= 6)})
    return monthly, records


def write(path: Path, rows: list[dict]) -> str:
    buf = io.StringIO()
    w = csv.DictWriter(buf, list(rows[0]), lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
    path.write_text(buf.getvalue(), encoding="utf-8")
    return hashlib.sha256(buf.getvalue().encode()).hexdigest()


def main(argv: list[str] | None = None) -> dict:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--input", type=Path, default=HERE / "input/eci_scores_2026-11-03.csv")
    p.add_argument("--out", type=Path, default=HERE / "output")
    a = p.parse_args(argv)
    rows, sha = read(a.input)
    monthly, records = tables(rows)
    a.out.mkdir(parents=True, exist_ok=True)
    lag = sum(r["lag_months"] for r in monthly)
    out = {"input": a.input.name, "input_member": MEMBER, "input_sha256": sha, "input_is_file_of_record": sha == SHA_NOV3,
           "months": len(monthly), "lag_months": lag, "mean_lag": lag / len(monthly), "records": len(records),
           "matched": sum(not r["censored"] for r in records), "matched_within_six": sum(r["matched_within_six"] for r in records),
           "judged_at_six_months": sum(r["judged_at_six_months"] for r in records),
           "output_sha256": {"monthly_lag.csv": write(a.out / "monthly_lag.csv", monthly), "records.csv": write(a.out / "records.csv", records)}}
    (a.out / "summary.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out, indent=1))
    return out


if __name__ == "__main__":
    main()
