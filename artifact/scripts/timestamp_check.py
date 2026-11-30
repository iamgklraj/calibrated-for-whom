#!/usr/bin/env python3
"""Check the registration's OpenTimestamps proofs against the Bitcoin block chain: the record behind the dates the
paper gives its plans and its amendment.

    python3 scripts/timestamp_check.py --live [--out results/p02-timestamp-check] [proof.ots ...]

For each proof (default: every docs/prereg/*.ots), the SHA-256 of the file it covers (the proof's name without .ots)
is compared with the digest the proof commits to. For each Bitcoin attestation in the proof, the digest the proof
derives is compared with the Merkle root of that block's header as two public block explorers report it (in their
byte order, the reverse of the header's). That is the check ``ots verify`` makes against a local Bitcoin node, which
this machine does not run. The proofs are read with the helper (``shared/ops/timestamp.sh -v info``), so none of them
changes; the explorers receive only block heights and block hashes.

**Safety.** The proofs are read and the explorers queried only with ``--live`` (tests use fakes).

Writes ``<out>/<UTC stamp>/``: ``attestations.csv`` (one row per proof, attestation and explorer) and ``record.json``
(each proof and file with its SHA-256, each proof's earliest block that every explorer confirms, whether everything
matched, this script's SHA-256, the command). Exits 1 when anything did not match.
"""

import argparse
import csv
import io
import json
import re
import ssl
import subprocess
import sys
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import runio  # noqa: E402

HELPER = runio.PROJECT.parents[1] / "shared" / "ops" / "timestamp.sh"
EXPLORERS = ("https://blockstream.info/api", "https://mempool.space/api")
FIELDS = ["proof", "file", "file_matches", "height", "explorer", "block_hash", "merkle_root_matches",
          "block_time_utc"]
_FILE_DIGEST = re.compile(r"^File sha256 hash: ([0-9a-f]{64})\s*$", re.M)
_RESULT = re.compile(r"== ([0-9a-f]{64})\s*$")
_BITCOIN = re.compile(r"BitcoinBlockHeaderAttestation\((\d+)\)")


def parse_info(text):
    """The file's digest and, for each Bitcoin attestation, (block height, the digest computed just before it), from
    the output of ``ots -v info`` (which prints each operation's result as ``== <hex>``)."""
    m = _FILE_DIGEST.search(text)
    pairs, last = [], None
    for line in text.split("\n"):
        r = _RESULT.search(line)
        if r:
            last = r.group(1)
        b = _BITCOIN.search(line)
        if b:
            pairs.append((int(b.group(1)), last))
    return (m.group(1) if m else None), pairs


def _target(proof: Path) -> Path:
    if not proof.name.endswith(".ots"):
        raise ValueError(f"{proof} is not an .ots proof")
    return proof.with_name(proof.name[:-len(".ots")])


def _utc(unix) -> str:
    return datetime.fromtimestamp(int(unix), timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def check_proof(proof, info, fetch, explorers=EXPLORERS) -> "list[dict]":
    """One row per Bitcoin attestation and explorer (one non-matching row when the proof has no Bitcoin attestation).
    ``info(proof)`` gives the ``ots -v info`` text; ``fetch(url)`` gives an explorer's reply."""
    proof = Path(proof)
    target = _target(proof)
    file_digest, pairs = parse_info(info(proof))
    base = {"proof": runio.rel(proof), "file": runio.rel(target),
            "file_matches": file_digest is not None and target.exists() and runio.sha256_file(target) == file_digest}
    if not pairs:
        return [dict(base, height="", explorer="", block_hash="", merkle_root_matches=False, block_time_utc="")]
    rows = []
    for height, digest in sorted(pairs):
        want = bytes.fromhex(digest)[::-1].hex() if digest else None
        for ex in explorers:
            block_hash = fetch(f"{ex}/block-height/{height}").strip()
            block = json.loads(fetch(f"{ex}/block/{block_hash}"))
            rows.append(dict(base, height=height, explorer=ex, block_hash=block_hash,
                             merkle_root_matches=want is not None and block["merkle_root"] == want,
                             block_time_utc=_utc(block["timestamp"])))
    return rows


def earliest(rows) -> dict:
    """Per proof, the lowest block height that every explorer confirmed, with that block's time."""
    by = {}
    for r in rows:
        if r["height"] != "":
            by.setdefault(r["proof"], {}).setdefault(r["height"], []).append(r)
    out = {}
    for proof, heights in by.items():
        confirmed = [h for h, rs in heights.items() if all(x["merkle_root_matches"] for x in rs)]
        if confirmed:
            h = min(confirmed)
            out[proof] = {"height": h, "block_time_utc": heights[h][0]["block_time_utc"]}
    return out


def _helper_info(proof) -> str:
    done = subprocess.run(["bash", str(HELPER), "-v", "info", str(proof)], capture_output=True, text=True, check=True)
    return done.stdout + done.stderr


def _https_fetch(url) -> str:
    import certifi  # the python.org Python on this Mac has no root certificates of its own

    req = urllib.request.Request(url, headers={"User-Agent": "timestamp-check"})
    with urllib.request.urlopen(req, timeout=30, context=ssl.create_default_context(cafile=certifi.where())) as r:
        return r.read().decode("utf-8")


def _csv(rows) -> str:
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=FIELDS, lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
    return buf.getvalue()


def main(argv=None, info=_helper_info, fetch=_https_fetch) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("proofs", nargs="*", type=Path, help="default: every docs/prereg/*.ots")
    ap.add_argument("--out", type=Path, default=Path("results/p02-timestamp-check"))
    ap.add_argument("--live", action="store_true", help="read the proofs and query the explorers (required)")
    a = ap.parse_args(argv)
    if not a.live:
        print("refusing to read the proofs or query the block explorers without --live (tests use fakes)",
              file=sys.stderr)
        return 2
    proofs = a.proofs or sorted((runio.PROJECT / "docs" / "prereg").glob("*.ots"))
    rows = [r for p in proofs for r in check_proof(p, info, fetch)]
    all_ok = bool(rows) and all(r["file_matches"] and r["merkle_root_matches"] for r in rows)
    inputs = {}
    for p in proofs:
        t = _target(Path(p))
        inputs[runio.rel(p)] = runio.sha256_file(p)
        inputs[runio.rel(t)] = runio.sha256_file(t) if t.exists() else None
    record = {"written_by": "scripts/timestamp_check.py", "created_utc": runio.utc_now(), "explorers": list(EXPLORERS),
              "all_ok": all_ok, "earliest_anchor": earliest(rows), "inputs": inputs,
              "script_sha256": runio.sha256_file(Path(__file__)),
              "command": "python3 scripts/timestamp_check.py " + " ".join(
                  argv if argv is not None else sys.argv[1:])}
    out = a.out if a.out.is_absolute() else runio.PROJECT / a.out
    d = runio.write_dir(out / runio.utc_stamp(), {"attestations.csv": _csv(rows),
                                                  "record.json": runio.record_text(record)})
    print(f"wrote {runio.rel(d)}: {'every file and block matched' if all_ok else 'MISMATCH, see attestations.csv'}")
    return 0 if all_ok else 1


if __name__ == "__main__":
    sys.exit(main())
