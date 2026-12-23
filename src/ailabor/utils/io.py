"""Paths and hashes (the parts this paper uses)."""
from __future__ import annotations

import hashlib
from pathlib import Path
import yaml
ROOT = Path(__file__).resolve().parents[3]


def paths() -> dict[str, Path]:
    cfg = yaml.safe_load((ROOT / "config" / "paths.yaml").read_text())
    return {k: ROOT / v for k, v in cfg.items()}



def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()



def latest_pull(source: str, raw_dir: Path | None = None) -> Path:
    """Most recent dated pull directory for a source."""
    base = (raw_dir or paths()["raw"]) / source
    dated = sorted(p for p in base.iterdir() if p.is_dir()) if base.exists() else []
    if not dated:
        raise FileNotFoundError(f"no pulls for {source}; run its ingest first")
    return dated[-1]
