"""YAML experiment configs with command-line overrides (``a.b=value``)."""

from pathlib import Path

import yaml


def _coerce(value: str):
    try:
        return yaml.safe_load(value)  # "3" -> 3, "true" -> True, "[1,2]" -> [1, 2]
    except yaml.YAMLError:
        return value


def load_config(path: "str | Path", overrides: "list[str] | None" = None) -> dict:
    cfg = yaml.safe_load(Path(path).read_text(encoding="utf-8")) or {}
    for item in overrides or []:
        key, sep, raw = item.partition("=")
        if not sep:
            raise ValueError(f"override '{item}' must look like key.sub=value")
        node = cfg
        parts = key.split(".")
        for part in parts[:-1]:
            node = node.setdefault(part, {})
        node[parts[-1]] = _coerce(raw)
    return cfg
