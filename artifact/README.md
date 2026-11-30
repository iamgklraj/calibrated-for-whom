# Calibrated for Whom? Identity-dependent reliability of LLM uncertainty signals: code, data and runs

This folder holds everything behind the manuscript's numbers: the study code, its configurations, the frozen question
lists, prompts, name table, style rewrites and controls, the author's label and adjudication sheets, and every saved run
the manuscript cites. `RELEASE.md` lists each file with its size and SHA-256, says what was left out and why, and its
last section lists what was changed after the export. The registration (both plans, the amendment, their checksum
lists and OpenTimestamps proofs) is in `docs/prereg/`.

## Layout

- `src/p02_calibrated_for_whom/`: the study. Cue templates and personas (`personas.py`), style rewrites (`styles.py`),
  prompts (`prompts.py`), the pipeline that asks each model and its probes (`pipeline.py`), parsing of answers and
  confidences (`parsing.py`), grading (`grading.py`), metrics (`metrics.py`), gaps and the knows-less/tells-differently
  decomposition (`gaps.py`), internal confidence and its reliability (`confidence.py`, `internal.py`), and the mixed
  models (`mixed_effects.py`).
- `scripts/`: the analysis driver (`run_analysis.py`) and its steps (`derive_runs.py` for the sensitivity copies,
  `multiplicity.py`, `classify.py`, `mixed_models.py`, `cost_check.py`, `ece_equal_mass.py`, `reports.py`); the
  amendment's re-sampling and its checks (`resample_probes.py`, `probe_seed_check.py`, `seed_audit.py`); the post hoc
  flat-map diagnostic (`flat_map.py`); the generators of the manuscript's values, tables and figures
  (`paper_numbers.py`, `paper_figures.py`); and the pilot's, labelling and data-preparation scripts.
- `configs/`: `default.yaml` (the main run) and the pilot's configurations.
- `data/`: the frozen inputs and the label sheets; `data/README.md` describes each file, its source and its terms.
- `results/`: every saved run the manuscript cites, each with its configuration, design, questions and a record of how
  it was made. The re-sampled runs of amendment 1 (`p02-main-resampled`, `p02-main-qwen-resampled`) and their analyses
  are the primary results; the adjudicated runs they were copied from (`p02-main-adjudicated`,
  `p02-main-qwen-adjudicated`) and their analyses are the registered-seed sensitivity analysis.
- `paper/tables/`: the manuscript's generated tables. `tests/`: the unit tests. `vendor/researchkit/`: the small
  shared library the code imports (LLM client, cache, configuration and statistics helpers).
- `logs/full.log` and `logs/full-qwen.log`: excerpts holding only the Ollama record (version and model IDs) that
  `scripts/paper_numbers.py` reads; the full run logs are not included.

## Running

From this folder, with Python 3.13 and the packages in `requirements-lock.txt`:

    export PYTHONPATH=src:vendor
    python3 -m pytest tests -q

The manuscript's values and tables, from the saved runs (no model is called):

    python3 scripts/paper_numbers.py \
        --reg-main results/p02-main-adjudicated/20261123T014651Z \
        --reg-main-analysis results/p02-main-adjudicated-analysis/20261123T095538Z \
        --reg-qwen results/p02-main-qwen-adjudicated/20261123T195536Z \
        --reg-qwen-analysis results/p02-main-qwen-adjudicated-analysis/20261123T195600Z \
        --seeds-after-main results/p02-probe-seeds-resampled/20261125T060508Z \
        --seeds-after-qwen results/p02-probe-seeds-qwen-resampled/20261125T072022Z \
        --flat-map results/p02-flat-map/20261125T123319Z

It writes a new folder under `results/p02-paper/`, whose `macros.csv` (every value with its exact number and source
file) should equal `results/p02-paper/20261125T133547Z/macros.csv`, the values the manuscript prints. The script's
defaults are the re-sampled runs; `--reg-*` names the registered-seed runs. `python3 scripts/paper_figures.py` redraws
the two figures. `python3 scripts/run_analysis.py --run <run>` reruns a run's whole analysis; it refuses a run that
already has a `reanalysis/` folder, so run it on a copy without one.

Asking the models again needs Ollama and the model builds the supplement lists. The Makefile's model targets also call
helper scripts from the author's workspace; the three that the registration fingerprints (`set_ollama_context.sh`,
`gpu_queue.sh`, `timestamp.sh`) are beside this folder, in `shared/ops/`. Every model request was cached under its
full content, but the cache holds the questions' text and is not included.

## Licences

The code is under the MIT licence (`LICENSE`). `DATA_LICENSE.md` gives the terms of the data: the question lists keep
their sources' licences, the name table comes from CC0 sources, the AAE rewrites carry Multi-VALUE's use restrictions,
and the other derived data are under CC BY 4.0.
