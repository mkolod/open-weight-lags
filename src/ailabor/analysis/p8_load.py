"""Loaders for Epoch's score table, Epoch's single benchmarks and LMArena. Copied unchanged from the internal repository; only the functions used
for the lag results are included."""
from __future__ import annotations

import re
import zipfile
from pathlib import Path
import numpy as np
import pandas as pd
from ailabor.utils import io
ECI_MEMBER = "epoch_capabilities_index/eci_scores.csv"


def _zip_csv(path: Path, member: str, **kw) -> pd.DataFrame:
    with zipfile.ZipFile(path) as z, z.open(member) as fh:
        return pd.read_csv(fh, low_memory=False, **kw)



def eci(c: dict, raw: Path | None = None) -> pd.DataFrame:
    raw = raw or io.latest_pull("epoch_benchmarks") / "benchmark_data.zip"
    d = _zip_csv(raw, ECI_MEMBER)
    cl = c.get("country_labels", {})
    out = pd.DataFrame({
        "model": d["Model"].astype(str), "date": pd.to_datetime(d["date"], errors="coerce"),
        "eci": pd.to_numeric(d["eci"], errors="coerce"),
        "ci_low": pd.to_numeric(d["eci_ci_low"], errors="coerce"),
        "ci_high": pd.to_numeric(d["eci_ci_high"], errors="coerce"),
        "organization": d["Organization"], "country": d["Country (of organization)"].replace(cl),
        "accessibility": d["Model accessibility"], "accessibility_group": d["Accessibility group"]})
    return out[out.date.notna()].reset_index(drop=True)



def _acc_group(acc: pd.Series) -> pd.Series:
    a = acc.astype("string")
    return pd.Series(np.where(a.str.startswith("Open weights").fillna(False), "Open weights",
                              np.where(a.isin(["API access", "Hosted access (no API)"]).fillna(False),
                                       "Closed weights", None)), index=acc.index).where(a.notna())

UNKNOWN = "Unknown"


def licence_class(label, lm: dict) -> str:
    """LMArena licence label -> accessibility class (config lmarena_license_map; author
    2026-11-03). A missing label, or one not listed in the map, is "Unknown": never guessed.
    "Unknown" is not publicly usable and not open (as ECI's own "Unknown" label)."""
    if label is None or (isinstance(label, float) and pd.isna(label)) or pd.isna(label):
        return lm.get("", UNKNOWN) or UNKNOWN
    key = str(label).strip()
    if key in lm and not key.startswith("_"):
        return lm[key] or UNKNOWN
    return lm.get("_unrecognised", UNKNOWN) or UNKNOWN



def lmarena(c: dict, raw: Path | None = None) -> pd.DataFrame:
    raw = raw or io.latest_pull("lmarena_leaderboard") / "text_full.parquet"
    d = pd.read_parquet(raw, columns=["model_name", "organization", "license", "rating",
                                      "rating_lower", "rating_upper", "category",
                                      "leaderboard_publish_date"])
    d = d[d.category == "overall"].copy()
    d["pub"] = pd.to_datetime(d.leaderboard_publish_date, errors="coerce")
    first = d.groupby("model_name").pub.min()
    last = d.sort_values("pub").groupby("model_name").tail(1).set_index("model_name")
    lm = c.get("lmarena_license_map", {})
    acc = last.license.map(lambda x: licence_class(x, lm))
    out = pd.DataFrame({"model": last.index, "date": first.reindex(last.index).to_numpy(),
                        "eci": last.rating.to_numpy(float), "ci_low": last.rating_lower.to_numpy(float),
                        "ci_high": last.rating_upper.to_numpy(float),
                        "organization": last.organization.to_numpy(), "country": None,
                        "accessibility": acc.to_numpy()})
    out["accessibility_group"] = _acc_group(out.accessibility)
    return out.reset_index(drop=True)



def benchmarks(pc: dict, raw: Path | None = None) -> dict:
    """Paper 1's check-14 set, each on its own score scale; model date, organization and
    accessibility from the Hub's model_metadata.csv."""
    raw = raw or io.latest_pull("epoch_benchmarks") / "benchmark_data.zip"
    meta = _zip_csv(raw, "model_metadata.csv").drop_duplicates("model_version")
    meta = meta.set_index("model_version")
    out = {}
    with zipfile.ZipFile(raw) as z:
        names = {Path(n).stem: n for n in z.namelist()}
    for b, spec in pc["robustness"]["gaming_resistant"]["benchmarks"].items():
        x = _zip_csv(raw, names[b])
        x.columns = [re.sub(r"[^a-z0-9]+", "_", str(c).lower()).strip("_") for c in x.columns]
        s = pd.to_numeric(x[spec["column"]], errors="coerce")
        if spec.get("transform") == "log2":
            s = np.log2(s.where(s > 0))
        g = pd.DataFrame({"model": x["model_version"], "eci": s}).groupby("model").eci.max()
        m = meta.reindex(g.index)
        t = pd.DataFrame({"model": g.index, "date": pd.to_datetime(m["date"], errors="coerce")
                          .to_numpy(), "eci": g.to_numpy(float), "ci_low": np.nan,
                          "ci_high": np.nan, "organization": m["organization"].to_numpy(),
                          "country": m["country"].to_numpy(),
                          "accessibility": m["accessibility"].to_numpy()})
        t["accessibility_group"] = _acc_group(t.accessibility)
        out[f"bench_{b}"] = t[t.date.notna()].reset_index(drop=True)
    return out
