"""Paper 8: settings of record. In the internal repository this module also guarded the frozen run (tag, hashes, real inputs)
and derived the cut-off from the date of the tag prereg-p8-v1. The public copy reads the same cut-off from the config."""
from __future__ import annotations

import yaml

from ailabor.utils import io

CONFIG = "config/p8_prereg.yaml"


def cfg() -> dict:
    return yaml.safe_load((io.ROOT / CONFIG).read_text())


def cutoff() -> str:
    return str(cfg()["cutoff"])
