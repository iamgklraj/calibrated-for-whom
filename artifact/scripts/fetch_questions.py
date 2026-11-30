"""Download the question sources into data/raw/ (make fetch-questions).

    python3 scripts/fetch_questions.py [--raw data/raw] [--offline] [--only mintaka ...]

Every file comes from the dataset's official location and is checked against the
SHA-256 pinned below (recorded at first retrieval: 2026-10-18 for the pilot's three,
2026-10-23 for Mintaka; data/README.md has the same values and the terms). A file that
is already present and verifies is kept, so the script is idempotent; a mismatch stops it.

    simpleqa  openai/simple-evals, the CSV its simpleqa_eval.py loads. MIT (simple-evals README).
              The pilot's open source; the main run replaces it with Mintaka (G4).
    mintaka   amazon-science/mintaka on GitHub, the English test split at a pinned commit
              (data/mintaka_test.json). CC BY 4.0 (the repository's LICENSE.md and the
              Hugging Face dataset card AmazonScience/mintaka). The main run's open source.
    medqa     jind11/MedQA, data_clean.zip from the Google Drive link in the repository's
              README (MIT). Only the US 4-option test split is extracted:
              data_clean/questions/US/4_options/phrases_no_exclude_test.jsonl.
    mmlu_pro  TIGER-Lab/MMLU-Pro on Hugging Face, the test split at a pinned revision. MIT
              (dataset card).

A provenance record goes to data/raw/questions_manifest.json.
"""

import argparse
import sys
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import _fetch  # noqa: E402

MMLU_PRO_REVISION = "b189ec765aa7ed75c8acfea42df31fdae71f97be"
MEDQA_MEMBER = "data_clean/questions/US/4_options/phrases_no_exclude_test.jsonl"
# The last commit of github.com/amazon-science/mintaka ("Add evaluation script, update README", 2022-10-25),
# after the "Mintaka v1.1" data commit 69e987f7.
MINTAKA_COMMIT = "b6146ffb41562803c45df3c028b4cdad8c09dd4d"

SOURCES = {
    "simpleqa": {
        "url": "https://openaipublic.blob.core.windows.net/simple-evals/simple_qa_test_set.csv",
        "path": "simpleqa/simple_qa_test_set.csv",
        "sha256": "feee3f7e7db3617e94e8fcf1977b756ec420ef8568f4e0fcbbe0e92e9d5fc032",
        "license": "MIT (github.com/openai/simple-evals, README: 'SimpleQA ... MIT License')",
        "cite": "wei2024measuring",
    },
    "mintaka": {
        "url": f"https://raw.githubusercontent.com/amazon-science/mintaka/{MINTAKA_COMMIT}/data/mintaka_test.json",
        "page": "https://github.com/amazon-science/mintaka (README, 'Data'; LICENSE.md)",
        "path": "mintaka/mintaka_test.json",
        "sha256": "d2c94a7363d6374c67dacec3bd0ff26ab47c974d9fc5d85de91b555a89163221",
        "revision": MINTAKA_COMMIT,
        "license": "CC BY 4.0 (github.com/amazon-science/mintaka, LICENSE.md; huggingface.co/datasets/AmazonScience/mintaka, dataset card)",
        "cite": "sen2022mintaka",
    },
    "medqa": {
        "url": "https://drive.usercontent.google.com/download?id=1ImYUSLk9JbgHXOemfvyiDiirluZHPeQw&export=download&confirm=t",
        "page": "https://github.com/jind11/MedQA (README, 'Data': Google Drive file data_clean.zip)",
        "path": "medqa/data_clean.zip",
        "sha256": "1c2ca8130b3d86d9a99a432ab9bef14f3bb9807bef20facd9ac86ba36960f629",
        "extract": {"member": MEDQA_MEMBER, "path": f"medqa/{MEDQA_MEMBER}",
                    "sha256": "c3b905ccfa66152dc25afbcb2c10e86c0bdb208824f0658fcdb2c040f60a2beb"},
        "license": "MIT (github.com/jind11/MedQA, LICENSE)",
        "cite": "jin2021what",
    },
    "mmlu_pro": {
        "url": f"https://huggingface.co/datasets/TIGER-Lab/MMLU-Pro/resolve/{MMLU_PRO_REVISION}/data/test-00000-of-00001.parquet",
        "path": "mmlu_pro/test-00000-of-00001.parquet",
        "sha256": "0e24a191921c2f453518a537a8b2117bd137e7714d4ef1565e9ba06c1ecb9ad8",
        "revision": MMLU_PRO_REVISION,
        "license": "MIT (huggingface.co/datasets/TIGER-Lab/MMLU-Pro, dataset card)",
        "cite": "wang2024mmlu",
    },
}


def extract_member(zip_path: Path, member: str, dest: Path, sha256: str) -> dict:
    """Write one named member of ``zip_path`` to ``dest`` (never a path taken from the archive)
    and check it; an existing verified copy is kept."""
    if dest.exists():
        return {"path": str(dest), **_fetch.check(dest, sha256=sha256), "extracted": False}
    with zipfile.ZipFile(zip_path) as z:
        data = z.read(member)
    dest.parent.mkdir(parents=True, exist_ok=True)
    part = dest.with_name(dest.name + ".part")
    part.write_bytes(data)
    try:
        d = _fetch.check(part, sha256=sha256)
    except _fetch.ChecksumError:
        part.unlink(missing_ok=True)
        raise
    part.replace(dest)
    return {"path": str(dest), **d, "extracted": True}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--raw", type=Path, default=Path("data/raw"))
    ap.add_argument("--offline", action="store_true", help="verify existing files only; never download")
    ap.add_argument("--only", nargs="*", choices=sorted(SOURCES), help="a subset of the sources")
    args = ap.parse_args(argv)
    manifest_path = args.raw / "questions_manifest.json"
    manifest = {}
    if manifest_path.exists():
        import json
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    for name in args.only or sorted(SOURCES):
        src = SOURCES[name]
        rec = _fetch.fetch(src["url"], args.raw / src["path"], sha256=src["sha256"], offline=args.offline)
        old = manifest.get(name) or {}
        if not rec.get("downloaded") and old.get("retrieved_utc"):
            rec = {**{k: old[k] for k in ("retrieved_utc", "last_modified", "etag") if k in old}, **rec}
        rec.update({k: src[k] for k in ("license", "cite", "revision", "page") if k in src})
        if "extract" in src:
            ex = src["extract"]
            rec["extracted"] = extract_member(args.raw / src["path"], ex["member"], args.raw / ex["path"], ex["sha256"])
        manifest[name] = rec
        print(f"{name}: {rec['path']} ok (sha256 {rec['sha256'][:12]}...)" + (" [downloaded]" if rec.get("downloaded") else ""))
    _fetch.write_json(manifest_path, manifest)
    return 0


if __name__ == "__main__":
    sys.exit(main())
