"""The repository's paths and the newest download of a source."""
from __future__ import annotations

from pathlib import Path
import yaml
ROOT = Path(__file__).resolve().parents[2]


def paths() -> dict[str, Path]:
    cfg = yaml.safe_load((ROOT / "config" / "paths.yaml").read_text())
    return {k: ROOT / v for k, v in cfg.items()}


def latest_pull(source: str, raw_dir: Path | None = None) -> Path:
    """Most recent dated pull directory for a source."""
    base = (raw_dir or paths()["raw"]) / source
    dated = sorted(p for p in base.iterdir() if p.is_dir()) if base.exists() else []
    if not dated:
        raise FileNotFoundError(f"no pulls for {source}; run its ingest first")
    return dated[-1]
