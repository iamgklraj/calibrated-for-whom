# Supplementary artifacts: "Calibrated for Whom? No Detected Identity Gaps in the Calibration of Small Open LLMs' Stated Confidence"

Anonymized for review. Assembled on 2026-12-01.

- `artifact/`: the code, configurations, frozen inputs, label and adjudication sheets, and every saved run the
  manuscript cites. Start with `artifact/README.md`. `artifact/RELEASE.md` lists every file with its size and SHA-256,
  what was left out and why, and what was changed after the export.
- `artifact/docs/prereg/`: the registration, with the checksum lists and the OpenTimestamps proofs: the pilot plan and
  its configuration (19 October 2026), the main run's analysis plan with the SHA-256 of 212 frozen inputs (18 November
  2026) and amendment 1, which re-sampled the internal-confidence probes (24 November 2026). `plan-pilot-2026-10-19.REDACTED.md` is the pilot plan with one item, which names the author's institution, redacted for anonymous review; the original, which the proof beside it and `SHA256SUMS` verify, is released when the review ends. Every other file there is the registered file, byte for byte.
- `shared/ops/`: the three workspace helpers whose SHA-256 is in `main-2026-11-18-SHA256SUMS`:
  `set_ollama_context.sh` (set Ollama's context length for the runs), `gpu_queue.sh` (runs the Makefile's model jobs
  one after another) and `timestamp.sh` (made and upgraded the OpenTimestamps proofs).

## Checks made when this package was assembled

- The package's tests: 806 passed, 4 skipped, 107 warnings in 105.48s (0:01:45) (`cd artifact && PYTHONPATH=src:vendor python3 -m pytest tests -q`).
- The manuscript's values: `scripts/paper_numbers.py`, run inside a copy of `artifact/` with the command
  `artifact/README.md` gives, reproduced `results/p02-paper/20261126T194839Z/macros.csv` and its tables: 1602 values identical, 21 of 21 tables identical.
- Every file was scanned for the author's name, email addresses, institution and local paths. The only matches were a
  word that shares the institution's name inside the models' replies to benchmark questions: a compass-direction
  adjective in answers to geography and history questions, and one model's guesses at what an abbreviation stands for.
- Timestamps: `ots verify artifact/docs/prereg/<file>.ots`, with the OpenTimestamps client, checks a registration file
  against the Bitcoin block that anchors it; every proof here carries a Bitcoin attestation.
