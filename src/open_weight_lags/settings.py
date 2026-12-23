"""Settings of record. The frozen run's guard (tag, hashes, real inputs) is not part of this repository; it derived the cut-off from
the tag's date, and the config holds the same cut-off."""
from __future__ import annotations

import yaml

from open_weight_lags import paths

CONFIG = "config/prereg.yaml"


def cfg() -> dict:
    return yaml.safe_load((paths.ROOT / CONFIG).read_text())


def cutoff() -> str:
    return str(cfg()["cutoff"])
