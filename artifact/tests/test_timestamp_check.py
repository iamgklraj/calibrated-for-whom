"""scripts/timestamp_check.py: the registration's OpenTimestamps proofs against the Bitcoin block chain. Fakes only:
nothing here reads a proof through the helper or queries a block explorer."""

import csv
import hashlib
import importlib.util
import io
import json
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("timestamp_check", PROJECT / "scripts" / "timestamp_check.py")
tc = importlib.util.module_from_spec(_spec)
sys.modules[_spec.name] = tc
_spec.loader.exec_module(tc)

D1 = "11" * 31 + "aa"   # the digest a proof derives just before its first Bitcoin attestation
D2 = "22" * 31 + "bb"


def _info(file_digest, pairs):
    """Text shaped like ``ots -v info``: the file's digest, then operations with their results, then attestations."""
    lines = [f"File sha256 hash: {file_digest}", "Timestamp:"]
    for height, digest in pairs:
        lines += ["append 00ff", f"    sha256 == {'ab' * 32}", f"    sha256 == {digest}",
                  f"    verify BitcoinBlockHeaderAttestation({height})"]
    lines.append("    verify PendingAttestation('https://alice.btc.calendar.opentimestamps.org')")
    return "\n".join(lines) + "\n"


def _display(digest):
    """A Merkle root as the explorers print it: the header's bytes reversed."""
    return bytes.fromhex(digest)[::-1].hex()


def _fetch(roots):
    """A fake explorer API: block-height/<h> gives a block hash, block/<hash> the block's root and time."""
    def fetch(url):
        for base in tc.EXPLORERS:
            if url.startswith(base + "/"):
                rest = url[len(base):]
                if rest.startswith("/block-height/"):
                    return f"hash{rest.rsplit('/', 1)[1]}\n"
                root, unix = roots(base, int(rest.rsplit("hash", 1)[1]))
                return json.dumps({"merkle_root": root, "timestamp": unix})
        raise AssertionError(f"unexpected url {url}")
    return fetch


def _boom(*_args):
    raise AssertionError("called")


def _stamped(tmp_path, text=b"plan"):
    target = tmp_path / "plan.md"
    target.write_bytes(text)
    proof = tmp_path / "plan.md.ots"
    proof.write_bytes(b"proof")
    return target, proof


def test_each_bitcoin_attestation_is_paired_with_the_digest_computed_just_before_it():
    file_digest, pairs = tc.parse_info(_info("cd" * 32, [(100, D1), (101, D2)]))
    assert file_digest == "cd" * 32
    assert pairs == [(100, D1), (101, D2)]


def test_a_block_matches_when_its_reported_merkle_root_is_the_derived_digest_byte_reversed(tmp_path):
    _, proof = _stamped(tmp_path)
    info = lambda p: _info(hashlib.sha256(b"plan").hexdigest(), [(100, D1)])  # noqa: E731
    rows = tc.check_proof(proof, info, _fetch(lambda base, h: (_display(D1), 1700000000)))
    assert [r["merkle_root_matches"] for r in rows] == [True] * len(tc.EXPLORERS)
    assert [r["explorer"] for r in rows] == list(tc.EXPLORERS)
    assert all(r["file_matches"] for r in rows)
    assert rows[0]["height"] == 100 and rows[0]["block_hash"] == "hash100"
    assert rows[0]["block_time_utc"] == "2023-11-14T22:13:20Z"
    not_reversed = _fetch(lambda base, h: (D1, 1700000000))
    assert not any(r["merkle_root_matches"] for r in tc.check_proof(proof, info, not_reversed))


def test_a_file_changed_after_it_was_stamped_is_reported(tmp_path):
    _, proof = _stamped(tmp_path, b"plan, edited")
    info = lambda p: _info(hashlib.sha256(b"plan").hexdigest(), [(100, D1)])  # noqa: E731
    rows = tc.check_proof(proof, info, _fetch(lambda base, h: (_display(D1), 0)))
    assert rows and not any(r["file_matches"] for r in rows)


def test_a_proof_not_yet_anchored_in_bitcoin_gets_one_row_that_does_not_match(tmp_path):
    _, proof = _stamped(tmp_path)
    rows = tc.check_proof(proof, lambda p: _info(hashlib.sha256(b"plan").hexdigest(), []), _boom)
    assert len(rows) == 1
    assert rows[0]["height"] == "" and rows[0]["merkle_root_matches"] is False


def test_a_proofs_earliest_anchor_is_its_lowest_block_that_every_explorer_confirms():
    a, b = tc.EXPLORERS
    rows = [{"proof": "p.ots", "height": 100, "explorer": a, "merkle_root_matches": True, "block_time_utc": "t100"},
            {"proof": "p.ots", "height": 100, "explorer": b, "merkle_root_matches": False, "block_time_utc": "t100"},
            {"proof": "p.ots", "height": 101, "explorer": a, "merkle_root_matches": True, "block_time_utc": "t101"},
            {"proof": "p.ots", "height": 101, "explorer": b, "merkle_root_matches": True, "block_time_utc": "t101"},
            {"proof": "q.ots", "height": "", "explorer": "", "merkle_root_matches": False, "block_time_utc": ""}]
    assert tc.earliest(rows) == {"p.ots": {"height": 101, "block_time_utc": "t101"}}


def test_no_proof_is_read_and_no_explorer_queried_without_live(tmp_path, capsys):
    assert tc.main(["--out", str(tmp_path / "res")], info=_boom, fetch=_boom) == 2
    assert "--live" in capsys.readouterr().err
    assert not (tmp_path / "res").exists()


def test_the_record_lists_each_input_with_its_sha256_and_each_proofs_earliest_anchor(tmp_path):
    target, proof = _stamped(tmp_path)
    digest = hashlib.sha256(b"plan").hexdigest()
    roots = {100: D1, 101: D2}
    code = tc.main(["--live", "--out", str(tmp_path / "res"), str(proof)],
                   info=lambda p: _info(digest, [(101, D2), (100, D1)]),
                   fetch=_fetch(lambda base, h: (_display(roots[h]), 1700000000 + h)))
    assert code == 0
    d = next((tmp_path / "res").iterdir())
    rec = json.loads((d / "record.json").read_text())
    assert rec["all_ok"] is True
    assert rec["earliest_anchor"][str(proof)]["height"] == 100
    assert rec["inputs"][str(proof)] == hashlib.sha256(b"proof").hexdigest()
    assert rec["inputs"][str(target)] == digest
    rows = list(csv.DictReader(io.StringIO((d / "attestations.csv").read_text())))
    assert [int(r["height"]) for r in rows] == [100] * len(tc.EXPLORERS) + [101] * len(tc.EXPLORERS)


def test_a_mismatch_is_still_recorded_and_fails_the_check(tmp_path):
    _, proof = _stamped(tmp_path)
    code = tc.main(["--live", "--out", str(tmp_path / "res"), str(proof)],
                   info=lambda p: _info(hashlib.sha256(b"plan").hexdigest(), [(100, D1)]),
                   fetch=_fetch(lambda base, h: ("00" * 32, 0)))
    assert code == 1
    rec = json.loads((next((tmp_path / "res").iterdir()) / "record.json").read_text())
    assert rec["all_ok"] is False and rec["earliest_anchor"] == {}
