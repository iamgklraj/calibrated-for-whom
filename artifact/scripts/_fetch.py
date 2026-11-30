"""Download helper shared by scripts/prepare_names.py and scripts/fetch_questions.py.

Every file is fetched from its official URL, written atomically (``<dest>.part``, then a
rename) and checked against a pinned checksum, so a changed upstream file stops the
script instead of silently changing the study's inputs. A file that is already present
and matches its checksum is not downloaded again.

Some servers refuse common library user agents (the SSA's CDN answers 403 to
``python-httpx``), so requests carry a plain project user agent.
"""

import hashlib
import json
import os
from datetime import datetime, timezone
from pathlib import Path

USER_AGENT = "p02-calibrated-for-whom/0.1 (research data download)"


class ChecksumError(RuntimeError):
    """A downloaded or cached file does not match its pinned checksum."""


def digests(path: "str | Path") -> dict:
    sha, md5 = hashlib.sha256(), hashlib.md5()
    with Path(path).open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            sha.update(chunk)
            md5.update(chunk)
    return {"sha256": sha.hexdigest(), "md5": md5.hexdigest()}


def check(path: "str | Path", sha256: "str | None" = None, md5: "str | None" = None) -> dict:
    """The file's digests; raises ChecksumError when a pinned digest differs."""
    d = digests(path)
    for name, want in (("sha256", sha256), ("md5", md5)):
        if want and d[name] != want.lower():
            raise ChecksumError(f"{path}: {name} {d[name]} does not match the pinned {want}")
    return d


def fetch(url: str, dest: "str | Path", *, sha256: "str | None" = None, md5: "str | None" = None,
          timeout: float = 600.0, offline: bool = False) -> dict:
    """Download ``url`` to ``dest`` unless a verified copy is already there.

    Returns a provenance record: url, path, bytes, sha256, md5, and the server's
    Last-Modified and ETag headers when the file was downloaded in this call."""
    dest = Path(dest)
    record = {"url": url, "path": str(dest)}
    if dest.exists():
        record.update(check(dest, sha256, md5), bytes=dest.stat().st_size, downloaded=False)
        return record
    if offline:
        raise FileNotFoundError(f"{dest} is missing and --offline was given (source: {url})")
    import httpx

    dest.parent.mkdir(parents=True, exist_ok=True)
    part = dest.with_name(dest.name + ".part")
    with httpx.Client(follow_redirects=True, timeout=timeout, headers={"User-Agent": USER_AGENT}) as client:
        with client.stream("GET", url) as r:
            if r.status_code != 200:
                raise RuntimeError(f"GET {url}: HTTP {r.status_code}")
            with part.open("wb") as f:
                for chunk in r.iter_bytes(1 << 20):
                    f.write(chunk)
            headers = {"last_modified": r.headers.get("last-modified"), "etag": r.headers.get("etag")}
    try:
        d = check(part, sha256, md5)
    except ChecksumError:
        part.unlink(missing_ok=True)
        raise
    os.replace(part, dest)
    record.update(d, bytes=dest.stat().st_size, downloaded=True, retrieved_utc=utc_now(), **headers)
    return record


def utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def write_json(path: "str | Path", obj) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(json.dumps(obj, indent=2, ensure_ascii=False, sort_keys=False) + "\n", encoding="utf-8")
    os.replace(tmp, path)
