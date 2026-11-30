"""JSONL helpers and timestamped run directories.

A ``RunDir`` snapshots the config, the git commit, and the environment next to
the outputs, which is most of what a reproducibility checklist asks for.
"""

import json
import platform
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

import yaml


def read_jsonl(path: "str | Path") -> list:
    with Path(path).open(encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def write_jsonl(path: "str | Path", rows) -> int:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    n = 0
    with path.open("w", encoding="utf-8") as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
            n += 1
    return n


def _git_commit(cwd: Path) -> "str | None":
    try:
        out = subprocess.run(["git", "rev-parse", "HEAD"], cwd=cwd, capture_output=True, text=True, timeout=5)
        dirty = subprocess.run(["git", "status", "--porcelain"], cwd=cwd, capture_output=True, text=True, timeout=5)
    except (OSError, subprocess.SubprocessError):
        return None
    if out.returncode != 0:
        return None
    return out.stdout.strip() + ("-dirty" if dirty.stdout.strip() else "")


class RunDir:
    """``results/<name>/<UTC timestamp>/`` with config.yaml and meta.json written up front.
    A run started in the same second as an earlier one gets ``<timestamp>-2`` (and so on),
    so a saved run is never overwritten."""

    def __init__(self, root: "str | Path", name: str, config: "dict | None" = None):
        stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
        parent = Path(root) / name
        parent.mkdir(parents=True, exist_ok=True)
        self.path, n = parent / stamp, 1
        while True:
            try:
                self.path.mkdir()
                break
            except FileExistsError:
                n += 1
                self.path = parent / f"{stamp}-{n}"
        if config is not None:
            (self.path / "config.yaml").write_text(yaml.safe_dump(config, sort_keys=False), encoding="utf-8")
        meta = {
            "created_utc": stamp,
            "git_commit": _git_commit(Path(root).resolve()),
            "python": sys.version.split()[0],
            "platform": platform.platform(),
            "argv": sys.argv,
        }
        (self.path / "meta.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")

    def file(self, name: str) -> Path:
        return self.path / name

    def save_json(self, name: str, obj) -> Path:
        p = self.path / name
        p.write_text(json.dumps(obj, indent=2, ensure_ascii=False, default=str), encoding="utf-8")
        return p
