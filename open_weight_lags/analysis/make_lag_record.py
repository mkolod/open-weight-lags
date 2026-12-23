"""Write lag_record.json, the subset of the stored results that the paper reports.

Copies the lag and catch-up entries of the frozen record (findings.yaml) and of
the post-freeze outputs. Entries that read the ECI score draws come from postfreeze/corrected_draws.json, which
corrects the interval conversion (correction_2026-12-22_eci_interval.md); the later exploratory
numbers are added as they are; everything else is unchanged. Leaves out everything whose inputs derive from Artificial
Analysis prices, token counts or benchmarks: H1c, S2, the lag on Zhu's theta, the section 11 conversions, and
the adjusted p-values of the secondary S family (their ranks used S2's p-value). It also leaves out the dropped
throughput tests (H2a-c, S3-S5); an earlier lag_record.json, which held them, has sha256
f7334096a6b95800d77290a390109372afd4aee0ed13810ca0bd3340b4a86c57. No estimation.

This script reads the private source files; the paper's build reads only lag_record.json.

The hashes of the files in postfreeze/ are those of this repository's copies, whose text fields name no internal file; the numbers are the
originals' (WITHHELD.json gives the originals' hashes).

Usage (repo root): python open_weight_lags/analysis/make_lag_record.py
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

import yaml

AN = Path(__file__).resolve().parent
SHA = {
    "findings.yaml": "3c8483d008f4cf5b6426e1beadedbdd972b60362b9af206cea8c93c58d862fc1",
    "postfreeze/coverage_at_persistence.json": "d9c7c2e085a5067bd8db2bb298885e6c4b88b2e08640e0d3048f2f060aadf837",
    "postfreeze/v3_postfreeze.json": "91d71f1f9baeac3b282a158c19ba9b428d94aeb7024f927088a8fa6d833a340f",
    "postfreeze/v6_postfreeze.json": "9fd6f560e4f9fe5a23699ab2a49f95f9b00fad77da972dba00f09b958df04c1c",
    "postfreeze/v12_postfreeze.json": "be550ab6c6cb93496d93a17868e316153f657d23a7229bf120dab5ae2214a3cd",
    "postfreeze/corrected_draws.json": "7082c8e23c7f89db7ecf37e40a2181550e96996cc35e69e120fbea4cbd51ae19",
    "postfreeze/records_and_trends.json": "12caffba1aca4185ca8cab7e487558cbc2d5d8a0be1880608851246840069544",
    "postfreeze/corrected_design_checks.json": "85618b91fc397a24ba0a81dedea8202dc8eaa948dd2af966b6915c235a7d94fa",
    "postfreeze/joint_samples_and_files.json": "93b182029112a3fb967d95bdfbefd169dd78e4a651c59b7109993bca2e851091",
    "postfreeze/v12_2_postfreeze.json": "7eb96cf4ea7e3a5b5a93d982810e538d6fb4d0dd53b33129bcd58fe6a2363b47",
}
KEEP_LEAD = ("H1a", "H1b", "S1_level", "S1_trend")
KEEP_ALL = ("lag_primary", "catchup", "lag_robustness", "S6")
KEEP_V3 = ("item4_km_cluster", "item5_ewc_size_adjusted", "item9_common_window", "item10_tipping_h1")


def load(rel: str):
    raw = (AN / rel).read_bytes()
    if hashlib.sha256(raw).hexdigest() != SHA[rel]:
        raise SystemExit(f"{rel} differs from the frozen record")
    return yaml.safe_load(raw) if rel.endswith(".yaml") else json.loads(raw)


def correct(rec: dict, new: dict) -> None:
    """Replace the entries that read the score draws by the corrected ones. Fields the corrected run does not
    hold (power, method, precision source) stay; no field may appear or vanish."""
    lead, al = rec["findings"]["lead"], rec["findings"]["all_estimates"]
    for k in ("H1a", "H1b", "S1_level", "S1_trend"):
        for q, v in new["lead"][k].items():
            if q in ("se", "nu", "se3", "se4"):
                lead[k]["se"][q] = v
            elif q in lead[k]:
                lead[k][q] = v
    for old, cor in ((al["lag_primary"], new["lag_primary"]), *((v, new["lag_robustness"][k])
                                                                for k, v in al["lag_robustness"].items())):
        if set(old) != set(cor):
            raise SystemExit("the corrected lag blocks have other fields")
        old.update(cor)
    rec["v12"]["C3_score_only"].update(new["score_only"])
    rec["v12_2"]["lag_correlated"] = new["lag_correlated"]
    rec["v3"]["item10_tipping_h1"] = new["tipping_h1"]


def main() -> None:
    d = load("findings.yaml")
    lead = {k: dict(d["lead"][k]) for k in KEEP_LEAD}
    for k in lead:
        if k.startswith("S"):
            lead[k].pop("p_adj", None)
    al = {k: d["all_estimates"][k] for k in KEEP_ALL}
    al["lag_robustness"] = {k: v for k, v in al["lag_robustness"].items() if k != "scale_zhu_theta"}
    v3 = load("postfreeze/v3_postfreeze.json")
    v6 = load("postfreeze/v6_postfreeze.json")
    rec = {
        "findings": {"meta": {k: d["meta"][k] for k in ("tag", "tag_commit", "run_utc")},
                     "lead": lead, "all_estimates": al},
        "deviation1": load("postfreeze/coverage_at_persistence.json"),
        "v3": {**{k: v3[k] for k in KEEP_V3},
               "eci_models_without_org": v3["item11_inventory"]["eci_models_without_org"]},
        "v6": {k: v6[k] for k in ("item2_h1_design", "item3_hier_4chains")},
        "v12": {"C3_score_only": load("postfreeze/v12_postfreeze.json")["C3_score_only"]},
        "v12_2": {"lag_correlated": load("postfreeze/v12_2_postfreeze.json")["lag_correlated"]},
        "v13_2": {"exploratory": load("postfreeze/records_and_trends.json"),
                  "design": load("postfreeze/corrected_design_checks.json")},
        "v14": load("postfreeze/joint_samples_and_files.json"),
    }
    correct(rec, load("postfreeze/corrected_draws.json")["corrected"])
    out = json.dumps(rec, indent=1, default=str).encode() + b"\n"
    (AN / "lag_record.json").write_bytes(out)
    src = {"sources_sha256": SHA, "lag_record_sha256": hashlib.sha256(out).hexdigest()}
    (AN / "lag_record_sources.json").write_text(json.dumps(src, indent=1) + "\n")
    print(src["lag_record_sha256"])


if __name__ == "__main__":
    main()
