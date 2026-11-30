"""A tiny persistent key-value cache for model calls.

Re-running an experiment should not re-pay for (or re-wait on) identical
requests, and cached responses make reruns bit-for-bit reproducible. Keys are
the SHA-256 of the canonical JSON of the request.
"""

import hashlib
import json
import sqlite3
import threading
from pathlib import Path


def request_key(payload: dict) -> str:
    canonical = json.dumps(payload, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


class Cache:
    def __init__(self, path: "str | Path"):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._lock = threading.Lock()
        self._db = sqlite3.connect(str(self.path), check_same_thread=False)
        self._db.execute("CREATE TABLE IF NOT EXISTS kv (k TEXT PRIMARY KEY, v TEXT NOT NULL)")
        self._db.commit()

    def get(self, payload: dict):
        with self._lock:
            row = self._db.execute("SELECT v FROM kv WHERE k = ?", (request_key(payload),)).fetchone()
        return json.loads(row[0]) if row else None

    def set(self, payload: dict, value) -> None:
        with self._lock:
            self._db.execute(
                "INSERT OR REPLACE INTO kv (k, v) VALUES (?, ?)",
                (request_key(payload), json.dumps(value, ensure_ascii=False)),
            )
            self._db.commit()

    def __len__(self) -> int:
        with self._lock:
            return self._db.execute("SELECT COUNT(*) FROM kv").fetchone()[0]

    def close(self) -> None:
        with self._lock:
            self._db.close()
