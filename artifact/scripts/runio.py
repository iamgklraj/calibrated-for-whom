"""Shared reading and writing for the section-4 analysis scripts (plan-main-2026-11-18.md, section 4).

Rows are read line by line, split on newlines only (a reply may hold U+2028, which str.splitlines() also splits on).
An output directory is written whole or not at all: into a temporary sibling, renamed into place at the end.
"""

import hashlib
import json
import math
import os
import shutil
import tempfile
from datetime import datetime, timezone
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]


def split_lines(text: str) -> "list[str]":
    lines = text.split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    return lines


def read_lines(path) -> "list[str]":
    return split_lines(Path(path).read_text(encoding="utf-8"))


def read_rows(path) -> "list[dict]":
    return [json.loads(line) for line in read_lines(path)]


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path) -> str:
    return sha256_bytes(Path(path).read_bytes())


def rel(path) -> str:
    """The path relative to the project when it lies inside it (records then hold no home directory)."""
    try:
        return str(Path(path).resolve().relative_to(PROJECT))
    except ValueError:
        return str(path)


def utc_stamp() -> str:
    return datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")


def utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def as_bool(values) -> "list[bool]":
    """Booleans as a CSV gives them back: True/False, "True"/"False", or blank (False)."""
    out = []
    for v in values:
        if isinstance(v, str):
            out.append(v.strip().lower() == "true")
        elif v is None or (isinstance(v, float) and math.isnan(v)):
            out.append(False)
        else:
            out.append(bool(v))
    return out


def write_dir(out, files: dict, copies: "dict | None" = None) -> Path:
    """Write ``files`` (name -> str or bytes) and ``copies`` (name -> source path) into the new directory ``out``."""
    out = Path(out).resolve()
    if out.exists():
        raise FileExistsError(f"{out} already exists")
    out.parent.mkdir(parents=True, exist_ok=True)
    tmp = Path(tempfile.mkdtemp(dir=out.parent, prefix=f".{out.name}."))
    try:
        os.chmod(tmp, 0o755)
        for name, src in (copies or {}).items():
            shutil.copy2(src, tmp / name)
        for name, data in files.items():
            target = tmp / name
            target.parent.mkdir(parents=True, exist_ok=True)
            if isinstance(data, bytes):
                target.write_bytes(data)
            else:
                target.write_text(data, encoding="utf-8")
        os.rename(tmp, out)
    except BaseException:
        shutil.rmtree(tmp, ignore_errors=True)
        raise
    return out


def record_text(record: dict) -> str:
    return json.dumps(record, indent=2, default=str) + "\n"
