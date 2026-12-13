from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml

ROOT = Path(__file__).resolve().parents[2]
SETTINGS_PATH = ROOT / "config" / "settings.yaml"
RULES_PATH = ROOT / "config" / "rules.yaml"
ANCHORS_PATH = ROOT / "config" / "anchors.yaml"


def load_yaml(path: Path | str) -> dict[str, Any]:
    with open(path, "r", encoding="utf-8") as handle:
        data = yaml.safe_load(handle)
    if not isinstance(data, dict):
        raise ValueError(f"expected a mapping in {path}")
    return data


def load_settings(path: Path | str = SETTINGS_PATH) -> dict[str, Any]:
    return load_yaml(path)


def load_rules_config(path: Path | str = RULES_PATH) -> dict[str, Any]:
    return load_yaml(path)
