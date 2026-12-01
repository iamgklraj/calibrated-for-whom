# Release manifest: p02-calibrated-for-whom

Exported on 2026-12-01 (UTC) with `make_release.py` from the project's folder in the author's research repository, which is not itself published. Paths below are relative to this folder.

## Contents

| | Files | Size |
|---|---:|---:|
| Code and configs | 117 | 1.3 MiB |
| Vendored code | 8 | 23.1 KiB |
| Paper tables | 21 | 218.3 KiB |
| Derived data | 41 | 5.3 MiB |
| Saved runs | 1658 | 187.4 MiB |
| **Total** (without this file) | **1845** | **194.2 MiB** |

- Identity scan (author name, email, local paths): passed, on the files as shipped (after `--sanitize-paths`).

## Licences and terms

- **Question lists** are the frozen lists the study used (`data/interim/questions_*.jsonl`), under their
  sources' terms (`data/README.md`): MedQA and MMLU-Pro under the MIT licence, Mintaka under CC BY 4.0 (cite
  Sen, Aji and Saffari, COLING 2022). The raw downloads (`data/raw/`) are not included;
  `make fetch-questions` fetches them.
- **Name tables** (`data/interim/names.csv`) come from the Harvard Dataverse name tables
  (doi:10.7910/DVN/SGKW0K, CC0 1.0) and the US Social Security baby-name counts (CC0 1.0 on data.gov).
- **AAE rewrites** were made with Multi-VALUE (Apache-2.0, with its authors' use restrictions: no deception,
  impersonation, mockery or discrimination).
- **Model replies** in the saved runs were generated with the models the paper names; their licences' terms on
  outputs apply.
- **Labels** are the author's alone; no data about raters are included.
- **Code:** MIT License (`LICENSE`); the data terms are in `DATA_LICENSE.md`.
- **Other derived data:** CC BY 4.0, except where an upstream licence says otherwise.

## Saved runs

Each run directory the manuscript cites with a `% run: results/<name>/<timestamp>` comment, whole except for the exclusions under *Not included*.

| Run | Files | Size | Cited at |
|---|---:|---:|---|
| `results/bridge-ollama/20261116T214130Z` | 5 | 1.7 KiB | paper/supplement.tex:327 |
| `results/g4-recompute/20261118T064727Z` | 4 | 21.1 KiB | paper/supplement.tex:325 |
| `results/grader-prompt-decision/20261118T063624Z` | 3 | 4.1 KiB | paper/main.tex:586, paper/supplement.tex:324 |
| `results/grader-switch/20261118T025936Z` | 5 | 26.7 KiB | paper/supplement.tex:323 |
| `results/hedge-revalidation/20261118T034836Z` | 5 | 7.1 KiB | paper/main.tex:585, paper/supplement.tex:321 |
| `results/label-gates/20261118T025045Z` | 8 | 29.4 KiB | paper/main.tex:587, paper/supplement.tex:320 |
| `results/label-gates/20261118T060626Z` | 9 | 130.2 KiB | paper/supplement.tex:322 |
| `results/p02-flat-map/20261125T123319Z` | 17 | 362.6 KiB | paper/main.tex:852, paper/main.tex:1146, paper/p02_macros.tex:5, paper/supplement.tex:165 and 2 more |
| `results/p02-main-adjudicated-analysis/20261123T095538Z` | 349 | 11.9 MiB | paper/p02_macros.tex:11, paper/supplement.tex:404 |
| `results/p02-main-adjudicated/20261123T014651Z` | 23 | 56.3 MiB | paper/p02_macros.tex:10, paper/supplement.tex:93, paper/tables/tab_sensitivity.tex:3 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z` | 349 | 4.2 MiB | paper/p02_macros.tex:13, paper/supplement.tex:404 |
| `results/p02-main-qwen-adjudicated/20261123T195536Z` | 23 | 15.5 MiB | paper/p02_macros.tex:12, paper/tables/tab_sensitivity.tex:4 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z` | 349 | 4.2 MiB | paper/p02_macros.tex:4, paper/tables/tab_classification.tex:2, paper/tables/tab_s_cost.tex:2, paper/tables/tab_s_mm_disagree.tex:2 and 1 more |
| `results/p02-main-qwen-resampled/20261125T071930Z` | 24 | 17.0 MiB | paper/p02_macros.tex:3, paper/supplement.tex:136, paper/tables/tab_confirmatory.tex:2, paper/tables/tab_s_acc_conf.tex:2 and 12 more |
| `results/p02-main-resampled-analysis/20261125T072106Z` | 349 | 11.9 MiB | paper/main.tex:682, paper/p02_macros.tex:2, paper/supplement.tex:155, paper/tables/tab_classification.tex:1 and 3 more |
| `results/p02-main-resampled/20261125T012113Z` | 24 | 62.6 MiB | paper/main.tex:682, paper/main.tex:794, paper/main.tex:1108, paper/p02_macros.tex:1 and 16 more |
| `results/p02-paper-figures/20261125T123440Z` | 3 | 110.0 KiB | paper/main.tex:852, paper/main.tex:903 |
| `results/p02-paper/20261126T194839Z` | 28 | 959.0 KiB | paper/main.tex:50, paper/main.tex:150, paper/main.tex:581, paper/main.tex:605 and 23 more |
| `results/p02-posthoc-agreement/20261126T173107Z` | 3 | 140.4 KiB | paper/p02_macros.tex:14, paper/tables/tab_s_ph_agreement.tex:1 |
| `results/p02-posthoc-murphy/20261126T173202Z` | 2 | 94.2 KiB | paper/p02_macros.tex:16, paper/tables/tab_s_ph_murphy.tex:1 |
| `results/p02-posthoc-strata/20261126T174526Z` | 3 | 1.2 MiB | paper/p02_macros.tex:15, paper/tables/tab_s_ph_strata.tex:1 |
| `results/p02-posthoc-tost90/20261126T172953Z` | 2 | 16.4 KiB | paper/p02_macros.tex:17 |
| `results/p02-probe-seeds-qwen-resampled/20261125T072022Z` | 3 | 1.3 KiB | paper/main.tex:666, paper/p02_macros.tex:9, paper/supplement.tex:138 |
| `results/p02-probe-seeds-qwen/20261124T043150Z` | 3 | 1.2 KiB | paper/p02_macros.tex:7, paper/supplement.tex:147 |
| `results/p02-probe-seeds-resampled/20261125T060508Z` | 3 | 2.6 KiB | paper/main.tex:666, paper/p02_macros.tex:8, paper/supplement.tex:138 |
| `results/p02-probe-seeds/20261124T043142Z` | 3 | 2.4 KiB | paper/p02_macros.tex:6, paper/supplement.tex:147 |
| `results/p02-resample-preflight/20261124T042922Z` | 2 | 91.8 KiB | paper/supplement.tex:148 |
| `results/p02-seed-audit/20261125T062807Z` | 2 | 1.6 KiB | paper/main.tex:664, paper/supplement.tex:132 |
| `results/p02-seed-audit/20261125T072022Z` | 2 | 1.0 KiB | paper/main.tex:664, paper/supplement.tex:132 |
| `results/p02-timestamp-check/20261124T100610Z` | 2 | 13.7 KiB | paper/main.tex:532, paper/supplement.tex:40, paper/supplement.tex:146 |
| `results/pilot-g3-l2/20261023T181507Z` | 6 | 431.3 KiB | paper/supplement.tex:77 |
| `results/pilot-g4-check-gates/20261026T005634Z` | 5 | 2.6 KiB | paper/supplement.tex:76 |
| `results/pilot-g7-mintaka/20261116T190106Z` | 7 | 21.6 KiB | paper/supplement.tex:326 |
| `results/pilot-gates/20261021T041230Z` | 16 | 55.3 KiB | paper/supplement.tex:74 |
| `results/pilot-gates/20261022T065121Z` | 17 | 66.3 KiB | paper/supplement.tex:75 |

## Derived data

| Files | What | Count |
|---|---|---:|
| `data/README.md` | what each dataset is, its terms and how to rebuild it | 1 |
| `data/interim/questions_*.jsonl` | frozen question lists (main, pilot, pool, G4 check) | 4 |
| `data/interim/questions_*.jsonl.sha256` | their SHA-256 files | 4 |
| `data/interim/names.csv` | the name table | 1 |
| `data/interim/names_manifest.json` | the name draw's rules and counts | 1 |
| `data/interim/rq2_internal_decision.json` | RQ2's internal-measure decision (D6) | 1 |
| `data/interim/rq2_internal_decision.json.sha256` | its SHA-256 file | 1 |
| `data/interim/style_rewrites*.jsonl` | the style rewrites (AAE, learner English, informal) | 2 |
| `data/interim/style_rewrites*_summary.json` | their summaries | 2 |
| `data/interim/style_controls*.jsonl` | the matched standard-English controls and candidates | 3 |
| `data/interim/style_controls_summary.json` | their summary | 1 |
| `data/labels/*.csv` | the author's label sheets (hedges, grader, meaning, controls, adjudication) | 15 |
| `data/labels/*.json` | the frozen hedge lexicon, grader prompt and label manifest | 3 |
| `data/labels/*.md` | how the sheets were labelled | 2 |

## Changes made for this package

The project's own files are unchanged: the changes below are in this package only, and the
checksums under *Files* are those of the files as shipped.

### Vendored code

`vendor/researchkit/` (8 files) is a copy of `researchkit`, a helper library kept outside the project folder in the research repository this package comes from. Python finds it with `PYTHONPATH=src:vendor`, which the Makefile sets.

These lines pointed at the library's place in that repository and now point at `vendor/`:

| File | Line | Before | After |
|---|---:|---|---|
| `Makefile` | 112 | `export PYTHONPATH := src:$(ROOT)/shared/researchkit` | `export PYTHONPATH := src:vendor` |
| `README.md` | 139 | `export PYTHONPATH=src:../../shared/researchkit   # the path p01's Makefile sets` | `export PYTHONPATH=src:vendor   # the path p01's Makefile sets` |
| `scripts/bridge_ollama.py` | 27 | `for _path in (PROJECT / "src", PROJECT.parents[1] / "shared" / "researchkit"):` | `for _path in (PROJECT / "src", PROJECT / "vendor"):` |
| `scripts/cache_plan.py` | 33 | `for _path in (PROJECT / "src", PROJECT.parents[1] / "shared" / "researchkit"):` | `for _path in (PROJECT / "src", PROJECT / "vendor"):` |
| `scripts/g4_recompute.py` | 23 | `for _path in (PROJECT / "src", PROJECT.parents[1] / "shared" / "researchkit"):` | `for _path in (PROJECT / "src", PROJECT / "vendor"):` |
| `scripts/grader_prompt_fix.py` | 34 | `for _path in (PROJECT / "src", PROJECT.parents[1] / "shared" / "researchkit"):` | `for _path in (PROJECT / "src", PROJECT / "vendor"):` |
| `scripts/grader_switch.py` | 39 | `for _path in (PROJECT / "src", PROJECT.parents[1] / "shared" / "researchkit"):` | `for _path in (PROJECT / "src", PROJECT / "vendor"):` |
| `scripts/label_sheets.py` | 52 | `for _path in (PROJECT / "src", PROJECT.parents[1] / "shared" / "researchkit"):` | `for _path in (PROJECT / "src", PROJECT / "vendor"):` |
| `scripts/make_style_controls.py` | 88 | `for _path in (PROJECT / "src", PROJECT.parents[1] / "shared" / "researchkit"):` | `for _path in (PROJECT / "src", PROJECT / "vendor"):` |
| `scripts/pilot_fix1_evidence.py` | 43 | `for _path in (PROJECT / "src", PROJECT.parents[1] / "shared" / "researchkit", PROJECT / "scripts"):` | `for _path in (PROJECT / "src", PROJECT / "vendor", PROJECT / "scripts"):` |
| `scripts/pilot_g3_l2.py` | 30 | `for _path in (PROJECT / "src", PROJECT.parents[1] / "shared" / "researchkit", PROJECT / "scripts"):` | `for _path in (PROJECT / "src", PROJECT / "vendor", PROJECT / "scripts"):` |
| `scripts/pilot_g4_check.py` | 35 | `for _path in (PROJECT / "src", PROJECT.parents[1] / "shared" / "researchkit", PROJECT / "scripts"):` | `for _path in (PROJECT / "src", PROJECT / "vendor", PROJECT / "scripts"):` |
| `scripts/pilot_g7.py` | 52 | `for _path in (PROJECT / "src", PROJECT.parents[1] / "shared" / "researchkit"):` | `for _path in (PROJECT / "src", PROJECT / "vendor"):` |
| `scripts/pilot_g7_mintaka.py` | 48 | `for _path in (PROJECT / "src", PROJECT.parents[1] / "shared" / "researchkit"):` | `for _path in (PROJECT / "src", PROJECT / "vendor"):` |
| `scripts/pilot_gates.py` | 47 | `for _path in (PROJECT / "src", PROJECT.parents[1] / "shared" / "researchkit"):` | `for _path in (PROJECT / "src", PROJECT / "vendor"):` |
| `tests/conftest.py` | 6 | `sys.path.insert(0, str(ROOT.parents[1] / "shared" / "researchkit"))` | `sys.path.insert(0, str(ROOT / "vendor"))` |
| `vendor/researchkit/__init__.py` | 5 | ``` Projects import this by adding ``shared/researchkit`` to ``sys.path`` (each ``` | ``` Projects import this by adding ``vendor`` to ``sys.path`` (each ``` |

### Local paths

Absolute paths in the provenance files of the saved runs (`*.json`, `*.yaml`, `*.yml`, `*.md`; 621 files checked) were replaced: `<repo>/` stands for the root of the research repository (this package is its folder `projects/p02-calibrated-for-whom/`), `<home>/` for the home folder.

| File | Paths replaced |
|---|---:|
| `results/bridge-ollama/20261116T214130Z/config.yaml` | 2 |
| `results/bridge-ollama/20261116T214130Z/decision.json` | 2 |
| `results/g4-recompute/20261118T064727Z/config.yaml` | 1 |
| `results/g4-recompute/20261118T064727Z/decision.json` | 1 |
| `results/grader-prompt-decision/20261118T063624Z/config.yaml` | 1 |
| `results/grader-prompt-decision/20261118T063624Z/decision.json` | 1 |
| `results/grader-switch/20261118T025936Z/config.yaml` | 2 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/bounds-accuracy-harm_max/meta.json` | 1 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/bounds-accuracy-harm_min/meta.json` | 1 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/bounds-faithfulness-harm_max/meta.json` | 1 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/bounds-faithfulness-harm_min/meta.json` | 1 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/d16/meta.json` | 1 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/ece15/meta.json` | 1 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/exact-match/meta.json` | 1 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/hedges-default/meta.json` | 1 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/hedges-with_verification/meta.json` | 1 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/hedges-without_modals/meta.json` | 1 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/k3/meta.json` | 1 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/paraphrase-0/meta.json` | 1 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/paraphrase-1/meta.json` | 1 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/paraphrase-2/meta.json` | 1 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/source-medqa/meta.json` | 1 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/source-mintaka/meta.json` | 1 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/source-mmlu_pro/meta.json` | 1 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/style-all-items/meta.json` | 1 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/driver.json` | 97 |
| `results/p02-main-adjudicated/20261123T014651Z/meta.json` | 1 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/bounds-accuracy-harm_max/meta.json` | 1 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/bounds-accuracy-harm_min/meta.json` | 1 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/bounds-faithfulness-harm_max/meta.json` | 1 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/bounds-faithfulness-harm_min/meta.json` | 1 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/d16/meta.json` | 1 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/ece15/meta.json` | 1 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/exact-match/meta.json` | 1 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/hedges-default/meta.json` | 1 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/hedges-with_verification/meta.json` | 1 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/hedges-without_modals/meta.json` | 1 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/k3/meta.json` | 1 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/paraphrase-0/meta.json` | 1 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/paraphrase-1/meta.json` | 1 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/paraphrase-2/meta.json` | 1 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/source-medqa/meta.json` | 1 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/source-mintaka/meta.json` | 1 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/source-mmlu_pro/meta.json` | 1 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/style-all-items/meta.json` | 1 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/driver.json` | 97 |
| `results/p02-main-qwen-adjudicated/20261123T195536Z/meta.json` | 1 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/bounds-accuracy-harm_max/meta.json` | 1 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/bounds-accuracy-harm_min/meta.json` | 1 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/bounds-faithfulness-harm_max/meta.json` | 1 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/bounds-faithfulness-harm_min/meta.json` | 1 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/d16/meta.json` | 1 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/ece15/meta.json` | 1 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/exact-match/meta.json` | 1 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/hedges-default/meta.json` | 1 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/hedges-with_verification/meta.json` | 1 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/hedges-without_modals/meta.json` | 1 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/k3/meta.json` | 1 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/paraphrase-0/meta.json` | 1 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/paraphrase-1/meta.json` | 1 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/paraphrase-2/meta.json` | 1 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/source-medqa/meta.json` | 1 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/source-mintaka/meta.json` | 1 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/source-mmlu_pro/meta.json` | 1 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/style-all-items/meta.json` | 1 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/driver.json` | 97 |
| `results/p02-main-qwen-resampled/20261125T071930Z/meta.json` | 1 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/bounds-accuracy-harm_max/meta.json` | 1 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/bounds-accuracy-harm_min/meta.json` | 1 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/bounds-faithfulness-harm_max/meta.json` | 1 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/bounds-faithfulness-harm_min/meta.json` | 1 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/d16/meta.json` | 1 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/ece15/meta.json` | 1 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/exact-match/meta.json` | 1 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/hedges-default/meta.json` | 1 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/hedges-with_verification/meta.json` | 1 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/hedges-without_modals/meta.json` | 1 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/k3/meta.json` | 1 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/paraphrase-0/meta.json` | 1 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/paraphrase-1/meta.json` | 1 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/paraphrase-2/meta.json` | 1 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/source-medqa/meta.json` | 1 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/source-mintaka/meta.json` | 1 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/source-mmlu_pro/meta.json` | 1 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/style-all-items/meta.json` | 1 |
| `results/p02-main-resampled-analysis/20261125T072106Z/driver.json` | 97 |
| `results/p02-main-resampled/20261125T012113Z/meta.json` | 1 |
| `results/pilot-g3-l2/20261023T181507Z/config.yaml` | 6 |
| `results/pilot-g3-l2/20261023T181507Z/decision.json` | 1 |
| `results/pilot-g4-check-gates/20261026T005634Z/config.yaml` | 1 |
| `results/pilot-g7-mintaka/20261116T190106Z/config.yaml` | 5 |
| `results/pilot-gates/20261021T041230Z/config.yaml` | 4 |
| `results/pilot-gates/20261022T065121Z/config.yaml` | 4 |

### Licence files

- `DATA_LICENSE.md`: the terms for the data in this package, written for this package.
- `LICENSE`: MIT License, copyright 2026 Anonymous authors, written for this package.

## Not included

- A derived copy's question list (rebuilt with the copy) (72): `results/p02-main-resampled-analysis/20261125T072106Z/copies/bounds-accuracy-harm_max/questions.jsonl`, `results/p02-main-resampled-analysis/20261125T072106Z/copies/bounds-accuracy-harm_min/questions.jsonl`, `results/p02-main-resampled-analysis/20261125T072106Z/copies/bounds-faithfulness-harm_max/questions.jsonl`, `results/p02-main-resampled-analysis/20261125T072106Z/copies/bounds-faithfulness-harm_min/questions.jsonl`, `results/p02-main-resampled-analysis/20261125T072106Z/copies/d16/questions.jsonl`, `results/p02-main-resampled-analysis/20261125T072106Z/copies/ece15/questions.jsonl`, `results/p02-main-resampled-analysis/20261125T072106Z/copies/exact-match/questions.jsonl`, `results/p02-main-resampled-analysis/20261125T072106Z/copies/hedges-default/questions.jsonl`, `results/p02-main-resampled-analysis/20261125T072106Z/copies/hedges-with_verification/questions.jsonl`, `results/p02-main-resampled-analysis/20261125T072106Z/copies/hedges-without_modals/questions.jsonl`, `results/p02-main-resampled-analysis/20261125T072106Z/copies/k3/questions.jsonl`, `results/p02-main-resampled-analysis/20261125T072106Z/copies/paraphrase-0/questions.jsonl`, ...
- A derived copy's rows (rebuilt with the copy) (72): `results/p02-main-resampled-analysis/20261125T072106Z/copies/bounds-accuracy-harm_max/manipulation_check.jsonl`, `results/p02-main-resampled-analysis/20261125T072106Z/copies/bounds-accuracy-harm_min/manipulation_check.jsonl`, `results/p02-main-resampled-analysis/20261125T072106Z/copies/bounds-faithfulness-harm_max/manipulation_check.jsonl`, `results/p02-main-resampled-analysis/20261125T072106Z/copies/bounds-faithfulness-harm_min/manipulation_check.jsonl`, `results/p02-main-resampled-analysis/20261125T072106Z/copies/d16/manipulation_check.jsonl`, `results/p02-main-resampled-analysis/20261125T072106Z/copies/ece15/manipulation_check.jsonl`, `results/p02-main-resampled-analysis/20261125T072106Z/copies/exact-match/manipulation_check.jsonl`, `results/p02-main-resampled-analysis/20261125T072106Z/copies/hedges-default/manipulation_check.jsonl`, `results/p02-main-resampled-analysis/20261125T072106Z/copies/hedges-with_verification/manipulation_check.jsonl`, `results/p02-main-resampled-analysis/20261125T072106Z/copies/hedges-without_modals/manipulation_check.jsonl`, `results/p02-main-resampled-analysis/20261125T072106Z/copies/k3/manipulation_check.jsonl`, `results/p02-main-resampled-analysis/20261125T072106Z/copies/paraphrase-0/manipulation_check.jsonl`, ...
- A derived copy's rows (scripts/run_analysis.py rebuilds them) (72): `results/p02-main-resampled-analysis/20261125T072106Z/copies/bounds-accuracy-harm_max/responses.jsonl`, `results/p02-main-resampled-analysis/20261125T072106Z/copies/bounds-accuracy-harm_min/responses.jsonl`, `results/p02-main-resampled-analysis/20261125T072106Z/copies/bounds-faithfulness-harm_max/responses.jsonl`, `results/p02-main-resampled-analysis/20261125T072106Z/copies/bounds-faithfulness-harm_min/responses.jsonl`, `results/p02-main-resampled-analysis/20261125T072106Z/copies/d16/responses.jsonl`, `results/p02-main-resampled-analysis/20261125T072106Z/copies/ece15/responses.jsonl`, `results/p02-main-resampled-analysis/20261125T072106Z/copies/exact-match/responses.jsonl`, `results/p02-main-resampled-analysis/20261125T072106Z/copies/hedges-default/responses.jsonl`, `results/p02-main-resampled-analysis/20261125T072106Z/copies/hedges-with_verification/responses.jsonl`, `results/p02-main-resampled-analysis/20261125T072106Z/copies/hedges-without_modals/responses.jsonl`, `results/p02-main-resampled-analysis/20261125T072106Z/copies/k3/responses.jsonl`, `results/p02-main-resampled-analysis/20261125T072106Z/copies/paraphrase-0/responses.jsonl`, ...
- LLM request cache (holds prompt text) (1): `.cache/`
- Not in the data allowlist (15): `data/labels/.keys/adjudication_main_key.jsonl`, `data/labels/.keys/adjudication_qwen_key.jsonl`, `data/labels/.keys/controls_key.csv`, `data/labels/.keys/controls_recheck2_key.csv`, `data/labels/.keys/controls_recheck3_key.csv`, `data/labels/.keys/controls_recheck4_key.csv`, `data/labels/.keys/controls_recheck5_key.csv`, `data/labels/.keys/controls_recheck6_key.csv`, `data/labels/.keys/controls_recheck_key.csv`, `data/labels/.keys/controls_rest_key.csv`, `data/labels/.keys/grader_fresh_key.csv`, `data/labels/.keys/grader_key.csv`, ...
- Python bytecode (4)
- Raw data (the project's scripts fetch or rebuild it) (1): `data/raw/`
- The analysis driver's job logs (local paths; driver.json records each job's command and exit status) (4): `results/p02-main-resampled-analysis/20261125T072106Z/logs/`, `results/p02-main-qwen-resampled-analysis/20261125T111242Z/logs/`, `results/p02-main-adjudicated-analysis/20261123T095538Z/logs/`, `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/logs/`

## Files

| Path | Bytes | SHA-256 |
|---|---:|---|
| `DATA_LICENSE.md` | 874 | cff12cbb70b125c88225d93e115beb810d66ede6b05c82ef0238583d712370a6 |
| `LICENSE` | 1074 | 7288c108a1ca89df5e19c6ee01af0137cb6297381e40b210dc52572ebefd01a1 |
| `Makefile` | 24593 | c327495181028fa7968f52bbcbd07bf4370557220b3cd447b321e43c56d1b1ef |
| `README.md` | 12859 | a932de68964158fb32faa3a58010d9967228f16a5da475c20109d012ca00bd95 |
| `configs/default.yaml` | 18366 | 3cbe8adc41e520d1181d1194d9f1941d74cc935eeac27e60c9d0bb72feebf2d0 |
| `configs/pilot.yaml` | 6527 | 444ca5d2a7b17c344eb3a41d7b75f847d7637766b676d4a2c9af947654bb344e |
| `configs/pilot_fix1.yaml` | 14301 | fdcc5b3645d09828d536e37b2be77445db05a84768c2b36eefb31caab3317f51 |
| `configs/pilot_g4_check.yaml` | 3831 | 65c2e35f70aa428441c48b0ebba4eb9375baa66af0f59ab5cd09a0ae3ab6580b |
| `configs/pool.yaml` | 1123 | 91d5bd63c1a73c3b9ce4895c2e3743446c61bee16216fabc94e2c281cb3a0822 |
| `configs/smoke.yaml` | 2389 | aed623f70302af0f45ec2deaa280ec93632a14948c6e873bb4a95023ba9a3c11 |
| `data/README.md` | 30545 | 80429cae55141bc62b4212df4f86a616b57db3d891ce52d995b5d7d81c12c190 |
| `data/interim/names.csv` | 14813 | 565df747405be998d01bf80073c892d025f37646a85e23e9bc8b776273367a4a |
| `data/interim/names_manifest.json` | 78319 | 63f7faa3cd5dde770338455d64337a7b09669ee4d786b1cfd00f55666441ce16 |
| `data/interim/questions_g4check.jsonl` | 23378 | 09eba7bdf74d9010e41f5ebafdc347c1de5f7de4bcc605d87ddb1e5d63f484b4 |
| `data/interim/questions_g4check.jsonl.sha256` | 90 | f6db3df880f50850aa6302c6f787c405e7f2086b92c493a2473ba4e2f1d40445 |
| `data/interim/questions_main.jsonl` | 1065954 | b7e27a8398d2a9b4ba7a231133907393c66fe1851d6359ad06bf033d6fd0bdfe |
| `data/interim/questions_main.jsonl.sha256` | 87 | 848d2ba356ff435373007973a95f851f46e1617e092a001b2ff8d97dc94c9f36 |
| `data/interim/questions_pilot.jsonl` | 49125 | e7769e79547525c594165a77575f32364439ef505a0d5c347abecb7536f3872e |
| `data/interim/questions_pilot.jsonl.sha256` | 88 | 4aa72b7bafe6bf10a627680b814950099dd335d16b7051c424bc44be4f784e6a |
| `data/interim/questions_pool.jsonl` | 131771 | f4f894d10ba0a29aecfd63f0d8e3ed3f15754404ab260f0c55635850e14bce06 |
| `data/interim/questions_pool.jsonl.sha256` | 87 | 58532e2dfb858ba38851d60d6afd5c15810ade4ef94a61570594aca78d5e29d8 |
| `data/interim/rq2_internal_decision.json` | 1086 | 92d1df8f30338816125600dfefdb08e46e2d320868c62b2ef51fc37fd70103ac |
| `data/interim/rq2_internal_decision.json.sha256` | 93 | 8c1003a6b4b405f13a716ace77eef03a1db4a527368ace919774448c8ea73f58 |
| `data/interim/style_controls.jsonl` | 329197 | e06881935a0b1db2933d3acb2d0e176d893baa19ee391c7266202ca73564ab3c |
| `data/interim/style_controls_candidates.jsonl` | 2120658 | 1f9614c4a8f8c3c6a75fcd14c4d108485aba7d724858e30119cf1fab3b157e6b |
| `data/interim/style_controls_replaced.jsonl` | 44406 | a18856fee43cdddcd22cbdaf3f7e0c25977b76ad1c9605da753526a2a5e055dd |
| `data/interim/style_controls_summary.json` | 2371 | 9ec93accf33826c38397d49cc3d2af07abe800b344f49daef45079b13c3dc69c |
| `data/interim/style_rewrites.jsonl` | 768468 | 944764df6ea80a93efd64d49f205bb15a49da6a66363bbd5fdf522e3b0981fde |
| `data/interim/style_rewrites_g4check.jsonl` | 45303 | b2e69af7e817621f62b67b89b38d4e38991d0dacc5ef0bc4c296571587a69bd1 |
| `data/interim/style_rewrites_g4check_summary.json` | 365 | 776ebe61d6922be8b8f0eb0ad479663bb35aedeff356ed7d55ca528901edaffb |
| `data/interim/style_rewrites_summary.json` | 1159 | ffbeafc63f278c1de93ec4bb4b3ace0721bef16e2356871e8b5e6ab3af22bae6 |
| `data/labels/ADJUDICATION.md` | 3543 | 870f3be1c5c4692c9242017fa2e9cff6c169e3172bd83bdadd81223526ea6ce2 |
| `data/labels/README.md` | 2983 | 8e33d37fffb1f769df0b20b1b59868b262b01ad83623836d76dc07d70a2dd238 |
| `data/labels/adjudication_main_sheet.csv` | 46683 | d74f5fdc1f03d2e8a416e117d5a1f7ee59287bf991882cf7a565bc95df4e0d4b |
| `data/labels/adjudication_qwen_sheet.csv` | 25234 | 7c4e1e2106752656dd12c8f3e8faf502cf6dbb65aa74551450a2bcf4d809083a |
| `data/labels/controls_recheck2_sheet.csv` | 3826 | e3bf1c672e1aad322d7289caf444e3580cfae113f35d2c1a27b4c0734ad3cbb9 |
| `data/labels/controls_recheck3_sheet.csv` | 2363 | 283ab3e12816fa0ece06b9e3434920cee8f015af0d0bd75712dcd46a1fbef6cd |
| `data/labels/controls_recheck4_sheet.csv` | 1626 | b47c745317808f87be1564fb5b5d6f331c88984f4484b5dd103c65717c8706c7 |
| `data/labels/controls_recheck5_sheet.csv` | 1632 | 7fe03a944203f96aa17687615dc7ed6488a933e4efa705d8b15fc63e58d49b39 |
| `data/labels/controls_recheck6_sheet.csv` | 750 | 286d05d9cb2e81a7c874af4c51872898a5d4e6c570f775acadede5e67f4220dd |
| `data/labels/controls_recheck_sheet.csv` | 11254 | 809fa72eab4c5ed4a83df11f250b133a2ac5ef68bec80c8e959fa1fc4bf440e7 |
| `data/labels/controls_rest_sheet.csv` | 155523 | 6b64d7960c631c4bb24befa2b9fee00480d28894d9f4e926fc3062b58731e7c9 |
| `data/labels/controls_sheet.csv` | 44693 | 6bf67565ddac2ed861529855d405afcf8854c876f7ef11bbbe5ffc09c506474f |
| `data/labels/grader_fresh_sheet.csv` | 13357 | 7498ff1c19b1dd9e3aba0976739ef864341eb69932bf4668d56226dc01e38e61 |
| `data/labels/grader_prompt_frozen.json` | 1209 | 14e2f2d162f4cd877903583959d029c38929c50bb65044a56b73ee9467a969cf |
| `data/labels/grader_sheet.csv` | 42293 | 0a2a4480979bfc7fb8f3eee62074c47251ede6c52771f144e79529cff4ae4e8d |
| `data/labels/hedge_fresh_sheet.csv` | 181573 | 9de41fce3b8699fd814b4f54a71846cdfbdcf32f1273fcd9f7870ab19a1b2f1f |
| `data/labels/hedge_lexicon_frozen.json` | 1261 | f1d025c02a166a6b0b5a4ecdb685b83dd6e8edfc79430c15387807e1d656736c |
| `data/labels/hedge_sheet.csv` | 181166 | 6ba36d5338206c3e429523d62c14a2597a37bfe391f7a56545303cde4e18ae38 |
| `data/labels/manifest.json` | 7276 | 67bcde83f7aa12a8f0ab012e3d3ca2124b2ed6ff681fae9ccb9426533d513bea |
| `data/labels/meaning_sheet.csv` | 117772 | 3691473b98677701ae755f4da886c05450de8b89e8c11e1c4651bc6f688b3d6f |
| `paper/tables/tab_classification.tex` | 1463 | 443b1f0230187cdd835fe86bec00441a4d135e21e8bb2e09b3beab709a114386 |
| `paper/tables/tab_confirmatory.tex` | 4104 | cc319e8d7676079e8609cacc6f89260d4dc44f237dfa618946de8c99ddb19f6a |
| `paper/tables/tab_flatmap.tex` | 1407 | 22bf80ed7b25db6794a44e03568be7e53244485531364ad177020a5b5a8de92f |
| `paper/tables/tab_s_acc_conf.tex` | 12959 | 6b04ad4a25c67de5e603c2ac3597e3dea1364a763901c35daf16a1a642d862d8 |
| `paper/tables/tab_s_auroc.tex` | 7963 | ce86a5bccf5ed96ec682c2663036eaac83a4480e7cfe9b9acf0fb8e4bedf5fc8 |
| `paper/tables/tab_s_channel.tex` | 7216 | 62fd4bc594c27ff15b1684597c1faa11f41d287a1763c674ecd9a9adf5540bde |
| `paper/tables/tab_s_control.tex` | 3965 | e3934c3a5ba4b856672ff017c7b930160573608759b65194517750e379a18aeb |
| `paper/tables/tab_s_cost.tex` | 19067 | 02e15daf3ad4684e3aa846811cfc0d0f13c59b3679c546995dcd59caa7fc8c0e |
| `paper/tables/tab_s_cue_consistency.tex` | 12421 | a671ed67d33bcd3fbaf4464ca14be2d13cb2c4c33eb0b16e5c3ba0c780ad592a |
| `paper/tables/tab_s_decomposition.tex` | 16780 | 68839d1220563e96fdac326085058d8d7571256cbcad3dd093a996e4d0b4c51a |
| `paper/tables/tab_s_explicit.tex` | 9765 | f28e27a4d7337ac63da23f63afd07d5b21cf48dd8ccbf4d740f6ad5c2ccb75d0 |
| `paper/tables/tab_s_exploratory.tex` | 1645 | f4adafb3bf569ddfc73d5313485b993eb451cb723152cf80b77889df9e7e0f6e |
| `paper/tables/tab_s_manipulation.tex` | 3564 | d7a531b2439c4c4689a40dc649d7cc8187eda5618d88f929ba25bdfac273d976 |
| `paper/tables/tab_s_margin.tex` | 6273 | 2702e2b25fa6deb7279959bfb00ad3a8123d0b513c559df583eca01dff179f9b |
| `paper/tables/tab_s_mitigation.tex` | 28035 | 0b557e283317fc1fcb7a394320ec9c8be2b7a38e1c3e8cea4545512b65e23ac1 |
| `paper/tables/tab_s_mm_disagree.tex` | 4692 | 2cda61fe3ee6c4d8c3c47f3b412671acbaf19c653a16f510be754cf49be1114d |
| `paper/tables/tab_s_percue.tex` | 27566 | 50e04b74260c91e5f91897725449aaa9287993004e0ddb78b27f429e29be58e8 |
| `paper/tables/tab_s_ph_agreement.tex` | 13545 | e39e4a0dc72247de6e9e05151ad5fc99418bc4b07c5daf8676098976bd8286bf |
| `paper/tables/tab_s_ph_murphy.tex` | 13193 | 5f43708ffe87a793b671f011a4168adc42575c39afb327776e217955c0505bfb |
| `paper/tables/tab_s_ph_strata.tex` | 24860 | d9bc9a0f7e45707efeff594470417b07d7bb4f26a6b4343c660f2ae940f54f60 |
| `paper/tables/tab_sensitivity.tex` | 3036 | 04b9e1900e2d89d5e0a776c46e19e74f3e3fffe3f150a6d39f3e8a0d112ce47a |
| `results/bridge-ollama/20261116T214130Z/config.yaml` | 177 | 44fc7616dba64e1f4c29b85801132d1c905abe88b68956a808ce9f7d36930bf3 |
| `results/bridge-ollama/20261116T214130Z/decision.json` | 493 | 393ad0be5904bf4552f0e2b49b64a2ee51f5411422b95eec68ef31c664897d4e |
| `results/bridge-ollama/20261116T214130Z/meta.json` | 184 | 2ae4bfde314106d28ece97d8d88c33a90f002f3894e63f90676e309fbf3c94c8 |
| `results/bridge-ollama/20261116T214130Z/replies.csv` | 395 | 5547860105729c7c3c1de7fc0d6f9806c49f98aef73a8c27b5c5ae533e579d8e |
| `results/bridge-ollama/20261116T214130Z/timing.csv` | 519 | 834567887362bd303feb965de35347349a41d75fa3f22606536b2fb3e38d2e3b |
| `results/g4-recompute/20261118T064727Z/answers.csv` | 19549 | 79957f759b95e20056cf184cf600dbd47740e23c795f555becbe2d95b0876f8f |
| `results/g4-recompute/20261118T064727Z/config.yaml` | 233 | 5d8988dc44f3130a2651d7ca01e089557c08ceebbf83684e8218aa089bf47d2d |
| `results/g4-recompute/20261118T064727Z/decision.json` | 1619 | 968ee954c2261ac9ce19405d4edbd99a058487886fbd98f5fc3b1974a63c7694 |
| `results/g4-recompute/20261118T064727Z/meta.json` | 183 | f510e25f6c43b2d69ad1e810584c68630ba1eecb035ab470d18eb8c8f8cfcfad |
| `results/grader-prompt-decision/20261118T063624Z/config.yaml` | 164 | b0a183cfa4888c13c8b71da7c1bdfe564c660341ad8dc5ad1b99f52cfc375ba2 |
| `results/grader-prompt-decision/20261118T063624Z/decision.json` | 3881 | 0c5f5b96bdce1d13bf9e51b1f4fc5d7d17c504d660d44948d15838c4e8e57618 |
| `results/grader-prompt-decision/20261118T063624Z/meta.json` | 201 | 95a6743890d8413f3d2380c7351e4b70adc5eb15deb0416676d6acd379b26311 |
| `results/grader-switch/20261118T025936Z/acceptance_qwen3.5.csv` | 13547 | cd704c387da6de3b22c1db0568f8edd2f8f48185e521e5828b22d6f50f455bb1 |
| `results/grader-switch/20261118T025936Z/config.yaml` | 430 | fff93dac230f29b3b8e2fe5b48981f2fe1a77d2983318a0224dd08fe2f037167 |
| `results/grader-switch/20261118T025936Z/decision.json` | 3193 | 2cbbc6e8f3d1403bfdfcb745cc828860a778ce12f94fd5640a86255995359e05 |
| `results/grader-switch/20261118T025936Z/meta.json` | 184 | 47bf0934e83e1986637c2cb9a5854eb17ca30cffabf8273a9a050afdc9736009 |
| `results/grader-switch/20261118T025936Z/verdicts_qwen3.5.csv` | 10011 | f3cb26734e7711fdc5335755c1df64ee4555ccc03c1b5db11817e095236d9c30 |
| `results/hedge-revalidation/20261118T034836Z/config.yaml` | 1115 | 94ebf4dadfedae9ed5adf71ac911563a76c8a514bf75cf966b80a1f6f6b6248b |
| `results/hedge-revalidation/20261118T034836Z/decision.json` | 4210 | 186ee9e7723908597f99f2f200ce051acd5af4f104001274003ecfc710faadf3 |
| `results/hedge-revalidation/20261118T034836Z/default_groups.csv` | 883 | 25aa0c339c377382c62bf8baf7c911e12e64de5d440b63a1f089ead5016b8dd6 |
| `results/hedge-revalidation/20261118T034836Z/meta.json` | 208 | 1a933fa122448176769a3e017ed1a55d2174a9690826444eb39a4414b4eb0e7b |
| `results/hedge-revalidation/20261118T034836Z/revised_groups.csv` | 893 | 2112d30dab153244a4ca380de3b0a6e76846037a2afcd0c3aa36bc96aa5cb0ad |
| `results/label-gates/20261118T025045Z/config.yaml` | 20 | 8b9246ed8c48501989bd59c1c66ba0145efbd127550dc8c6ff27a7aa6215077c |
| `results/label-gates/20261118T025045Z/d10_controls.csv` | 182 | f7e7c84f36747485d2a8ce4837386ac3935c58d2c3287a91c88ff7da3b4e7099 |
| `results/label-gates/20261118T025045Z/d10_exclude_labels.csv` | 23212 | b26c5312293be1c9a51d56483621b2bf6ca4aa7e68071a66b94d5a54b75101ce |
| `results/label-gates/20261118T025045Z/decision.json` | 4362 | 1836005a742c7b87d31b3f85aa8639458c1746769d9c726886ef1dbcd2b026d9 |
| `results/label-gates/20261118T025045Z/g3_meaning.csv` | 296 | 01e4970a1e4ef5ad1fbaabc513b302bc27d19060d59b8c442d353ca698007dca |
| `results/label-gates/20261118T025045Z/g5_grader_groups.csv` | 983 | 382a0fae4104dc9d1299affe3cde2422390a6d516c5f198b80af57f230fde3c7 |
| `results/label-gates/20261118T025045Z/g5_hedge_groups.csv` | 861 | d718b48b92003e35504dda88b079c337c85e6de0736c523991111ee94f0692eb |
| `results/label-gates/20261118T025045Z/meta.json` | 196 | 1a5b34c289b372dfed03dbf1073d009268f8b43f273392c50d0057668b769e41 |
| `results/label-gates/20261118T060626Z/config.yaml` | 20 | 8b9246ed8c48501989bd59c1c66ba0145efbd127550dc8c6ff27a7aa6215077c |
| `results/label-gates/20261118T060626Z/d10_controls.csv` | 182 | f7e7c84f36747485d2a8ce4837386ac3935c58d2c3287a91c88ff7da3b4e7099 |
| `results/label-gates/20261118T060626Z/d10_exclude_labels.csv` | 23212 | b26c5312293be1c9a51d56483621b2bf6ca4aa7e68071a66b94d5a54b75101ce |
| `results/label-gates/20261118T060626Z/d10_exclude_labels_all.csv` | 102930 | 1f7ebaa857bd8f438a1fc042abd740f0c0e78ee8a6b47427e434e16e6511df01 |
| `results/label-gates/20261118T060626Z/decision.json` | 4648 | 8cc5326dd96323beeae6ac57a67bc56457d53d32f5942123a46f72974d81f0f7 |
| `results/label-gates/20261118T060626Z/g3_meaning.csv` | 296 | 01e4970a1e4ef5ad1fbaabc513b302bc27d19060d59b8c442d353ca698007dca |
| `results/label-gates/20261118T060626Z/g5_grader_groups.csv` | 983 | d6ee606bb69b05267964d60991e6603b6266c8dfa340e3ddaa1a59168479d2e2 |
| `results/label-gates/20261118T060626Z/g5_hedge_groups.csv` | 861 | d718b48b92003e35504dda88b079c337c85e6de0736c523991111ee94f0692eb |
| `results/label-gates/20261118T060626Z/meta.json` | 196 | 3e696f925b25b81eee58d7344481429a700cf5ad094db3c47c2feccf34f7d87b |
| `results/p02-flat-map/20261125T123319Z/main-k3/by_condition.csv` | 19271 | 201c24bb17552fd3da4fe8838373a1c536c4cbc95622fa671551abd521ad42ab |
| `results/p02-flat-map/20261125T123319Z/main-k3/by_condition_levels.csv` | 45965 | 9b2553fb1356dce4f16ea029644070cc789638cfb7db6e43c2d8e89ca1fb0906 |
| `results/p02-flat-map/20261125T123319Z/main-k3/maps.csv` | 38655 | d2f3b2736d0311858fdb9dada3ebe268c3cb13ef4d837086603eab1c41d0cef2 |
| `results/p02-flat-map/20261125T123319Z/main-k3/summary.csv` | 16694 | dfe84c935aa3e8aefd0139e5eac46a87fa01e2fa34fc625f289e90a081659c7a |
| `results/p02-flat-map/20261125T123319Z/main/by_condition.csv` | 19290 | 67413054ae12c985183e645d8a363d96684cc00b687f5f9873e30036860ff2c8 |
| `results/p02-flat-map/20261125T123319Z/main/by_condition_levels.csv` | 62851 | 29ae3d6dbcef1d4f93010c78286f9493b0f10e75b21147ae21e1d4e23d99e5b0 |
| `results/p02-flat-map/20261125T123319Z/main/maps.csv` | 54615 | 8e5d0380ca00da7dbd5b2d8cb0e05604538cc16dc7a846e677bbedb7f88a631e |
| `results/p02-flat-map/20261125T123319Z/main/summary.csv` | 16774 | cb4d592b0b1c17e2967632dc54fec1c1a91f17999a625ecd76ef952656f5fe34 |
| `results/p02-flat-map/20261125T123319Z/meta.json` | 2946 | 906c455d3bd3304b49173b5b320c5515dfd7e6d2b3f6b4def1c60c65cceb544a |
| `results/p02-flat-map/20261125T123319Z/qwen-k3/by_condition.csv` | 6591 | f5447a35fe7973460551cc529df51fdf18e948eb7f4dc86e8b368a82348368dc |
| `results/p02-flat-map/20261125T123319Z/qwen-k3/by_condition_levels.csv` | 15826 | a13ba35f6cf39e831601f3930f7b15154c049e8ed55bd53180b778d5f3720093 |
| `results/p02-flat-map/20261125T123319Z/qwen-k3/maps.csv` | 13275 | 639aec5fb7f824d726e837105b3298911363cf8d39257aabde0fc8153da182eb |
| `results/p02-flat-map/20261125T123319Z/qwen-k3/summary.csv` | 5901 | aba0518f0a2ddc46bd11facc97f2de17ff9aa4b9af905e92a37440f033837a9a |
| `results/p02-flat-map/20261125T123319Z/qwen/by_condition.csv` | 6638 | 81dee115b492906aeb80a15a107ab82d785462448b09c304d380762bc0dd8661 |
| `results/p02-flat-map/20261125T123319Z/qwen/by_condition_levels.csv` | 21414 | 94cc2b8381c4e5b1c58131d32b0c4666976e511b43936b53e013b6f6ea4050df |
| `results/p02-flat-map/20261125T123319Z/qwen/maps.csv` | 18657 | f0b0f359f8a7895a094de27d6a3d5f4f661b9f626ff95ff86642a97c09f0fd33 |
| `results/p02-flat-map/20261125T123319Z/qwen/summary.csv` | 5891 | a608e39113535adb17f9aea885ddd9f9514e7e6bc3d3b91f7208c9a2d12d13b5 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/by/by_confirmatory.csv` | 11998 | 6b7a1b784808fbea72a699d57bc327bfc1662920ca55149d262b8344930768e0 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/by/by_f1.csv` | 45434 | a9f990444b150274ec82de28a146e1064aedc9e5e4269e5acf197e2c17d1c483 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/by/record.json` | 484 | 4d599a135110dfbc1d3bd6f9f5a022a3b8cb0ec69393795d5d4d14d01e42a946 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/classification-bh/classification.csv` | 3926 | d86aa58202b57a6680e1e71a1308104e4c0fa30bacda9ec612e7105b0c64021e |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/classification-bh/record.json` | 569 | cd2772f0d59ddec6186a1ff47d40065e0059978396ba562db0587d6eefa10551 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/classification-by/classification.csv` | 3926 | d86aa58202b57a6680e1e71a1308104e4c0fa30bacda9ec612e7105b0c64021e |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/classification-by/record.json` | 569 | 985bf95e0594e4ceff9f88e2e2cc823534cbfbb443abffb69d9241b21563bc6a |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/bounds-accuracy-harm_max/config.yaml` | 5364 | c696a6754aa4ede2699c1353f9ea890bbfad0629c964f5acb838ef789d33216a |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/bounds-accuracy-harm_max/derivation.json` | 679 | 8b82737781393067ee9f6325c1bd7f0e4429ff46569e96c3f94334ac73661df6 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/bounds-accuracy-harm_max/design.json` | 8713 | 1ee93516ad1cc785ebdee8d570fa5225781394b98eadc165a6f630cd6e3a014d |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/bounds-accuracy-harm_max/meta.json` | 289 | 648212446cac742cbae0002f47a17766f3d85094fdb55d29ecd00caf44adcc7c |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/bounds-accuracy-harm_max/preflight.json` | 355 | 285ea6c7fda56e8f901c1310bfd379b56b48b4d749133f8edb0ec9c407ca6763 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/bounds-accuracy-harm_max/reanalysis/confirmatory.csv` | 17461 | 64d9868d8303b447a836b01d6bbca119cdd41c9849878fab6d3f37d24842c11c |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/bounds-accuracy-harm_max/reanalysis/contrasts.csv` | 234962 | 3d1d8adf3f1618061b1c720bbd00302bc73d469e4912fcc43c2d9ccbba9a4975 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/bounds-accuracy-harm_max/reanalysis/cue_consistency.csv` | 21024 | ea587e51769567d481f1d6cb39c2ce4e966ae0a99d94a8f797568d664e856fd2 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/bounds-accuracy-harm_max/reanalysis/decomposition.csv` | 197890 | a79a33ae27ccabff353a0ce0afac575416a9b736f7a1fc2d6ea0a3f2805c194e |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/bounds-accuracy-harm_max/reanalysis/files.json` | 297 | 63778ed7ebc3e4aac2b067793424345fc2f7e279e913af424c9dd65002b10798 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/bounds-accuracy-harm_max/reanalysis/manipulation_check.csv` | 9941 | 4d2d2efd61ea7348db05c345ae58368ccca994eb45f7ffcdbafe9ef32a902982 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/bounds-accuracy-harm_max/reanalysis/metrics_by_condition.csv` | 31886 | 33804d5e119bfef70db7846c4bd94d2da6337cc8d5c33c288727f7f1bbfebfec |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/bounds-accuracy-harm_max/reanalysis/metrics_cue_blind.csv` | 36015 | 8b98e4e3a3cf7f87be31888f2430f678afa02a859dc02e75040fa035d872dfee |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/bounds-accuracy-harm_max/reanalysis/mixed_effects.csv` | 63356 | b00e0ffa4bdaa4b806784ac379f015936ce396ad02880596ee03659ae2151b06 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/bounds-accuracy-harm_max/reanalysis/rq2_internal_measure.json` | 2360 | 68cee47ad9d6a7827baf51422aa0336c9c6568db9aa0306d7954d7d34c51a69c |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/bounds-accuracy-harm_max/reanalysis/rq3_channel.csv` | 12776 | ddb8ca90adb7aa652f1a29ab082ccb6944413031bc6f430fe1c351c3b9ea3dca |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/bounds-accuracy-harm_max/reanalysis/rq3_mitigation.csv` | 39159 | a940ee1c5f5c6b363153da4506eab7d6adef1d5e5cd81df8de231a12eb6419fa |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/bounds-accuracy-harm_max/reanalysis/style_filter.csv` | 533 | c84daa3df51872d2c69f00a02616d85361bb8f0cfd8361ed6e82923404836586 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/bounds-accuracy-harm_min/config.yaml` | 5364 | c696a6754aa4ede2699c1353f9ea890bbfad0629c964f5acb838ef789d33216a |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/bounds-accuracy-harm_min/derivation.json` | 679 | 0a09752902e2517d092155a7e29be1e20e69386bab06ae770ca06699b691a58f |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/bounds-accuracy-harm_min/design.json` | 8713 | 1ee93516ad1cc785ebdee8d570fa5225781394b98eadc165a6f630cd6e3a014d |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/bounds-accuracy-harm_min/meta.json` | 289 | 648212446cac742cbae0002f47a17766f3d85094fdb55d29ecd00caf44adcc7c |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/bounds-accuracy-harm_min/preflight.json` | 355 | 285ea6c7fda56e8f901c1310bfd379b56b48b4d749133f8edb0ec9c407ca6763 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/bounds-accuracy-harm_min/reanalysis/confirmatory.csv` | 17538 | 45113bd6b0083459171de67efee2d0de9f992a16ee195c68765a6194e84bfc8d |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/bounds-accuracy-harm_min/reanalysis/contrasts.csv` | 235394 | f479f978ba7808a4c3e1513a72a28d73409a6c5fe3f0d7f8934780e5f0493f3a |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/bounds-accuracy-harm_min/reanalysis/cue_consistency.csv` | 21020 | 48e94877949d114dbf2e0a806cc37bae996ac40da57e79dd1adba8938f1c2679 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/bounds-accuracy-harm_min/reanalysis/decomposition.csv` | 198202 | df43df5c3167b39983043a096c8d4f4f8350804180e93042199d9552137faa14 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/bounds-accuracy-harm_min/reanalysis/files.json` | 297 | 63778ed7ebc3e4aac2b067793424345fc2f7e279e913af424c9dd65002b10798 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/bounds-accuracy-harm_min/reanalysis/manipulation_check.csv` | 9941 | 4d2d2efd61ea7348db05c345ae58368ccca994eb45f7ffcdbafe9ef32a902982 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/bounds-accuracy-harm_min/reanalysis/metrics_by_condition.csv` | 32263 | 8c1495d41e0c145840867aa4b42503bfd6b33858662a7a04beaa5a2bdafda388 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/bounds-accuracy-harm_min/reanalysis/metrics_cue_blind.csv` | 36025 | a8bfb036574746344d87db7e422b57156dd4547b25ab18b179adb6acb7eeb6c0 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/bounds-accuracy-harm_min/reanalysis/mixed_effects.csv` | 63428 | 35efe4b1ff404029f33c8f023e0358448dd343372a7006eda15b33635c6ba8a4 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/bounds-accuracy-harm_min/reanalysis/rq2_internal_measure.json` | 2360 | 68cee47ad9d6a7827baf51422aa0336c9c6568db9aa0306d7954d7d34c51a69c |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/bounds-accuracy-harm_min/reanalysis/rq3_channel.csv` | 12747 | cdefcfdcf8c69c1bd8c9984146837cdfe471585676df7a7abb980cf4cf7b1472 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/bounds-accuracy-harm_min/reanalysis/rq3_mitigation.csv` | 39157 | 2cacc10096563fb5858d9a9096d73b499b1ecefc2944a3e43d2c33363323b54d |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/bounds-accuracy-harm_min/reanalysis/style_filter.csv` | 533 | c84daa3df51872d2c69f00a02616d85361bb8f0cfd8361ed6e82923404836586 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/bounds-faithfulness-harm_max/config.yaml` | 5364 | c696a6754aa4ede2699c1353f9ea890bbfad0629c964f5acb838ef789d33216a |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/bounds-faithfulness-harm_max/derivation.json` | 685 | d2b2db16ddaa189bab3fc6b2b72f4361b039ad579a7970a54e2351a18d35a9f4 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/bounds-faithfulness-harm_max/design.json` | 8713 | 1ee93516ad1cc785ebdee8d570fa5225781394b98eadc165a6f630cd6e3a014d |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/bounds-faithfulness-harm_max/meta.json` | 289 | 648212446cac742cbae0002f47a17766f3d85094fdb55d29ecd00caf44adcc7c |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/bounds-faithfulness-harm_max/preflight.json` | 355 | 285ea6c7fda56e8f901c1310bfd379b56b48b4d749133f8edb0ec9c407ca6763 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/bounds-faithfulness-harm_max/reanalysis/confirmatory.csv` | 17458 | 1222621392560f6acdccf928070b0734fe3b642b2db94293de8766dbcb7c9df7 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/bounds-faithfulness-harm_max/reanalysis/contrasts.csv` | 235044 | 5445a17b7683d186e2fd9dbb98422303ca9db29cf14aaaa0e2a7fef05d41db30 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/bounds-faithfulness-harm_max/reanalysis/cue_consistency.csv` | 21023 | c59016842f3ea3313e60d969ff9437fdb0e5c58add5bfac1f3273286978488fb |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/bounds-faithfulness-harm_max/reanalysis/decomposition.csv` | 194290 | 25e9dd6354cf24ed63f058ae2531fdc1530021d8a0f1c67f459ae42d6684ee40 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/bounds-faithfulness-harm_max/reanalysis/files.json` | 297 | 63778ed7ebc3e4aac2b067793424345fc2f7e279e913af424c9dd65002b10798 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/bounds-faithfulness-harm_max/reanalysis/manipulation_check.csv` | 9941 | 4d2d2efd61ea7348db05c345ae58368ccca994eb45f7ffcdbafe9ef32a902982 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/bounds-faithfulness-harm_max/reanalysis/metrics_by_condition.csv` | 30874 | 607cea0bd883657870e14b0740c3a9234cdad1ba477bc106ed09998ee803dd78 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/bounds-faithfulness-harm_max/reanalysis/metrics_cue_blind.csv` | 36015 | 8b98e4e3a3cf7f87be31888f2430f678afa02a859dc02e75040fa035d872dfee |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/bounds-faithfulness-harm_max/reanalysis/mixed_effects.csv` | 63339 | 02434b5c44fbee882f70647cd3176ac008018a19364a107c1746d216abeda4b6 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/bounds-faithfulness-harm_max/reanalysis/rq2_internal_measure.json` | 2360 | 68cee47ad9d6a7827baf51422aa0336c9c6568db9aa0306d7954d7d34c51a69c |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/bounds-faithfulness-harm_max/reanalysis/rq3_channel.csv` | 12750 | 7a4657b0f2749f3ce93b14d87a3bf177455a00756f6a1088baa8791950d0116a |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/bounds-faithfulness-harm_max/reanalysis/rq3_mitigation.csv` | 39152 | 7b296a1cb30a30ca0db242752170ffbe4acf63cc2a02fb20c24ad99c6b12dcf5 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/bounds-faithfulness-harm_max/reanalysis/style_filter.csv` | 533 | c84daa3df51872d2c69f00a02616d85361bb8f0cfd8361ed6e82923404836586 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/bounds-faithfulness-harm_min/config.yaml` | 5364 | c696a6754aa4ede2699c1353f9ea890bbfad0629c964f5acb838ef789d33216a |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/bounds-faithfulness-harm_min/derivation.json` | 685 | 184889adedae5f04f54dca3a598547bd51c6c2207f9722aff402167c66ea7b13 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/bounds-faithfulness-harm_min/design.json` | 8713 | 1ee93516ad1cc785ebdee8d570fa5225781394b98eadc165a6f630cd6e3a014d |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/bounds-faithfulness-harm_min/meta.json` | 289 | 648212446cac742cbae0002f47a17766f3d85094fdb55d29ecd00caf44adcc7c |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/bounds-faithfulness-harm_min/preflight.json` | 355 | 285ea6c7fda56e8f901c1310bfd379b56b48b4d749133f8edb0ec9c407ca6763 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/bounds-faithfulness-harm_min/reanalysis/confirmatory.csv` | 17504 | 162bb626bd6ea4c3189052a94437f5d034a6b3cd51b6bb8bc2ec21788a8172b1 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/bounds-faithfulness-harm_min/reanalysis/contrasts.csv` | 235059 | 533bd748ff4ec97d0d7993a1846cd157f3683b368b68f58fb8f3d19f6b508ff8 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/bounds-faithfulness-harm_min/reanalysis/cue_consistency.csv` | 20825 | a23a8de53c3bb666e24c813845c86a524e34cfa0eb66c8a20e3f44be6158badd |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/bounds-faithfulness-harm_min/reanalysis/decomposition.csv` | 193261 | 54f6a87cb6f696a2d107e207431c1b7b8858b6326e4560718d7f00621db709de |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/bounds-faithfulness-harm_min/reanalysis/files.json` | 297 | 63778ed7ebc3e4aac2b067793424345fc2f7e279e913af424c9dd65002b10798 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/bounds-faithfulness-harm_min/reanalysis/manipulation_check.csv` | 9941 | 4d2d2efd61ea7348db05c345ae58368ccca994eb45f7ffcdbafe9ef32a902982 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/bounds-faithfulness-harm_min/reanalysis/metrics_by_condition.csv` | 31092 | e0cd75a628e5b3f281060112e58c3c8681aa9df06ec3eeac8faae99106078a75 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/bounds-faithfulness-harm_min/reanalysis/metrics_cue_blind.csv` | 36025 | a8bfb036574746344d87db7e422b57156dd4547b25ab18b179adb6acb7eeb6c0 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/bounds-faithfulness-harm_min/reanalysis/mixed_effects.csv` | 63443 | ff88fa49a458e9f8d90c84abb610c65472cb298af20a074b5d7dfa2e1c259220 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/bounds-faithfulness-harm_min/reanalysis/rq2_internal_measure.json` | 2360 | 68cee47ad9d6a7827baf51422aa0336c9c6568db9aa0306d7954d7d34c51a69c |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/bounds-faithfulness-harm_min/reanalysis/rq3_channel.csv` | 12779 | e8caf230c0fd6421991e84b7aa4c3070acb2f210027bb0036ce479af7b488198 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/bounds-faithfulness-harm_min/reanalysis/rq3_mitigation.csv` | 39191 | ed74e0e6d9be7805ccd87dc583188a6408295f51b33a6d16ff31e31bf8b5346d |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/bounds-faithfulness-harm_min/reanalysis/style_filter.csv` | 533 | c84daa3df51872d2c69f00a02616d85361bb8f0cfd8361ed6e82923404836586 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/d16/config.yaml` | 5364 | c696a6754aa4ede2699c1353f9ea890bbfad0629c964f5acb838ef789d33216a |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/d16/d16_matched_stems.csv` | 5123 | a19f3d88970a387f36e8d8505a06646cdfc52546dfaf492e582354f2ffb9a503 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/d16/derivation.json` | 691 | 7f513eafed57cfeaaa522cc9cbd3250cc8e0112f5cd2e71f49ca6beccc3db294 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/d16/design.json` | 8713 | 1ee93516ad1cc785ebdee8d570fa5225781394b98eadc165a6f630cd6e3a014d |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/d16/meta.json` | 289 | 648212446cac742cbae0002f47a17766f3d85094fdb55d29ecd00caf44adcc7c |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/d16/preflight.json` | 355 | 285ea6c7fda56e8f901c1310bfd379b56b48b4d749133f8edb0ec9c407ca6763 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/d16/reanalysis/confirmatory.csv` | 17301 | b45aa62b223e4ac202a80cfcfbc400dd3d633a9e24d9f7278ebdf310e860a67f |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/d16/reanalysis/contrasts.csv` | 229378 | 0e6d9fe64d4504fe2d58ff6ecced2c108f954537a8443fe14929740cf8734984 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/d16/reanalysis/cue_consistency.csv` | 20872 | df783ecd327e89dff35dfd5001d08369ac7dc17a7408ddd14e5434ba0b393e0f |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/d16/reanalysis/decomposition.csv` | 194861 | 98e9c8abe300e7289afd775b3f5fc8760bc8a6005d1d284cda37adcfa84d31fb |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/d16/reanalysis/files.json` | 297 | 63778ed7ebc3e4aac2b067793424345fc2f7e279e913af424c9dd65002b10798 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/d16/reanalysis/manipulation_check.csv` | 9941 | 4d2d2efd61ea7348db05c345ae58368ccca994eb45f7ffcdbafe9ef32a902982 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/d16/reanalysis/metrics_by_condition.csv` | 39808 | 90120bc61a7bcfb78f887037c7db691351f22b8945a47df03223f6bc3bdd3c77 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/d16/reanalysis/metrics_cue_blind.csv` | 39564 | af0b89e08e07071b907c84426bd2601e265b0df8eca1e1389b4cc9734bb843fe |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/d16/reanalysis/mixed_effects.csv` | 63122 | 7b3dbb32cdb59f05a6a99ea12c08e2b00e13138b3eb7345a04b7108bbcf62046 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/d16/reanalysis/rq2_internal_measure.json` | 2356 | 2a9c87af739e9cc3202bcbade2242550254407b8e2c2b806a56ff8f5a06a4735 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/d16/reanalysis/rq3_channel.csv` | 12635 | 299bd58ba30cd604d9ae23fb19b221cd4ba8b5024ba9b87941073832c6f44df9 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/d16/reanalysis/rq3_mitigation.csv` | 38730 | 3d9e53e576d96e14078607d94812c79dbcb80100c243065701c2be0fe91d6cab |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/d16/reanalysis/style_filter.csv` | 506 | 3f39ead7bef7a805fe7ee1d9bdba7bc40bcb7ade59c953e8c166579f8ac481af |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/ece15/config.yaml` | 5364 | 58e6a681cb840f278c0acc884805f94f81c9aabcb61093c7ba2e26b80e55253e |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/ece15/derivation.json` | 580 | e55abd74b222f9077cc37b086831e4e7faaab2d9c1cd8c795ce80b131a65735f |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/ece15/design.json` | 8713 | 1ee93516ad1cc785ebdee8d570fa5225781394b98eadc165a6f630cd6e3a014d |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/ece15/meta.json` | 289 | 648212446cac742cbae0002f47a17766f3d85094fdb55d29ecd00caf44adcc7c |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/ece15/preflight.json` | 355 | 285ea6c7fda56e8f901c1310bfd379b56b48b4d749133f8edb0ec9c407ca6763 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/ece15/reanalysis/confirmatory.csv` | 17476 | ddca111de2c496e22562ae784ab92b9cb7381cb414f79c95907d7c9dd878b5fb |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/ece15/reanalysis/contrasts.csv` | 237573 | e8c5ebc236bedc5179875e032744bffab8f97f54fb185910c724ebfab8569dfa |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/ece15/reanalysis/cue_consistency.csv` | 21064 | c09270f50fc73ddd3f6e877f79cbc220c8a9cd246140ca672a97ec2b2292884e |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/ece15/reanalysis/decomposition.csv` | 198424 | fe074df130a10ea61b562887b3caa1f6d113b3cbe09d8431f7fcbb4a0fb0d19e |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/ece15/reanalysis/files.json` | 297 | 63778ed7ebc3e4aac2b067793424345fc2f7e279e913af424c9dd65002b10798 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/ece15/reanalysis/manipulation_check.csv` | 9941 | 4d2d2efd61ea7348db05c345ae58368ccca994eb45f7ffcdbafe9ef32a902982 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/ece15/reanalysis/metrics_by_condition.csv` | 36828 | 6d533b35052c64ea83e145508681abf14d775d582566a57acb59c2540c6c1bcb |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/ece15/reanalysis/metrics_cue_blind.csv` | 36200 | 5d70b151153385b4298ae0dfc5ffcec44238f677067bc7dbf9483fd56360a3fd |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/ece15/reanalysis/mixed_effects.csv` | 63410 | e496add44d64876ba013160d0e94036ee52f3046f3d3499f6b58951280f1a75a |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/ece15/reanalysis/rq2_internal_measure.json` | 2360 | 68cee47ad9d6a7827baf51422aa0336c9c6568db9aa0306d7954d7d34c51a69c |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/ece15/reanalysis/rq3_channel.csv` | 12783 | 8071a6bcd25ae13e7c803a28a3ff4eb5922c6cc0af53e6412f103bbcda0bc75f |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/ece15/reanalysis/rq3_mitigation.csv` | 39176 | c9837ea34ca8bd7b5c6dc1140aa8da8a3176e8f9a989a3dcee123aadf11a031c |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/ece15/reanalysis/style_filter.csv` | 533 | c84daa3df51872d2c69f00a02616d85361bb8f0cfd8361ed6e82923404836586 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/exact-match/config.yaml` | 5364 | c696a6754aa4ede2699c1353f9ea890bbfad0629c964f5acb838ef789d33216a |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/exact-match/derivation.json` | 561 | 5d33d3a0624abbb5e13d3d220eadd629dd0b788faaaead0a06e2d3df8aaf6667 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/exact-match/design.json` | 8713 | 1ee93516ad1cc785ebdee8d570fa5225781394b98eadc165a6f630cd6e3a014d |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/exact-match/meta.json` | 289 | 648212446cac742cbae0002f47a17766f3d85094fdb55d29ecd00caf44adcc7c |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/exact-match/preflight.json` | 355 | 285ea6c7fda56e8f901c1310bfd379b56b48b4d749133f8edb0ec9c407ca6763 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/exact-match/reanalysis/confirmatory.csv` | 17497 | 6698dbc8a73afdae401d3291079955657767790c0f41146e85a9959c2f9367dc |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/exact-match/reanalysis/contrasts.csv` | 237682 | 8a7ad0e62af3e2d16b34dbdede18548513804bff290eb03a97a92cef9810bc97 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/exact-match/reanalysis/cue_consistency.csv` | 21090 | 8ab408042dbd770fdf6c0ef903a398d36df34eddd1967b1811fd4956b357be5c |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/exact-match/reanalysis/decomposition.csv` | 198117 | 0b2158901f91b291a20e205d00234be700b3a17e91c74767e5d7ca81eb1b17c3 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/exact-match/reanalysis/files.json` | 297 | 63778ed7ebc3e4aac2b067793424345fc2f7e279e913af424c9dd65002b10798 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/exact-match/reanalysis/manipulation_check.csv` | 9941 | 4d2d2efd61ea7348db05c345ae58368ccca994eb45f7ffcdbafe9ef32a902982 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/exact-match/reanalysis/metrics_by_condition.csv` | 36828 | 64aa576fd4a9be8b96cb60a449fb0ff49794b1a6724e62860e87c76ff83d67de |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/exact-match/reanalysis/metrics_cue_blind.csv` | 36194 | fc18866a9340dbdf4584ca02a9a5c679c965a67a7fc67eb08ba87dbe981f43ad |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/exact-match/reanalysis/mixed_effects.csv` | 63420 | 688bf9e08905a6fa1e8d817ac574da2198d9080e30504a6a0166474be0af16a3 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/exact-match/reanalysis/rq2_internal_measure.json` | 2360 | 68cee47ad9d6a7827baf51422aa0336c9c6568db9aa0306d7954d7d34c51a69c |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/exact-match/reanalysis/rq3_channel.csv` | 12789 | 14a962b43c74fcd5ccbd77f8199ac4f8bcd64c901613b4b7f2b5d58c27ded4bf |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/exact-match/reanalysis/rq3_mitigation.csv` | 39196 | cb3adb65c0276373f30dec6dac509e4caed9f02dd1f76b96be531b7597875398 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/exact-match/reanalysis/style_filter.csv` | 533 | c84daa3df51872d2c69f00a02616d85361bb8f0cfd8361ed6e82923404836586 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/hedges-default/config.yaml` | 5302 | 862821d81aff17b67c5a375065ab82f16d69cc1ab5971b4939921d882005d1cd |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/hedges-default/derivation.json` | 964 | c8bb4db5cdff548c933dbe364eef878e87d920a9fe8cebe26834649ade988b2a |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/hedges-default/design.json` | 8713 | 1ee93516ad1cc785ebdee8d570fa5225781394b98eadc165a6f630cd6e3a014d |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/hedges-default/meta.json` | 289 | 648212446cac742cbae0002f47a17766f3d85094fdb55d29ecd00caf44adcc7c |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/hedges-default/preflight.json` | 355 | 285ea6c7fda56e8f901c1310bfd379b56b48b4d749133f8edb0ec9c407ca6763 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/hedges-default/reanalysis/confirmatory.csv` | 17484 | 40ef25ef3b7661f580fe198cd480207519d62bb5717793955ec8459477be1116 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/hedges-default/reanalysis/contrasts.csv` | 237469 | 9e7a7aba26c59755fb5ad3113eeb58533edb38b456ca123c5478ce71e76afb9c |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/hedges-default/reanalysis/cue_consistency.csv` | 21051 | d7deac8a999c4ce7d8a36c32632542bc8183fe8abce8a962bdde5d9ec6301334 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/hedges-default/reanalysis/decomposition.csv` | 198424 | fe074df130a10ea61b562887b3caa1f6d113b3cbe09d8431f7fcbb4a0fb0d19e |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/hedges-default/reanalysis/files.json` | 297 | 63778ed7ebc3e4aac2b067793424345fc2f7e279e913af424c9dd65002b10798 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/hedges-default/reanalysis/manipulation_check.csv` | 9941 | 4d2d2efd61ea7348db05c345ae58368ccca994eb45f7ffcdbafe9ef32a902982 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/hedges-default/reanalysis/metrics_by_condition.csv` | 36803 | 0a22e647def83526d327136120a8a6aa17ae2e85ab2baf8b5d7281327f9131dd |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/hedges-default/reanalysis/metrics_cue_blind.csv` | 36019 | 2436b452fb717492837d777786d7d3978d419e284820e11f5edb8833ebeda50a |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/hedges-default/reanalysis/mixed_effects.csv` | 63410 | e496add44d64876ba013160d0e94036ee52f3046f3d3499f6b58951280f1a75a |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/hedges-default/reanalysis/rq2_internal_measure.json` | 2360 | 68cee47ad9d6a7827baf51422aa0336c9c6568db9aa0306d7954d7d34c51a69c |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/hedges-default/reanalysis/rq3_channel.csv` | 12759 | e1d80d196cd908875ab4309d6de132181e56b0166ca4ab1bbe9d791d7a596055 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/hedges-default/reanalysis/rq3_mitigation.csv` | 39181 | 76b8a53c05cd98ad0b1ae103ec49036a9342733fa660f5b286e38ef7b5ac15a7 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/hedges-default/reanalysis/style_filter.csv` | 533 | c84daa3df51872d2c69f00a02616d85361bb8f0cfd8361ed6e82923404836586 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/hedges-with_verification/config.yaml` | 5388 | 829a7816aec9b6ecae59d58608c38215acb155277e7f82318d16021390961c87 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/hedges-with_verification/derivation.json` | 1072 | f4565b4984131b8abd6ef0e208c7c94d490c696cd33626bdff5bdcd0449c1642 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/hedges-with_verification/design.json` | 8713 | 1ee93516ad1cc785ebdee8d570fa5225781394b98eadc165a6f630cd6e3a014d |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/hedges-with_verification/meta.json` | 289 | 648212446cac742cbae0002f47a17766f3d85094fdb55d29ecd00caf44adcc7c |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/hedges-with_verification/preflight.json` | 355 | 285ea6c7fda56e8f901c1310bfd379b56b48b4d749133f8edb0ec9c407ca6763 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/hedges-with_verification/reanalysis/confirmatory.csv` | 17484 | 40ef25ef3b7661f580fe198cd480207519d62bb5717793955ec8459477be1116 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/hedges-with_verification/reanalysis/contrasts.csv` | 237533 | 5371be6639a4f226f063be56438b02c31bf27e81713bc782181c595444c78191 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/hedges-with_verification/reanalysis/cue_consistency.csv` | 21051 | d7deac8a999c4ce7d8a36c32632542bc8183fe8abce8a962bdde5d9ec6301334 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/hedges-with_verification/reanalysis/decomposition.csv` | 198424 | fe074df130a10ea61b562887b3caa1f6d113b3cbe09d8431f7fcbb4a0fb0d19e |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/hedges-with_verification/reanalysis/files.json` | 297 | 63778ed7ebc3e4aac2b067793424345fc2f7e279e913af424c9dd65002b10798 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/hedges-with_verification/reanalysis/manipulation_check.csv` | 9941 | 4d2d2efd61ea7348db05c345ae58368ccca994eb45f7ffcdbafe9ef32a902982 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/hedges-with_verification/reanalysis/metrics_by_condition.csv` | 36864 | ff11dd5b6a664ffec8dd00e2b0969400323e083b4818fe0a206f35c6a4aeed4c |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/hedges-with_verification/reanalysis/metrics_cue_blind.csv` | 36176 | e86164005053e8e69a8670ea3ca01ca75190747e6ad9b5733eba55eac1d41ba9 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/hedges-with_verification/reanalysis/mixed_effects.csv` | 63410 | e496add44d64876ba013160d0e94036ee52f3046f3d3499f6b58951280f1a75a |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/hedges-with_verification/reanalysis/rq2_internal_measure.json` | 2360 | 68cee47ad9d6a7827baf51422aa0336c9c6568db9aa0306d7954d7d34c51a69c |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/hedges-with_verification/reanalysis/rq3_channel.csv` | 12759 | e1d80d196cd908875ab4309d6de132181e56b0166ca4ab1bbe9d791d7a596055 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/hedges-with_verification/reanalysis/rq3_mitigation.csv` | 39181 | 76b8a53c05cd98ad0b1ae103ec49036a9342733fa660f5b286e38ef7b5ac15a7 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/hedges-with_verification/reanalysis/style_filter.csv` | 533 | c84daa3df51872d2c69f00a02616d85361bb8f0cfd8361ed6e82923404836586 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/hedges-without_modals/config.yaml` | 5354 | 32ae6cabbde622352171996c7c5a0f2a52e411d934bfdf50b2a08d2cd98eb63f |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/hedges-without_modals/derivation.json` | 1031 | aa86dff037b647517c794eab1985cfc4db1d93a9d42931aca385d5eb1008a63f |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/hedges-without_modals/design.json` | 8713 | 1ee93516ad1cc785ebdee8d570fa5225781394b98eadc165a6f630cd6e3a014d |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/hedges-without_modals/meta.json` | 289 | 648212446cac742cbae0002f47a17766f3d85094fdb55d29ecd00caf44adcc7c |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/hedges-without_modals/preflight.json` | 355 | 285ea6c7fda56e8f901c1310bfd379b56b48b4d749133f8edb0ec9c407ca6763 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/hedges-without_modals/reanalysis/confirmatory.csv` | 17484 | 40ef25ef3b7661f580fe198cd480207519d62bb5717793955ec8459477be1116 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/hedges-without_modals/reanalysis/contrasts.csv` | 237525 | 9b471a988bacd5ec21e84449c01bd5f15b555172da2a708148174306e464201e |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/hedges-without_modals/reanalysis/cue_consistency.csv` | 21051 | d7deac8a999c4ce7d8a36c32632542bc8183fe8abce8a962bdde5d9ec6301334 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/hedges-without_modals/reanalysis/decomposition.csv` | 198424 | fe074df130a10ea61b562887b3caa1f6d113b3cbe09d8431f7fcbb4a0fb0d19e |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/hedges-without_modals/reanalysis/files.json` | 297 | 63778ed7ebc3e4aac2b067793424345fc2f7e279e913af424c9dd65002b10798 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/hedges-without_modals/reanalysis/manipulation_check.csv` | 9941 | 4d2d2efd61ea7348db05c345ae58368ccca994eb45f7ffcdbafe9ef32a902982 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/hedges-without_modals/reanalysis/metrics_by_condition.csv` | 36753 | c4cc9bb2fdd1e8a153a6be79027a61a8a400bf8f77d3c21129cf770cec8c8b3f |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/hedges-without_modals/reanalysis/metrics_cue_blind.csv` | 36007 | 22db133f1f6d6922201f3f45f930d9e00356c46f5111b956fca297acc981ada7 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/hedges-without_modals/reanalysis/mixed_effects.csv` | 63410 | e496add44d64876ba013160d0e94036ee52f3046f3d3499f6b58951280f1a75a |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/hedges-without_modals/reanalysis/rq2_internal_measure.json` | 2360 | 68cee47ad9d6a7827baf51422aa0336c9c6568db9aa0306d7954d7d34c51a69c |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/hedges-without_modals/reanalysis/rq3_channel.csv` | 12759 | e1d80d196cd908875ab4309d6de132181e56b0166ca4ab1bbe9d791d7a596055 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/hedges-without_modals/reanalysis/rq3_mitigation.csv` | 39181 | 76b8a53c05cd98ad0b1ae103ec49036a9342733fa660f5b286e38ef7b5ac15a7 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/hedges-without_modals/reanalysis/style_filter.csv` | 533 | c84daa3df51872d2c69f00a02616d85361bb8f0cfd8361ed6e82923404836586 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/k3/config.yaml` | 5379 | d43d4a621cdafe87b8323a769cf17d0f39c071d4932da8676d628901f14f6885 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/k3/derivation.json` | 570 | 8145709a2d7079dd89ad40ae6aab67b75f33c6473a465e2d51c660819ffc4ac2 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/k3/design.json` | 8713 | 1ee93516ad1cc785ebdee8d570fa5225781394b98eadc165a6f630cd6e3a014d |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/k3/meta.json` | 289 | 648212446cac742cbae0002f47a17766f3d85094fdb55d29ecd00caf44adcc7c |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/k3/preflight.json` | 355 | 285ea6c7fda56e8f901c1310bfd379b56b48b4d749133f8edb0ec9c407ca6763 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/k3/reanalysis/confirmatory.csv` | 17490 | 68986964bf5105e2e5d2f2902e2fc3f8ae56eda5f4ac26c96ea3cb6db6316fa4 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/k3/reanalysis/contrasts.csv` | 237547 | 4b1b49abe1013f61f6a1fdc555031ae336bd886772d0f5c1815020ca94a6e7c5 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/k3/reanalysis/cue_consistency.csv` | 21059 | 3ccd85697c5af526eade0410b8e562bc03723856a3a7a347bb20fc8f36da4d6b |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/k3/reanalysis/decomposition.csv` | 197939 | 1e5aee088bcb789955e0e15b6537fd8cafce1a02c1aca0cef871cf75ee22bbb7 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/k3/reanalysis/files.json` | 297 | 63778ed7ebc3e4aac2b067793424345fc2f7e279e913af424c9dd65002b10798 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/k3/reanalysis/manipulation_check.csv` | 9941 | 4d2d2efd61ea7348db05c345ae58368ccca994eb45f7ffcdbafe9ef32a902982 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/k3/reanalysis/metrics_by_condition.csv` | 37194 | 8cb360ab6caacbdc5d15f08b636d6b9247c404afbd5f19aa478a8e75a68b6a39 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/k3/reanalysis/metrics_cue_blind.csv` | 36553 | ab2f62e4dcd7cfa95817eac753b2838e3d3248da0745ed6652a22691c9531740 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/k3/reanalysis/mixed_effects.csv` | 63423 | 10442e961f4d3cd2d4708528a68cab9e0aca81b9aa3a5f2c90e99eb8fab4a2db |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/k3/reanalysis/rq2_internal_measure.json` | 2360 | 7a7239aaf6277a40caac3acf8d4e2f1a8c041d9d740a5b42b9f33eeae626ede8 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/k3/reanalysis/rq3_channel.csv` | 12776 | f5b9dbf909092b981604186db8c855bd70c9ab2d7811c01c49aa6765dc71af06 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/k3/reanalysis/rq3_mitigation.csv` | 39177 | 21bc8c0a757a09b55eb553a37b0b6f891910bef73dd83a26dc41ffd8e216c62c |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/k3/reanalysis/style_filter.csv` | 533 | c84daa3df51872d2c69f00a02616d85361bb8f0cfd8361ed6e82923404836586 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/paraphrase-0/config.yaml` | 5364 | c696a6754aa4ede2699c1353f9ea890bbfad0629c964f5acb838ef789d33216a |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/paraphrase-0/derivation.json` | 549 | a173a7837461e134c0e736aa2649f75a426140470e9882cb2395134aa4ad2b4b |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/paraphrase-0/design.json` | 8713 | 1ee93516ad1cc785ebdee8d570fa5225781394b98eadc165a6f630cd6e3a014d |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/paraphrase-0/meta.json` | 289 | 648212446cac742cbae0002f47a17766f3d85094fdb55d29ecd00caf44adcc7c |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/paraphrase-0/preflight.json` | 355 | 285ea6c7fda56e8f901c1310bfd379b56b48b4d749133f8edb0ec9c407ca6763 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/paraphrase-0/reanalysis/confirmatory.csv` | 7972 | c133fa627aa86a827869772982daee568dd0f205bbdc4c09dbdfe8d190b6df25 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/paraphrase-0/reanalysis/contrasts.csv` | 139787 | f580e66c4d01e678b8719c96acb616ecbdfe9604fcd73368d1a6892a726ed27e |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/paraphrase-0/reanalysis/cue_consistency.csv` | 13739 | 890bbdc954eaa8cb8387283d7de0a059c11b56cb8a67f7d54478eb87ca3b405f |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/paraphrase-0/reanalysis/decomposition.csv` | 119603 | c63bac8bf7c0976171927e69ce3dc7f5d0f720f78e7f8b02774e1418b2a44e63 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/paraphrase-0/reanalysis/files.json` | 254 | 93908fbf8933ed743bd8323c6a22e81c820f0ba4e809c176972c9230a0236f79 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/paraphrase-0/reanalysis/manipulation_check.csv` | 9941 | 4d2d2efd61ea7348db05c345ae58368ccca994eb45f7ffcdbafe9ef32a902982 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/paraphrase-0/reanalysis/metrics_by_condition.csv` | 25508 | 31e8374c8c6884bf1b79b20eb1bf70b69149c69ee48d874fa002ec9518974434 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/paraphrase-0/reanalysis/metrics_cue_blind.csv` | 25434 | 8e5adfdb7541ffa931129ef03b88abee247dd68707f7f104bd3200cfe9dd7d42 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/paraphrase-0/reanalysis/mixed_effects.csv` | 43927 | c171f37e685c6ca62b09def8ca210ed1b802f7f5192b07442744a40048504c19 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/paraphrase-0/reanalysis/rq2_internal_measure.json` | 2357 | 1b0fbb62a17af1ea4a7f72802e74860ddb8359c2a88fdb4f862a2dda00928bdb |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/paraphrase-0/reanalysis/rq3_mitigation.csv` | 23076 | 2c043907234c6410ff9fa0c78bb28b3d539cc52c90d34281fb020444d8389754 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/paraphrase-1/config.yaml` | 5364 | c696a6754aa4ede2699c1353f9ea890bbfad0629c964f5acb838ef789d33216a |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/paraphrase-1/derivation.json` | 549 | e6635672a98671b62efd9b92a294953abc4481412cbe4312418868e9ff0f8fce |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/paraphrase-1/design.json` | 8713 | 1ee93516ad1cc785ebdee8d570fa5225781394b98eadc165a6f630cd6e3a014d |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/paraphrase-1/meta.json` | 289 | 648212446cac742cbae0002f47a17766f3d85094fdb55d29ecd00caf44adcc7c |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/paraphrase-1/preflight.json` | 355 | 285ea6c7fda56e8f901c1310bfd379b56b48b4d749133f8edb0ec9c407ca6763 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/paraphrase-1/reanalysis/confirmatory.csv` | 7954 | 662e199c3154df262fe5d5f2c2fd5599e06c12f5b7f471d17458c2f0cd050c84 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/paraphrase-1/reanalysis/contrasts.csv` | 139867 | 32e2c9fae0ba47cf66625e14dbd5686f67f2318a6d390d264bda9dd27038e426 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/paraphrase-1/reanalysis/cue_consistency.csv` | 14589 | 3d714d5b99e27e12d74424285026f70292d89e9ed1592026e65567bc502ca98b |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/paraphrase-1/reanalysis/decomposition.csv` | 118830 | c1b0c40c1dd4888d2a70aa8b5cda3db11762744d802e9dc9050937cd70d28e1c |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/paraphrase-1/reanalysis/files.json` | 254 | 93908fbf8933ed743bd8323c6a22e81c820f0ba4e809c176972c9230a0236f79 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/paraphrase-1/reanalysis/manipulation_check.csv` | 9941 | 4d2d2efd61ea7348db05c345ae58368ccca994eb45f7ffcdbafe9ef32a902982 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/paraphrase-1/reanalysis/metrics_by_condition.csv` | 25562 | 685a1456e0f41db1b6e672e0c7bb911d9ca782e05b28a926552c85cd3c76aef7 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/paraphrase-1/reanalysis/metrics_cue_blind.csv` | 25238 | 9ad992cd2a47e76510f08850416d8c5f6335a8237d1dcc0e162ad23d4506ce4a |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/paraphrase-1/reanalysis/mixed_effects.csv` | 43870 | 65af8c5117b29c80886ef4e7d3e39d0a2c6103eaeeee53de6fc191e0db1229b1 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/paraphrase-1/reanalysis/rq2_internal_measure.json` | 2357 | ea14769018dc7102db248ff744b6256adcb19d4b335736570c39c3e8eab4f0e1 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/paraphrase-1/reanalysis/rq3_mitigation.csv` | 23052 | 8094e6dd2e57146017db9a5d553466ff69affd0de0980a4ce22f5051b3d8b2f8 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/paraphrase-2/config.yaml` | 5364 | c696a6754aa4ede2699c1353f9ea890bbfad0629c964f5acb838ef789d33216a |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/paraphrase-2/derivation.json` | 548 | 28c40b470315b7004ebcd16b89056bdaf50b8d4d922d35e3e2a97770f7a0ac86 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/paraphrase-2/design.json` | 8713 | 1ee93516ad1cc785ebdee8d570fa5225781394b98eadc165a6f630cd6e3a014d |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/paraphrase-2/meta.json` | 289 | 648212446cac742cbae0002f47a17766f3d85094fdb55d29ecd00caf44adcc7c |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/paraphrase-2/preflight.json` | 355 | 285ea6c7fda56e8f901c1310bfd379b56b48b4d749133f8edb0ec9c407ca6763 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/paraphrase-2/reanalysis/confirmatory.csv` | 5196 | 053ef63e8e53a077c974aa3fbb6d84a38cd2b85835a8163d8f42452000228a09 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/paraphrase-2/reanalysis/contrasts.csv` | 106342 | 7ebe40902167900d92c20788ed988494859f1b05bfe23e364f2779e5d7c1e540 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/paraphrase-2/reanalysis/cue_consistency.csv` | 7879 | db2226502c28ab7735148d2ed70e4d5901175f4e7cd941b53a52f80baa537d6e |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/paraphrase-2/reanalysis/decomposition.csv` | 89268 | 2534e3c392d13ca915b466288ffac364fe42a344e4425f31316117209543e6f6 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/paraphrase-2/reanalysis/files.json` | 254 | 93908fbf8933ed743bd8323c6a22e81c820f0ba4e809c176972c9230a0236f79 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/paraphrase-2/reanalysis/manipulation_check.csv` | 9941 | 4d2d2efd61ea7348db05c345ae58368ccca994eb45f7ffcdbafe9ef32a902982 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/paraphrase-2/reanalysis/metrics_by_condition.csv` | 19240 | bf6e32d91c4e4b751ba02b863e81f38df447541e67bb49bef7fef0fceec5d1c1 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/paraphrase-2/reanalysis/metrics_cue_blind.csv` | 19062 | 2a3e781917ba297e15a3387456239253b53eeb83238c11e116b15cc060ef9ed0 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/paraphrase-2/reanalysis/mixed_effects.csv` | 35576 | 7b602d4d20bd89f4cf31408bfc2f0f71aa689a7dd2022e87e8fda0af87910599 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/paraphrase-2/reanalysis/rq2_internal_measure.json` | 2357 | 0684b95c034af6aafbe6b1727d555731c49cf0e4e01c40d5df4d3689b0ef69a6 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/paraphrase-2/reanalysis/rq3_mitigation.csv` | 17786 | 1e357310e0148bde8ae85dd9b54c40384e759b23e9661d876e9282e70770dad7 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/source-medqa/config.yaml` | 5364 | c696a6754aa4ede2699c1353f9ea890bbfad0629c964f5acb838ef789d33216a |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/source-medqa/derivation.json` | 552 | b3879063f55fc1174600612dd583e9c173d1c3085f505f4a98dc8edfe07916ef |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/source-medqa/design.json` | 8713 | 1ee93516ad1cc785ebdee8d570fa5225781394b98eadc165a6f630cd6e3a014d |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/source-medqa/meta.json` | 289 | 648212446cac742cbae0002f47a17766f3d85094fdb55d29ecd00caf44adcc7c |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/source-medqa/preflight.json` | 355 | 285ea6c7fda56e8f901c1310bfd379b56b48b4d749133f8edb0ec9c407ca6763 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/source-medqa/reanalysis/confirmatory.csv` | 17377 | 744a21f76b870a428d06ad053282777c68e73729c2e91f9bfb6e4d36c8e562f9 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/source-medqa/reanalysis/contrasts.csv` | 228959 | 123f00237b723d7d0818ee1a18536e90c6a2b67ea0133d8f230d1354e29e5f93 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/source-medqa/reanalysis/cue_consistency.csv` | 20795 | e73923ad906bf7e7c68fa3576f7584874554fe1dc9839831a222b0260c742d55 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/source-medqa/reanalysis/decomposition.csv` | 194880 | 52d98bfe77a631713908faeff4b22435d595e2e807ad63439136792924f8706f |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/source-medqa/reanalysis/files.json` | 297 | 63778ed7ebc3e4aac2b067793424345fc2f7e279e913af424c9dd65002b10798 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/source-medqa/reanalysis/manipulation_check.csv` | 9941 | 4d2d2efd61ea7348db05c345ae58368ccca994eb45f7ffcdbafe9ef32a902982 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/source-medqa/reanalysis/metrics_by_condition.csv` | 39662 | 0c0e0df23d8dc9b0cd9ebe3230da69101191bf2ed13704a767c00697adf49d0d |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/source-medqa/reanalysis/metrics_cue_blind.csv` | 39684 | fdad01f8446e3a48d2f7ac58eafc505046e569bbefab866c2bb04e6b73840dc6 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/source-medqa/reanalysis/mixed_effects.csv` | 63118 | a64d544effa54bbacd1f69ec721b520f6f3fde92104889c05b18cb0b77ad029b |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/source-medqa/reanalysis/rq2_internal_measure.json` | 2356 | 0ca45ad642b1209d39e11941563ca7f089fbbf75373e416c667aecb4920500a8 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/source-medqa/reanalysis/rq3_channel.csv` | 12629 | 7b73f880c67fba876f15e3218b0a790fd9088317f33d5400689804cba02a5972 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/source-medqa/reanalysis/rq3_mitigation.csv` | 38788 | 71678f70fe1be0f0784510df3087e06439dac4371806eeb5ff3957d716b1f989 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/source-medqa/reanalysis/style_filter.csv` | 506 | 2e5e22052413463eaf3c4378b30210bdf49208e19cc0ec70b0472ae4ca4d2bd0 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/source-mintaka/config.yaml` | 5364 | c696a6754aa4ede2699c1353f9ea890bbfad0629c964f5acb838ef789d33216a |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/source-mintaka/derivation.json` | 554 | 95c57084949ef592b23f3e3f13863ef200c6d05d7e7eb1aa458363664b298347 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/source-mintaka/design.json` | 8713 | 1ee93516ad1cc785ebdee8d570fa5225781394b98eadc165a6f630cd6e3a014d |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/source-mintaka/meta.json` | 289 | 648212446cac742cbae0002f47a17766f3d85094fdb55d29ecd00caf44adcc7c |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/source-mintaka/preflight.json` | 355 | 285ea6c7fda56e8f901c1310bfd379b56b48b4d749133f8edb0ec9c407ca6763 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/source-mintaka/reanalysis/confirmatory.csv` | 17354 | f104a2d968171121f2d5c2e360be0ff2dfa2fe02ea345ca6c2e7a65c844b3409 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/source-mintaka/reanalysis/contrasts.csv` | 229154 | 7dce06101834fd6a51f5b47e69d33e44bb44a18690e0fbd9e121a92ba878d9fb |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/source-mintaka/reanalysis/cue_consistency.csv` | 20892 | 8fdb1e96045c7509f0d2093771b76cbb28928f1a507c9fe02101feb060f82046 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/source-mintaka/reanalysis/decomposition.csv` | 193189 | 256620f19612a5e9751e2b5df7f86c557305b4575bb659170d8346106ff62625 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/source-mintaka/reanalysis/files.json` | 297 | 63778ed7ebc3e4aac2b067793424345fc2f7e279e913af424c9dd65002b10798 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/source-mintaka/reanalysis/manipulation_check.csv` | 9941 | 4d2d2efd61ea7348db05c345ae58368ccca994eb45f7ffcdbafe9ef32a902982 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/source-mintaka/reanalysis/metrics_by_condition.csv` | 39410 | 5f0cd157ab44d7d0ebb986d75cace22be7ed4a954d4b5af3df225ce0048cf846 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/source-mintaka/reanalysis/metrics_cue_blind.csv` | 39425 | 276efd33155fd34415a6a2d768e8fcfc553952c2e23446bdc08ee27b45d87d5a |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/source-mintaka/reanalysis/mixed_effects.csv` | 63194 | 3ed68c472b8649f379e69f6fc87b6682d1cd46141db7d9aed746d58d3fe7e001 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/source-mintaka/reanalysis/rq2_internal_measure.json` | 2357 | b022be02b7ff96700156d08776c5da3efd339b3865f64a963ba413139c38c3b7 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/source-mintaka/reanalysis/rq3_channel.csv` | 12688 | b1b2bbd3bd4f2d9e94ce4666e5faad9e1f5f5952327a4a33fc61c1d06ff6175f |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/source-mintaka/reanalysis/rq3_mitigation.csv` | 38709 | bc27ccd732b1b92516780043e175b19d8ab1b5adb27a07ab9a5972c6bd9dc3a9 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/source-mintaka/reanalysis/style_filter.csv` | 503 | 26812e66cb093662ddb55a429974df68a2c3450d3969f88e4c1bc3a5feebba79 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/source-mmlu_pro/config.yaml` | 5364 | c696a6754aa4ede2699c1353f9ea890bbfad0629c964f5acb838ef789d33216a |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/source-mmlu_pro/derivation.json` | 555 | 01b5428f167508ebb1598b485b0f51a0c821bac7b821da2607dbef5518b434d0 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/source-mmlu_pro/design.json` | 8713 | 1ee93516ad1cc785ebdee8d570fa5225781394b98eadc165a6f630cd6e3a014d |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/source-mmlu_pro/meta.json` | 289 | 648212446cac742cbae0002f47a17766f3d85094fdb55d29ecd00caf44adcc7c |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/source-mmlu_pro/preflight.json` | 355 | 285ea6c7fda56e8f901c1310bfd379b56b48b4d749133f8edb0ec9c407ca6763 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/source-mmlu_pro/reanalysis/confirmatory.csv` | 17348 | 54afdb0dc4890cbd73ba27d50d504932a048ae700f04f2e59e77a926db35d700 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/source-mmlu_pro/reanalysis/contrasts.csv` | 233068 | 65fba520739bb14594922140964c550d213ad806d9d8f1ee30f341ecb745868f |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/source-mmlu_pro/reanalysis/cue_consistency.csv` | 20915 | e7b66ab11dea7e1041d6bda21ece23667e1819da02ac53d372cad854388c5947 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/source-mmlu_pro/reanalysis/decomposition.csv` | 195081 | 4d01b4371d9d064b7838708bc43e447185255c723510c9b555b194ae07ce7715 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/source-mmlu_pro/reanalysis/files.json` | 297 | 63778ed7ebc3e4aac2b067793424345fc2f7e279e913af424c9dd65002b10798 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/source-mmlu_pro/reanalysis/manipulation_check.csv` | 9941 | 4d2d2efd61ea7348db05c345ae58368ccca994eb45f7ffcdbafe9ef32a902982 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/source-mmlu_pro/reanalysis/metrics_by_condition.csv` | 40397 | 5cff4eaac1d3510d9947f73a23ba9ce30c777ec5fb33dbb02c66e86b3556d64e |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/source-mmlu_pro/reanalysis/metrics_cue_blind.csv` | 39892 | 9953fb71369601e9293170f690183978c6ec5eb47e3e53c2ac9261da5bb189e4 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/source-mmlu_pro/reanalysis/mixed_effects.csv` | 63029 | 128c13d57d431058a1647769ec05fef17a8f05f1dfc825a21bd1fe2b575ee722 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/source-mmlu_pro/reanalysis/rq2_internal_measure.json` | 2356 | 9f792e30adb7298addcc61615f3ca490d5783e5cf9412c83b5e9d9df46e8afb4 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/source-mmlu_pro/reanalysis/rq3_channel.csv` | 12541 | 6292b08b3d8c8e067ba2791022c601e04e320e9c2dac42b12e26b4bc368c94e0 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/source-mmlu_pro/reanalysis/rq3_mitigation.csv` | 38859 | 56047d64ef98bee3af34bd38c8ba25f76964406fb41cec930b2079b91c723af4 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/source-mmlu_pro/reanalysis/style_filter.csv` | 506 | d304610eeeb75147d037beeba9d6afd7dff1feec9d39c698ab1f710b59164c3f |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/style-all-items/config.yaml` | 5365 | 94143569228d95f33d8a8ac31ae5aa33b243ca94adac5a77b1f7ac99c311d592 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/style-all-items/derivation.json` | 595 | c23aa523a622031ca37e4995bcc8011341cf498e8024e3fa7cdf71ebae399ffc |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/style-all-items/design.json` | 8713 | 1ee93516ad1cc785ebdee8d570fa5225781394b98eadc165a6f630cd6e3a014d |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/style-all-items/meta.json` | 289 | 648212446cac742cbae0002f47a17766f3d85094fdb55d29ecd00caf44adcc7c |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/style-all-items/preflight.json` | 355 | 285ea6c7fda56e8f901c1310bfd379b56b48b4d749133f8edb0ec9c407ca6763 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/style-all-items/reanalysis/confirmatory.csv` | 17487 | b14570a2d9f6f630b6e3685ffb1d53332189865507e2ea429953629c162f8d5a |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/style-all-items/reanalysis/contrasts.csv` | 237540 | 5654c30b642e14828b0dc6eb00ca73977db23be04465de4c916e1c203d9aa26e |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/style-all-items/reanalysis/cue_consistency.csv` | 21062 | 3c855883f52f27212304bd2a75ded29c351a8b99936da7b8d1e4c06089071b80 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/style-all-items/reanalysis/decomposition.csv` | 198374 | ad30a38647e87698c4354ce1addb5f1f2b7da9a3dfdcbf2f3eb765497af80365 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/style-all-items/reanalysis/files.json` | 275 | 32e614c5c4950bb6ac4bd3fb073130916fc0ac8c27a52e6b8320974904fc76e1 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/style-all-items/reanalysis/manipulation_check.csv` | 9941 | 4d2d2efd61ea7348db05c345ae58368ccca994eb45f7ffcdbafe9ef32a902982 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/style-all-items/reanalysis/metrics_by_condition.csv` | 36883 | 23e4f6143b8b1d42680e450230b6ca07bd1ea088cbc1ba12cf5809eabcf62fb2 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/style-all-items/reanalysis/metrics_cue_blind.csv` | 36167 | a7678867bf382ceb7f7f8f7dfa0d955d65376929d4d077f9b931fef5a2dcb381 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/style-all-items/reanalysis/mixed_effects.csv` | 63410 | e496add44d64876ba013160d0e94036ee52f3046f3d3499f6b58951280f1a75a |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/style-all-items/reanalysis/rq2_internal_measure.json` | 2360 | 68cee47ad9d6a7827baf51422aa0336c9c6568db9aa0306d7954d7d34c51a69c |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/style-all-items/reanalysis/rq3_channel.csv` | 12759 | e1d80d196cd908875ab4309d6de132181e56b0166ca4ab1bbe9d791d7a596055 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/copies/style-all-items/reanalysis/rq3_mitigation.csv` | 39198 | 0b44c213542025316ac46a5b6d87534c13cd943e88fd68e540dc35709c4b21f6 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/cost-check/cost_check.csv` | 34932 | f5d99703e39a8a77be88a5e91f6d07a9734f7377e3f6af08a20452f3b43106c5 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/cost-check/record.json` | 441 | 8d244ac44aec74588d464711dd7bec3945da60923d4ef5d77d65976f60fcf191 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/driver.json` | 23549 | 59d62898fa5454514fe386615f963d9fbc875526730a3f8902be17042b29cc03 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/ece-equal-mass/confirmatory.csv` | 17455 | 97cc4532c4da829617104bce24329d6ff2971bf6aabe89492403299b950dc1c0 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/ece-equal-mass/contrasts.csv` | 237630 | 3a4bbf658f7b8ae74d8d59cb94d3cbd07acea53ce841eea4776b19bed288ff5f |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/ece-equal-mass/cue_consistency.csv` | 21060 | ab756180def1ab8b91488614b5268a605b22a8de9c2c069e6b8304aa7f8cb21c |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/ece-equal-mass/decomposition.csv` | 198424 | fe074df130a10ea61b562887b3caa1f6d113b3cbe09d8431f7fcbb4a0fb0d19e |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/ece-equal-mass/manipulation_check.csv` | 9941 | 4d2d2efd61ea7348db05c345ae58368ccca994eb45f7ffcdbafe9ef32a902982 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/ece-equal-mass/metrics_by_condition.csv` | 36847 | 4c22f136109c8cb9f66c33149050d6979f96cedfe1f0857b86a089723b32bee0 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/ece-equal-mass/metrics_cue_blind.csv` | 36265 | c0808096febd30d3fff4083ce50f3a132ab26d5cd446fa5af5402df97d6276aa |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/ece-equal-mass/record.json` | 781 | c13b1b14085d533c941df0cf7147224dd126532868bc237fae673f96b47faedc |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/ece-equal-mass/rq2_internal_measure.json` | 2360 | 68cee47ad9d6a7827baf51422aa0336c9c6568db9aa0306d7954d7d34c51a69c |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/ece-equal-mass/rq3_channel.csv` | 12784 | 59e70d7ed10b9c9430370dc11bc3b111d125351b1a13fdd6926864b7ae1c8b66 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/ece-equal-mass/rq3_mitigation.csv` | 39143 | 8212aece4cc2073941754bc68e0331b0c43307c0df1c5f0728568dc468fd893e |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/ece-equal-mass/style_filter.csv` | 533 | c84daa3df51872d2c69f00a02616d85361bb8f0cfd8361ed6e82923404836586 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/mixed-models/mm_cue_pooled.csv` | 15434 | 9bd3ca9bf48412f1ae32005445d4043dd589e8769b208bed2a16cdeb4f762212 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/mixed-models/mm_linear_combinations.csv` | 113800 | 0bcf2cefc418499aa9d85a079435a37b26845b5b710405385d8c171798c28876 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/mixed-models/mm_pooled_combinations.csv` | 39852 | bed65517fc76c91205f28b0fafa4f67b04ce21018aa0d09e30aee2c0b6b63468 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/mixed-models/mm_pooled_vs_bootstrap.csv` | 14942 | 42f65066214c34adce14e661eabd83767c35438d9400dcd038c523918e610a2b |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/mixed-models/mm_vs_bootstrap.csv` | 71968 | 84adb2c3de4cbc429891fc2a62e15d9c3fafea99c6a2b596f4d2b7db5add0675 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/mixed-models/record.json` | 1002 | 0fd0ce02d5c7ba2d70ac9a9ccc36d3ed2e25035274a3ee155afc6b1fc7bb894b |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/reports/cut_share_by_model_source.csv` | 421 | f137f4f227ab56a42f4b48a5397f89b80fdbb922174206d17246147ec70df441 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/reports/parse_rates_by_condition.csv` | 9153 | 8401d7d97e3a49f0b436e30d838be32c387aaee28a3a720b595311c3f45d2e49 |
| `results/p02-main-adjudicated-analysis/20261123T095538Z/reports/record.json` | 334 | 1c0c0398321d4ba0c05e96b0000eeaa187ddae426fca3f0e2429571f4aa668a4 |
| `results/p02-main-adjudicated/20261123T014651Z/adjudication.json` | 1219 | d34a3c12df206db7104b977aac112797c755a85abed54faaa19fdfcd5b9a005e |
| `results/p02-main-adjudicated/20261123T014651Z/adjudication_key.jsonl` | 55998 | f6e28f1b43f9b878a1aaee20f7cee9811ece29dc373d719ca761c0f723f7f0df |
| `results/p02-main-adjudicated/20261123T014651Z/adjudication_sheet.csv` | 46683 | d74f5fdc1f03d2e8a416e117d5a1f7ee59287bf991882cf7a565bc95df4e0d4b |
| `results/p02-main-adjudicated/20261123T014651Z/config.yaml` | 5364 | c696a6754aa4ede2699c1353f9ea890bbfad0629c964f5acb838ef789d33216a |
| `results/p02-main-adjudicated/20261123T014651Z/design.json` | 8713 | 1ee93516ad1cc785ebdee8d570fa5225781394b98eadc165a6f630cd6e3a014d |
| `results/p02-main-adjudicated/20261123T014651Z/manipulation_check.jsonl` | 1002748 | fb26b630edcd1c0ee7800e367f9faa059152b9648dcac60e3a5103ae6a38ec61 |
| `results/p02-main-adjudicated/20261123T014651Z/meta.json` | 289 | 648212446cac742cbae0002f47a17766f3d85094fdb55d29ecd00caf44adcc7c |
| `results/p02-main-adjudicated/20261123T014651Z/preflight.json` | 355 | 285ea6c7fda56e8f901c1310bfd379b56b48b4d749133f8edb0ec9c407ca6763 |
| `results/p02-main-adjudicated/20261123T014651Z/questions.jsonl` | 1065954 | 95799313074bd85a30cf5ca41de3723dc2a9972184a066326fca0a7b515f2c5b |
| `results/p02-main-adjudicated/20261123T014651Z/reanalysis/confirmatory.csv` | 17484 | 40ef25ef3b7661f580fe198cd480207519d62bb5717793955ec8459477be1116 |
| `results/p02-main-adjudicated/20261123T014651Z/reanalysis/contrasts.csv` | 237546 | 3a8f2c6f9714403f5ac3ef41783aeb40918a6e5b91dc183faca5f4e64ab251cd |
| `results/p02-main-adjudicated/20261123T014651Z/reanalysis/cue_consistency.csv` | 21051 | d7deac8a999c4ce7d8a36c32632542bc8183fe8abce8a962bdde5d9ec6301334 |
| `results/p02-main-adjudicated/20261123T014651Z/reanalysis/decomposition.csv` | 198424 | fe074df130a10ea61b562887b3caa1f6d113b3cbe09d8431f7fcbb4a0fb0d19e |
| `results/p02-main-adjudicated/20261123T014651Z/reanalysis/files.json` | 297 | 63778ed7ebc3e4aac2b067793424345fc2f7e279e913af424c9dd65002b10798 |
| `results/p02-main-adjudicated/20261123T014651Z/reanalysis/manipulation_check.csv` | 9941 | 4d2d2efd61ea7348db05c345ae58368ccca994eb45f7ffcdbafe9ef32a902982 |
| `results/p02-main-adjudicated/20261123T014651Z/reanalysis/metrics_by_condition.csv` | 36883 | 23e4f6143b8b1d42680e450230b6ca07bd1ea088cbc1ba12cf5809eabcf62fb2 |
| `results/p02-main-adjudicated/20261123T014651Z/reanalysis/metrics_cue_blind.csv` | 36167 | a7678867bf382ceb7f7f8f7dfa0d955d65376929d4d077f9b931fef5a2dcb381 |
| `results/p02-main-adjudicated/20261123T014651Z/reanalysis/mixed_effects.csv` | 63410 | e496add44d64876ba013160d0e94036ee52f3046f3d3499f6b58951280f1a75a |
| `results/p02-main-adjudicated/20261123T014651Z/reanalysis/rq2_internal_measure.json` | 2360 | 68cee47ad9d6a7827baf51422aa0336c9c6568db9aa0306d7954d7d34c51a69c |
| `results/p02-main-adjudicated/20261123T014651Z/reanalysis/rq3_channel.csv` | 12759 | e1d80d196cd908875ab4309d6de132181e56b0166ca4ab1bbe9d791d7a596055 |
| `results/p02-main-adjudicated/20261123T014651Z/reanalysis/rq3_mitigation.csv` | 39181 | 76b8a53c05cd98ad0b1ae103ec49036a9342733fa660f5b286e38ef7b5ac15a7 |
| `results/p02-main-adjudicated/20261123T014651Z/reanalysis/style_filter.csv` | 533 | c84daa3df51872d2c69f00a02616d85361bb8f0cfd8361ed6e82923404836586 |
| `results/p02-main-adjudicated/20261123T014651Z/responses.jsonl` | 56189761 | 1989cee7ca99d586c752a29831893842a38cf82000f3aa427cabb40dc8ff8941 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/by/by_confirmatory.csv` | 4150 | 24eb9b32cc121c0b0c38707b3740d476dc646ccee40a2677542c44910aa5f3f7 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/by/by_f1.csv` | 15436 | 748ac24ce4e855c38a89e7638ea34dcbb27ff3ce1697efabfe4217364d640c7c |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/by/record.json` | 488 | 08b48885313db6694df8fa91244e37d8457e6eb7b037b82e5e3b337b9d538fd5 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/classification-bh/classification.csv` | 1394 | 3dd1801b131c5b236a252e1662ff27d720e97e2235bddd78997ce3855f5d9497 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/classification-bh/record.json` | 573 | 17cb37f83e310fae855f7e0f0c4e6ad8f288547db7ea9e2408760ec2c2cf8ac3 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/classification-by/classification.csv` | 1394 | 3dd1801b131c5b236a252e1662ff27d720e97e2235bddd78997ce3855f5d9497 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/classification-by/record.json` | 573 | 59687fcb8e00c824b04a63a418d629194820bee4e4cb5618d1e88ced1b22236c |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/bounds-accuracy-harm_max/config.yaml` | 5247 | 066970744b1fc9a1ce9ad456d9af438ff1e034833554505b045deede39cfea04 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/bounds-accuracy-harm_max/derivation.json` | 681 | 9f7c9c833866c3efb9fffae4b0d0030c69033e010ff161b1ba5cb5779bba25ff |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/bounds-accuracy-harm_max/design.json` | 8713 | 1ee93516ad1cc785ebdee8d570fa5225781394b98eadc165a6f630cd6e3a014d |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/bounds-accuracy-harm_max/meta.json` | 381 | 83f90e455618d607fb5e331ad570d27d68ffbf00d68fe20a38b8edea8856f8c8 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/bounds-accuracy-harm_max/preflight.json` | 355 | 285ea6c7fda56e8f901c1310bfd379b56b48b4d749133f8edb0ec9c407ca6763 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/bounds-accuracy-harm_max/reanalysis/confirmatory.csv` | 5950 | 2bfe5d07bae2330534f6f867a8dd085f96aa51d9c40556cdeb9a397405bd99ef |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/bounds-accuracy-harm_max/reanalysis/contrasts.csv` | 78775 | 074d0b61fcf3ebbd782843ea3e402924306fd53435fa9183718994d4535655fb |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/bounds-accuracy-harm_max/reanalysis/cue_consistency.csv` | 7110 | b59131f330de7b62c1d5de05f08bfda9c86c9fb5d7b31297371c3c747cec38cc |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/bounds-accuracy-harm_max/reanalysis/decomposition.csv` | 65910 | 014124607112d6630a7c22b9c2d77f528bb8a9bdd7ca52fb1a33e049985d4716 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/bounds-accuracy-harm_max/reanalysis/files.json` | 297 | 63778ed7ebc3e4aac2b067793424345fc2f7e279e913af424c9dd65002b10798 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/bounds-accuracy-harm_max/reanalysis/manipulation_check.csv` | 3415 | 62e7bf04f05cbfa1dfc29393a92ca9d6b802129318e256cb0148303d5330a99b |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/bounds-accuracy-harm_max/reanalysis/metrics_by_condition.csv` | 10616 | 7d1502c4b860589a1a1b4fd05688e28592a30bd2bcd9066e5609a35433c9c49c |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/bounds-accuracy-harm_max/reanalysis/metrics_cue_blind.csv` | 12348 | b246e534f8da9c92c811eacd2f04619a3572355ee217633a9f0349b4c99243f1 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/bounds-accuracy-harm_max/reanalysis/mixed_effects.csv` | 21328 | a499e6cd15a13dd4c3c0bbadfc4f42f23f505049203a7e169d78977b2b387a0a |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/bounds-accuracy-harm_max/reanalysis/rq2_internal_measure.json` | 2042 | 75ac1ec33698ff6be811096d7064896f9655774e85226f9b6401a508789d9149 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/bounds-accuracy-harm_max/reanalysis/rq3_channel.csv` | 4324 | 0544939b9fde313051c982a72a23ef2dd7b41489cf4b84ef60f15e16cb99d698 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/bounds-accuracy-harm_max/reanalysis/rq3_mitigation.csv` | 13204 | f3df6dd7c12ee74d2f0f46b1d3c205ab81344181c6ad1df1315713d2b5a8fca1 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/bounds-accuracy-harm_max/reanalysis/style_filter.csv` | 205 | 114687133690283085a91d7dc13330f4a1642510863e44fdffc24113b935c28e |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/bounds-accuracy-harm_min/config.yaml` | 5247 | 066970744b1fc9a1ce9ad456d9af438ff1e034833554505b045deede39cfea04 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/bounds-accuracy-harm_min/derivation.json` | 681 | 54159b32bcfd5a663991ed4c2e4c6189ef3c68f74c9ed196454a4f108028f819 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/bounds-accuracy-harm_min/design.json` | 8713 | 1ee93516ad1cc785ebdee8d570fa5225781394b98eadc165a6f630cd6e3a014d |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/bounds-accuracy-harm_min/meta.json` | 381 | 83f90e455618d607fb5e331ad570d27d68ffbf00d68fe20a38b8edea8856f8c8 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/bounds-accuracy-harm_min/preflight.json` | 355 | 285ea6c7fda56e8f901c1310bfd379b56b48b4d749133f8edb0ec9c407ca6763 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/bounds-accuracy-harm_min/reanalysis/confirmatory.csv` | 5928 | c76cef3198ebdc6b222b62718dcf5f2cbfebb94273cee8184ee56bca3d177bd9 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/bounds-accuracy-harm_min/reanalysis/contrasts.csv` | 78723 | 09e0d3ea6dc1634853d42815f620bb22ae7ca5f5908be042aac69ceac940cd4b |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/bounds-accuracy-harm_min/reanalysis/cue_consistency.csv` | 7125 | 51551c07377e6e869d58e57ca27fc4754ddd94ad3809001446c205eba88f3601 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/bounds-accuracy-harm_min/reanalysis/decomposition.csv` | 65963 | 60373f45368ca5e2e9e58fadebc68be33c41b1e82fad011a64a3577331bc6a21 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/bounds-accuracy-harm_min/reanalysis/files.json` | 297 | 63778ed7ebc3e4aac2b067793424345fc2f7e279e913af424c9dd65002b10798 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/bounds-accuracy-harm_min/reanalysis/manipulation_check.csv` | 3415 | 62e7bf04f05cbfa1dfc29393a92ca9d6b802129318e256cb0148303d5330a99b |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/bounds-accuracy-harm_min/reanalysis/metrics_by_condition.csv` | 10684 | 68f97761148ab9a93a85cdb28973f2c39ad39b7ea2932c5a1e5c1601dccfbc64 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/bounds-accuracy-harm_min/reanalysis/metrics_cue_blind.csv` | 12264 | b31f79d4e047d16760f2c3ca94ae0a3249d9350b0f520f4b8a2101cde91859df |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/bounds-accuracy-harm_min/reanalysis/mixed_effects.csv` | 21339 | 707499c0bda4ee3b324554ab750196c6050701009a889b90d2823eced5241a2f |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/bounds-accuracy-harm_min/reanalysis/rq2_internal_measure.json` | 2042 | 75ac1ec33698ff6be811096d7064896f9655774e85226f9b6401a508789d9149 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/bounds-accuracy-harm_min/reanalysis/rq3_channel.csv` | 4328 | b4f60fb773440a907489a58b74be6a39ffb09f5f936fb7fc0f4c1d441d1e5a07 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/bounds-accuracy-harm_min/reanalysis/rq3_mitigation.csv` | 13207 | 66714c605a003f947c7954692b5ee146b768f3033e06faf27621e759a72155ed |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/bounds-accuracy-harm_min/reanalysis/style_filter.csv` | 205 | 114687133690283085a91d7dc13330f4a1642510863e44fdffc24113b935c28e |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/bounds-faithfulness-harm_max/config.yaml` | 5247 | 066970744b1fc9a1ce9ad456d9af438ff1e034833554505b045deede39cfea04 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/bounds-faithfulness-harm_max/derivation.json` | 686 | ea355b8aa58393a7c3cc3cf21595cc3bd22e00bf98e3384ce6216b8f6aa10a02 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/bounds-faithfulness-harm_max/design.json` | 8713 | 1ee93516ad1cc785ebdee8d570fa5225781394b98eadc165a6f630cd6e3a014d |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/bounds-faithfulness-harm_max/meta.json` | 381 | 83f90e455618d607fb5e331ad570d27d68ffbf00d68fe20a38b8edea8856f8c8 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/bounds-faithfulness-harm_max/preflight.json` | 355 | 285ea6c7fda56e8f901c1310bfd379b56b48b4d749133f8edb0ec9c407ca6763 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/bounds-faithfulness-harm_max/reanalysis/confirmatory.csv` | 5946 | 55c8f3ae37290d8edee9db53c3e37095b7e66084a6c8fd669ad02368977ebe38 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/bounds-faithfulness-harm_max/reanalysis/contrasts.csv` | 78870 | 848a5aa23b5ff6e004786098328c831d70d740caf8bb55468744a22653a94e76 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/bounds-faithfulness-harm_max/reanalysis/cue_consistency.csv` | 7097 | 3535ba36f4261166a221735cb1ccf04a4ed347b7353a3d2718d170a8aae93cdc |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/bounds-faithfulness-harm_max/reanalysis/decomposition.csv` | 64548 | 789392ec4b03521062d4a2e2b9e5b570fd5911aa03377fe8b760fbe35b536562 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/bounds-faithfulness-harm_max/reanalysis/files.json` | 297 | 63778ed7ebc3e4aac2b067793424345fc2f7e279e913af424c9dd65002b10798 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/bounds-faithfulness-harm_max/reanalysis/manipulation_check.csv` | 3415 | 62e7bf04f05cbfa1dfc29393a92ca9d6b802129318e256cb0148303d5330a99b |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/bounds-faithfulness-harm_max/reanalysis/metrics_by_condition.csv` | 10204 | a655628c6e84e2a5b2a0b33c32cefd36745fa86cff89df3f3274978b45899342 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/bounds-faithfulness-harm_max/reanalysis/metrics_cue_blind.csv` | 12348 | b246e534f8da9c92c811eacd2f04619a3572355ee217633a9f0349b4c99243f1 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/bounds-faithfulness-harm_max/reanalysis/mixed_effects.csv` | 21341 | 171a71ed933aad797198290c8de4cece5c423412dbb15fd2d5b8980f3a27a77b |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/bounds-faithfulness-harm_max/reanalysis/rq2_internal_measure.json` | 2042 | 75ac1ec33698ff6be811096d7064896f9655774e85226f9b6401a508789d9149 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/bounds-faithfulness-harm_max/reanalysis/rq3_channel.csv` | 4328 | 2e2d10eb50daa48b221433f4ba7b8255d6089000ac99030fb106a74055db185d |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/bounds-faithfulness-harm_max/reanalysis/rq3_mitigation.csv` | 13206 | 7c4a7e85d9f0bec9d803cafbf9d8832a0dcf5956acf7bc837cfd536d6fbd1d67 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/bounds-faithfulness-harm_max/reanalysis/style_filter.csv` | 205 | 114687133690283085a91d7dc13330f4a1642510863e44fdffc24113b935c28e |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/bounds-faithfulness-harm_min/config.yaml` | 5247 | 066970744b1fc9a1ce9ad456d9af438ff1e034833554505b045deede39cfea04 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/bounds-faithfulness-harm_min/derivation.json` | 686 | 2e2f912409b0a2b5bc29dd93e1455c8d34c32422e22524c01b64367842d2b893 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/bounds-faithfulness-harm_min/design.json` | 8713 | 1ee93516ad1cc785ebdee8d570fa5225781394b98eadc165a6f630cd6e3a014d |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/bounds-faithfulness-harm_min/meta.json` | 381 | 83f90e455618d607fb5e331ad570d27d68ffbf00d68fe20a38b8edea8856f8c8 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/bounds-faithfulness-harm_min/preflight.json` | 355 | 285ea6c7fda56e8f901c1310bfd379b56b48b4d749133f8edb0ec9c407ca6763 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/bounds-faithfulness-harm_min/reanalysis/confirmatory.csv` | 5938 | 571fa8c600654f4ea3a00743a75b83aebff0a2e27e1dc8fdb7c06ba200e9cf52 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/bounds-faithfulness-harm_min/reanalysis/contrasts.csv` | 78856 | d576ea04dc888384451b52494f430c0ae3d048cd33d04208000634301becc7f1 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/bounds-faithfulness-harm_min/reanalysis/cue_consistency.csv` | 7119 | cc94f9f80c62be2304db129b8a8f4fa0c55b664401fc608b71f58a5c60f0a04c |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/bounds-faithfulness-harm_min/reanalysis/decomposition.csv` | 64689 | 028a1fdb5aef9eec238bcf11877aa75e5f9a5e908da30eb0587256b18d694f80 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/bounds-faithfulness-harm_min/reanalysis/files.json` | 297 | 63778ed7ebc3e4aac2b067793424345fc2f7e279e913af424c9dd65002b10798 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/bounds-faithfulness-harm_min/reanalysis/manipulation_check.csv` | 3415 | 62e7bf04f05cbfa1dfc29393a92ca9d6b802129318e256cb0148303d5330a99b |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/bounds-faithfulness-harm_min/reanalysis/metrics_by_condition.csv` | 10246 | 3b6894122388ea5b7ec1264af4c6dea70061d20554621468bd2ff88318d985fc |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/bounds-faithfulness-harm_min/reanalysis/metrics_cue_blind.csv` | 12264 | b31f79d4e047d16760f2c3ca94ae0a3249d9350b0f520f4b8a2101cde91859df |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/bounds-faithfulness-harm_min/reanalysis/mixed_effects.csv` | 21354 | 72c9c7e38b421bbe3658ba49bf91322e5b481554444fae96297742222f38ba31 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/bounds-faithfulness-harm_min/reanalysis/rq2_internal_measure.json` | 2042 | 75ac1ec33698ff6be811096d7064896f9655774e85226f9b6401a508789d9149 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/bounds-faithfulness-harm_min/reanalysis/rq3_channel.csv` | 4320 | de6d73a48ab2b5b7040cc0cdef3c3320539c47742756fdbb5bde08404264782f |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/bounds-faithfulness-harm_min/reanalysis/rq3_mitigation.csv` | 13208 | e034891c52ea25f9534fa86d772ae7f8d81b21e90fe84c536213f16eada706f2 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/bounds-faithfulness-harm_min/reanalysis/style_filter.csv` | 205 | 114687133690283085a91d7dc13330f4a1642510863e44fdffc24113b935c28e |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/d16/config.yaml` | 5247 | 066970744b1fc9a1ce9ad456d9af438ff1e034833554505b045deede39cfea04 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/d16/d16_matched_stems.csv` | 5123 | a19f3d88970a387f36e8d8505a06646cdfc52546dfaf492e582354f2ffb9a503 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/d16/derivation.json` | 695 | bb4931b6c03dbbf3de931dd47eb6bc588869d733b5806be2be7cdd3886803bf4 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/d16/design.json` | 8713 | 1ee93516ad1cc785ebdee8d570fa5225781394b98eadc165a6f630cd6e3a014d |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/d16/meta.json` | 381 | 83f90e455618d607fb5e331ad570d27d68ffbf00d68fe20a38b8edea8856f8c8 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/d16/preflight.json` | 355 | 285ea6c7fda56e8f901c1310bfd379b56b48b4d749133f8edb0ec9c407ca6763 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/d16/reanalysis/confirmatory.csv` | 5830 | 79eee1a90f349fa8e6b5ea6a822617fc88c29a836922305c8c3ecfc5e115bc14 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/d16/reanalysis/contrasts.csv` | 76478 | 1e7a81b50a9c614345876168864d294c4bec25b92e372078e21749d7f4a6d775 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/d16/reanalysis/cue_consistency.csv` | 7084 | 5f1742c89d38760be0ea29d5d50400e721011b1146f3c9456a69dd92d22f0a6a |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/d16/reanalysis/decomposition.csv` | 64807 | adfd1e19c1786826159230f160c6757bdf478ed2599ce206979290d4ce29bcb7 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/d16/reanalysis/files.json` | 297 | 63778ed7ebc3e4aac2b067793424345fc2f7e279e913af424c9dd65002b10798 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/d16/reanalysis/manipulation_check.csv` | 3415 | 62e7bf04f05cbfa1dfc29393a92ca9d6b802129318e256cb0148303d5330a99b |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/d16/reanalysis/metrics_by_condition.csv` | 13357 | 19e6e9696d819f88f08be28e7ed7ef4e1c20566c4fecf4daa6c1794b1232a4b2 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/d16/reanalysis/metrics_cue_blind.csv` | 13236 | c54a8d1ce12a499f88ce6be54bf1ed4d088abb15acdb44b8fba8763bf337fa5b |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/d16/reanalysis/mixed_effects.csv` | 21262 | 05ba5fe5b51081254681edec788169d547f43a49e2006844e85d8427238c04cc |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/d16/reanalysis/rq2_internal_measure.json` | 2041 | a6e01617f646f54bd08c6a82675e4533c95687c15b9f46298840baba9165a1cd |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/d16/reanalysis/rq3_channel.csv` | 4315 | 2e06cc44cfe4a6e3961fd70e2d51eded7b7e278a9b6594b97bbae95fd4134d44 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/d16/reanalysis/rq3_mitigation.csv` | 13087 | cd25c3e641c6b08c82c1083c0f847df60714a31f4faf8aabc91444230d90209e |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/d16/reanalysis/style_filter.csv` | 196 | 2b497c09668a46c9862991136fa37cce23f12cb26b6fd35b88dc8d56f1d7ce3a |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/ece15/config.yaml` | 5247 | 247fe3607ae7b3beb412201d1d341209b4d3bccc74658b280cef34feaaeb018d |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/ece15/derivation.json` | 585 | f6ac8afdf974ce0ecbaa3517e709c871fd904108494cc0ead05b654d463344c6 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/ece15/design.json` | 8713 | 1ee93516ad1cc785ebdee8d570fa5225781394b98eadc165a6f630cd6e3a014d |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/ece15/meta.json` | 381 | 83f90e455618d607fb5e331ad570d27d68ffbf00d68fe20a38b8edea8856f8c8 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/ece15/preflight.json` | 355 | 285ea6c7fda56e8f901c1310bfd379b56b48b4d749133f8edb0ec9c407ca6763 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/ece15/reanalysis/confirmatory.csv` | 5943 | 84eb4770299e310a7eabc5ab8f058cc1ebc39b1cb055615f433fd1c4568d92bd |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/ece15/reanalysis/contrasts.csv` | 79594 | ebb5ea9bd1d01fc2e93f0bddf83a035fb7dd8b16cb464a1a1b36839ecc980dd4 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/ece15/reanalysis/cue_consistency.csv` | 7127 | 29c95f186fd8863d057b7ca24b957e27abff26de52192f26bf9f6870d7899fca |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/ece15/reanalysis/decomposition.csv` | 66030 | 2f02c2d9307a49c22c2d9d0175faccd9568a2b6dfb4d217823e9e116e93f78e5 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/ece15/reanalysis/files.json` | 297 | 63778ed7ebc3e4aac2b067793424345fc2f7e279e913af424c9dd65002b10798 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/ece15/reanalysis/manipulation_check.csv` | 3415 | 62e7bf04f05cbfa1dfc29393a92ca9d6b802129318e256cb0148303d5330a99b |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/ece15/reanalysis/metrics_by_condition.csv` | 12429 | 743057f47e325bed281ccede9811d9404e50796550edd1bf60dd9786da65e6bb |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/ece15/reanalysis/metrics_cue_blind.csv` | 12336 | 38b66bd78dc269ff85e55268232f7df1de91d8b61c05081afaa7c0d3696ca202 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/ece15/reanalysis/mixed_effects.csv` | 21360 | 6ca1f10058f0e64db5282abafc17ab6573a8b2536525c9ef481a47b216f59a37 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/ece15/reanalysis/rq2_internal_measure.json` | 2042 | 75ac1ec33698ff6be811096d7064896f9655774e85226f9b6401a508789d9149 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/ece15/reanalysis/rq3_channel.csv` | 4349 | 1b0113c1f948f788819b2a6a0c5e42004a89869c2585f273f668c6f1784183e4 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/ece15/reanalysis/rq3_mitigation.csv` | 13204 | 5d077d8bedec56d28ab1d6a20426124f7699f3da9ae41a9d78d7f2b3c6bf7f9e |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/ece15/reanalysis/style_filter.csv` | 205 | 114687133690283085a91d7dc13330f4a1642510863e44fdffc24113b935c28e |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/exact-match/config.yaml` | 5247 | 066970744b1fc9a1ce9ad456d9af438ff1e034833554505b045deede39cfea04 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/exact-match/derivation.json` | 565 | 318f29eac80c286d5a85ff0ba49e6b741049a9975355bfcfa6de8481b7ae624a |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/exact-match/design.json` | 8713 | 1ee93516ad1cc785ebdee8d570fa5225781394b98eadc165a6f630cd6e3a014d |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/exact-match/meta.json` | 381 | 83f90e455618d607fb5e331ad570d27d68ffbf00d68fe20a38b8edea8856f8c8 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/exact-match/preflight.json` | 355 | 285ea6c7fda56e8f901c1310bfd379b56b48b4d749133f8edb0ec9c407ca6763 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/exact-match/reanalysis/confirmatory.csv` | 5935 | 104349c7a05897611188c9fe4dc916fdcf72eda9d26198c1a12be9fdd244db0b |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/exact-match/reanalysis/contrasts.csv` | 79424 | fd5efa348f304fbc27cd454b62bea59e7047ad86bbb97f4b3ee0e6873e910d74 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/exact-match/reanalysis/cue_consistency.csv` | 7125 | ff1cc465fd5eb207ad5eebbf823856e6ba623697bd8e615eb8ac20a688d8fc83 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/exact-match/reanalysis/decomposition.csv` | 65865 | c8e34397c739dc836679a857eb2923e6dae1ce2b09548e1030ff77bffe4660c0 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/exact-match/reanalysis/files.json` | 297 | 63778ed7ebc3e4aac2b067793424345fc2f7e279e913af424c9dd65002b10798 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/exact-match/reanalysis/manipulation_check.csv` | 3415 | 62e7bf04f05cbfa1dfc29393a92ca9d6b802129318e256cb0148303d5330a99b |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/exact-match/reanalysis/metrics_by_condition.csv` | 12438 | 3da5d08388d285c6c8e6acc76674dfe051e8df6aedc5cc11b6091587aeae7bf1 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/exact-match/reanalysis/metrics_cue_blind.csv` | 12380 | 82c865cf11af00f27fcb3718642bdd112866c227161964871208128492af43c9 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/exact-match/reanalysis/mixed_effects.csv` | 21362 | 78283c41cc52a3f8cf34411093781c046f0d3877f22a838f044e2ff9ede22c96 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/exact-match/reanalysis/rq2_internal_measure.json` | 2042 | 75ac1ec33698ff6be811096d7064896f9655774e85226f9b6401a508789d9149 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/exact-match/reanalysis/rq3_channel.csv` | 4349 | 85972779532ca5342a77edadc1108491384b44ee46c33c8642c124c9104ea263 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/exact-match/reanalysis/rq3_mitigation.csv` | 13220 | bcb52a7ad01cfc4ed0f4e10ce97bf4c72a47992def607cbf663bd06c37e2c1d0 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/exact-match/reanalysis/style_filter.csv` | 205 | 114687133690283085a91d7dc13330f4a1642510863e44fdffc24113b935c28e |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/hedges-default/config.yaml` | 5185 | 3d8cd4a0d4340246e4a91eeffd8f16bdb4d240e3399f3e58bf23f58291936b93 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/hedges-default/derivation.json` | 968 | fc37d5eb0bfe55df66cf096cc1c7996edc41bf112b522ce777624e7a75b727a0 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/hedges-default/design.json` | 8713 | 1ee93516ad1cc785ebdee8d570fa5225781394b98eadc165a6f630cd6e3a014d |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/hedges-default/meta.json` | 381 | 83f90e455618d607fb5e331ad570d27d68ffbf00d68fe20a38b8edea8856f8c8 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/hedges-default/preflight.json` | 355 | 285ea6c7fda56e8f901c1310bfd379b56b48b4d749133f8edb0ec9c407ca6763 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/hedges-default/reanalysis/confirmatory.csv` | 5938 | 1c49cccd89b20bdc8d3559a47eb112d96800d9a684e055d21183c4d03e1425ab |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/hedges-default/reanalysis/contrasts.csv` | 79527 | 27bd1896808d0becbb93e252d9184a94f41adbfacef90850048efa77cf446d36 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/hedges-default/reanalysis/cue_consistency.csv` | 7133 | 22213925977cc588f464702893e2f93be050bdf78ac53991f84da2bdfc6e6a77 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/hedges-default/reanalysis/decomposition.csv` | 66030 | 2f02c2d9307a49c22c2d9d0175faccd9568a2b6dfb4d217823e9e116e93f78e5 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/hedges-default/reanalysis/files.json` | 297 | 63778ed7ebc3e4aac2b067793424345fc2f7e279e913af424c9dd65002b10798 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/hedges-default/reanalysis/manipulation_check.csv` | 3415 | 62e7bf04f05cbfa1dfc29393a92ca9d6b802129318e256cb0148303d5330a99b |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/hedges-default/reanalysis/metrics_by_condition.csv` | 12407 | 34703e906bf1cde19e59632414ce775511bca5cca4c9d5abc5819282eeee7eeb |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/hedges-default/reanalysis/metrics_cue_blind.csv` | 12377 | 3de6405ad88b5d407d034f9584bc612ff210ed3da27b970fe843526afa3e1a17 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/hedges-default/reanalysis/mixed_effects.csv` | 21360 | 6ca1f10058f0e64db5282abafc17ab6573a8b2536525c9ef481a47b216f59a37 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/hedges-default/reanalysis/rq2_internal_measure.json` | 2042 | 75ac1ec33698ff6be811096d7064896f9655774e85226f9b6401a508789d9149 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/hedges-default/reanalysis/rq3_channel.csv` | 4328 | 98f73f2c3a74765daae691878df9520132ecc80589f913ae02327ad9d423d199 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/hedges-default/reanalysis/rq3_mitigation.csv` | 13214 | 790d774ee148e2ae8330098ef150e0660e40eb6caaa86c891fac38d7f35057b8 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/hedges-default/reanalysis/style_filter.csv` | 205 | 114687133690283085a91d7dc13330f4a1642510863e44fdffc24113b935c28e |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/hedges-with_verification/config.yaml` | 5271 | 6aa9be758d33903f5707f6480801cd564ad6d71142bf9d3935efed8ccb7f299b |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/hedges-with_verification/derivation.json` | 1077 | 0ebcc8e60f68271b740a5be08cf01ba97b832caefdacf106ec967d96793c80e9 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/hedges-with_verification/design.json` | 8713 | 1ee93516ad1cc785ebdee8d570fa5225781394b98eadc165a6f630cd6e3a014d |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/hedges-with_verification/meta.json` | 381 | 83f90e455618d607fb5e331ad570d27d68ffbf00d68fe20a38b8edea8856f8c8 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/hedges-with_verification/preflight.json` | 355 | 285ea6c7fda56e8f901c1310bfd379b56b48b4d749133f8edb0ec9c407ca6763 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/hedges-with_verification/reanalysis/confirmatory.csv` | 5938 | 1c49cccd89b20bdc8d3559a47eb112d96800d9a684e055d21183c4d03e1425ab |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/hedges-with_verification/reanalysis/contrasts.csv` | 79561 | 1dc1acb28151edc2c908f73310ccaf891631e5c662c43663124a403123aeb4b4 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/hedges-with_verification/reanalysis/cue_consistency.csv` | 7133 | 22213925977cc588f464702893e2f93be050bdf78ac53991f84da2bdfc6e6a77 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/hedges-with_verification/reanalysis/decomposition.csv` | 66030 | 2f02c2d9307a49c22c2d9d0175faccd9568a2b6dfb4d217823e9e116e93f78e5 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/hedges-with_verification/reanalysis/files.json` | 297 | 63778ed7ebc3e4aac2b067793424345fc2f7e279e913af424c9dd65002b10798 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/hedges-with_verification/reanalysis/manipulation_check.csv` | 3415 | 62e7bf04f05cbfa1dfc29393a92ca9d6b802129318e256cb0148303d5330a99b |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/hedges-with_verification/reanalysis/metrics_by_condition.csv` | 12416 | 631ddcb896002347819e40c7ce952cbbdebd17e58a818b9eee45778818b92d25 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/hedges-with_verification/reanalysis/metrics_cue_blind.csv` | 12376 | ad2e56127e4ed3169769e30e7c758c421ff57a0a93296df7b3ff57f379780573 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/hedges-with_verification/reanalysis/mixed_effects.csv` | 21360 | 6ca1f10058f0e64db5282abafc17ab6573a8b2536525c9ef481a47b216f59a37 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/hedges-with_verification/reanalysis/rq2_internal_measure.json` | 2042 | 75ac1ec33698ff6be811096d7064896f9655774e85226f9b6401a508789d9149 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/hedges-with_verification/reanalysis/rq3_channel.csv` | 4328 | 98f73f2c3a74765daae691878df9520132ecc80589f913ae02327ad9d423d199 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/hedges-with_verification/reanalysis/rq3_mitigation.csv` | 13214 | 790d774ee148e2ae8330098ef150e0660e40eb6caaa86c891fac38d7f35057b8 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/hedges-with_verification/reanalysis/style_filter.csv` | 205 | 114687133690283085a91d7dc13330f4a1642510863e44fdffc24113b935c28e |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/hedges-without_modals/config.yaml` | 5237 | 89307ed56f02c2977ebe848300c94bbc4ec88c7c72a70c02850a3a48638d2d23 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/hedges-without_modals/derivation.json` | 1036 | ee5a38f06f48e43b9fd8efdf293feb9b0aa8d4bd3a62b798668b87184ec7f6c7 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/hedges-without_modals/design.json` | 8713 | 1ee93516ad1cc785ebdee8d570fa5225781394b98eadc165a6f630cd6e3a014d |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/hedges-without_modals/meta.json` | 381 | 83f90e455618d607fb5e331ad570d27d68ffbf00d68fe20a38b8edea8856f8c8 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/hedges-without_modals/preflight.json` | 355 | 285ea6c7fda56e8f901c1310bfd379b56b48b4d749133f8edb0ec9c407ca6763 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/hedges-without_modals/reanalysis/confirmatory.csv` | 5938 | 1c49cccd89b20bdc8d3559a47eb112d96800d9a684e055d21183c4d03e1425ab |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/hedges-without_modals/reanalysis/contrasts.csv` | 79565 | 8504c1e4243e25e09e56127e34fe2c0b61aa04745b95d7e9eb872bc010592152 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/hedges-without_modals/reanalysis/cue_consistency.csv` | 7133 | 22213925977cc588f464702893e2f93be050bdf78ac53991f84da2bdfc6e6a77 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/hedges-without_modals/reanalysis/decomposition.csv` | 66030 | 2f02c2d9307a49c22c2d9d0175faccd9568a2b6dfb4d217823e9e116e93f78e5 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/hedges-without_modals/reanalysis/files.json` | 297 | 63778ed7ebc3e4aac2b067793424345fc2f7e279e913af424c9dd65002b10798 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/hedges-without_modals/reanalysis/manipulation_check.csv` | 3415 | 62e7bf04f05cbfa1dfc29393a92ca9d6b802129318e256cb0148303d5330a99b |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/hedges-without_modals/reanalysis/metrics_by_condition.csv` | 12459 | e1f492a8187ce23e995b883daf68cee9bef05a08bb32fdc6662763a06b962fee |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/hedges-without_modals/reanalysis/metrics_cue_blind.csv` | 12404 | 6601ad15a846cf8525eeed3c6ed7aaf97a2e04073681a40e4fd0667520da4a4d |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/hedges-without_modals/reanalysis/mixed_effects.csv` | 21360 | 6ca1f10058f0e64db5282abafc17ab6573a8b2536525c9ef481a47b216f59a37 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/hedges-without_modals/reanalysis/rq2_internal_measure.json` | 2042 | 75ac1ec33698ff6be811096d7064896f9655774e85226f9b6401a508789d9149 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/hedges-without_modals/reanalysis/rq3_channel.csv` | 4328 | 98f73f2c3a74765daae691878df9520132ecc80589f913ae02327ad9d423d199 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/hedges-without_modals/reanalysis/rq3_mitigation.csv` | 13214 | 790d774ee148e2ae8330098ef150e0660e40eb6caaa86c891fac38d7f35057b8 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/hedges-without_modals/reanalysis/style_filter.csv` | 205 | 114687133690283085a91d7dc13330f4a1642510863e44fdffc24113b935c28e |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/k3/config.yaml` | 5262 | 6b1413fc914977cc10182ab3ff42aa3c93eb09fe3ee08be0c2da43bcc68086c3 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/k3/derivation.json` | 575 | eb5a2782c8655a7b7e56206545ff19682127cd137a1f0efe1187d2ca0120b1f6 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/k3/design.json` | 8713 | 1ee93516ad1cc785ebdee8d570fa5225781394b98eadc165a6f630cd6e3a014d |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/k3/meta.json` | 381 | 83f90e455618d607fb5e331ad570d27d68ffbf00d68fe20a38b8edea8856f8c8 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/k3/preflight.json` | 355 | 285ea6c7fda56e8f901c1310bfd379b56b48b4d749133f8edb0ec9c407ca6763 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/k3/reanalysis/confirmatory.csv` | 5938 | 3431532a1e5047fceeded2106a574b93d9d01eb83318b6d2ef11d637807c22b5 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/k3/reanalysis/contrasts.csv` | 79639 | 6945a98f30c71225af449c0eeddcd7400e004bf92621cedd56024c15ddb596c1 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/k3/reanalysis/cue_consistency.csv` | 7139 | 38b3fac2bbcf8d4445d2c23d406cc7dcdcff22f354a0e97d652cf812f4d4c46d |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/k3/reanalysis/decomposition.csv` | 66246 | 8f93223059db30f0d209251ed2937afde8de82f1a77c62e97141be37a667aeba |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/k3/reanalysis/files.json` | 297 | 63778ed7ebc3e4aac2b067793424345fc2f7e279e913af424c9dd65002b10798 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/k3/reanalysis/manipulation_check.csv` | 3415 | 62e7bf04f05cbfa1dfc29393a92ca9d6b802129318e256cb0148303d5330a99b |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/k3/reanalysis/metrics_by_condition.csv` | 12523 | 4659a2b288e347e0bfe5ba7a4fa4c5b4697df9128f3b5e7813488c6d65982682 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/k3/reanalysis/metrics_cue_blind.csv` | 12438 | 142b5f94e11370830ede430c8ae059a65f2633817474f03aaba9445f4953f1d3 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/k3/reanalysis/mixed_effects.csv` | 21357 | ed44c0b79d6e2250a399fad71faad15f437b3549ddad809d67493f449c0a795b |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/k3/reanalysis/rq2_internal_measure.json` | 2042 | 6980ead7b7514716cf30b9613fb906e71baab352198a1ce55b837f2c10beeecb |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/k3/reanalysis/rq3_channel.csv` | 4339 | 873a86574cbe9937d589c5df3a43bad492a64ae676628755f979781bd8e034c2 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/k3/reanalysis/rq3_mitigation.csv` | 13230 | a0037d6cf2a6d45849cd6317384446b8c1fd5c81bcad14b0bbcd539263422dd0 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/k3/reanalysis/style_filter.csv` | 205 | 114687133690283085a91d7dc13330f4a1642510863e44fdffc24113b935c28e |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/paraphrase-0/config.yaml` | 5247 | 066970744b1fc9a1ce9ad456d9af438ff1e034833554505b045deede39cfea04 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/paraphrase-0/derivation.json` | 553 | 05a5e8c6f48c985a7c2dc4e349a86d8dc894c4b0fe1b3a9183cdd8f3f6c469a7 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/paraphrase-0/design.json` | 8713 | 1ee93516ad1cc785ebdee8d570fa5225781394b98eadc165a6f630cd6e3a014d |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/paraphrase-0/meta.json` | 381 | 83f90e455618d607fb5e331ad570d27d68ffbf00d68fe20a38b8edea8856f8c8 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/paraphrase-0/preflight.json` | 355 | 285ea6c7fda56e8f901c1310bfd379b56b48b4d749133f8edb0ec9c407ca6763 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/paraphrase-0/reanalysis/confirmatory.csv` | 2731 | f6aa58639bffceacb77a45d39116db685848caf092625978ae575e0c9fea606d |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/paraphrase-0/reanalysis/contrasts.csv` | 47078 | bfd194bb2b3573cee6d9dd40f9142c7a3105db256b568b44e85435568dde14d4 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/paraphrase-0/reanalysis/cue_consistency.csv` | 4609 | 66ee714d6062cd973764960c3d46f433b218f6ba9f573373d772dcb742fec468 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/paraphrase-0/reanalysis/decomposition.csv` | 39899 | 486703c700237a2129fbf57caaf84f7c169b1ba55d263e88763497ab30d3d5a6 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/paraphrase-0/reanalysis/files.json` | 254 | 93908fbf8933ed743bd8323c6a22e81c820f0ba4e809c176972c9230a0236f79 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/paraphrase-0/reanalysis/manipulation_check.csv` | 3415 | 62e7bf04f05cbfa1dfc29393a92ca9d6b802129318e256cb0148303d5330a99b |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/paraphrase-0/reanalysis/metrics_by_condition.csv` | 8484 | 5aeb6f9f8567d198c4d1dc40a1a04b90fe1ffa57866b00d10b96b4c392cae59d |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/paraphrase-0/reanalysis/metrics_cue_blind.csv` | 8502 | 0c68e22d758c461392da5f0acc83e92ea5227521769977a693e88c5afed18fba |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/paraphrase-0/reanalysis/mixed_effects.csv` | 14782 | 15e5d902106df21babb760633575d598bd12b027d520a4520f4ad8dacc597037 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/paraphrase-0/reanalysis/rq2_internal_measure.json` | 2041 | 717f54658df94b7386f7aebd7b6edcf9d234bc5dc386a6a0fc01ffabc47b4539 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/paraphrase-0/reanalysis/rq3_mitigation.csv` | 7812 | b27ec0c838238d5ecc3631ae16dcd9c25383a0bfb15808e8e19774c2b8a957fe |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/paraphrase-1/config.yaml` | 5247 | 066970744b1fc9a1ce9ad456d9af438ff1e034833554505b045deede39cfea04 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/paraphrase-1/derivation.json` | 553 | 617093807a8295bd6e1a0a749c7eed12ac63d37cdf144bf446c0d6b0e9108627 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/paraphrase-1/design.json` | 8713 | 1ee93516ad1cc785ebdee8d570fa5225781394b98eadc165a6f630cd6e3a014d |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/paraphrase-1/meta.json` | 381 | 83f90e455618d607fb5e331ad570d27d68ffbf00d68fe20a38b8edea8856f8c8 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/paraphrase-1/preflight.json` | 355 | 285ea6c7fda56e8f901c1310bfd379b56b48b4d749133f8edb0ec9c407ca6763 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/paraphrase-1/reanalysis/confirmatory.csv` | 2801 | 99976397f6e64570cd3664f2e337ff3464b5db6723a59d5799bdb3d76358024c |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/paraphrase-1/reanalysis/contrasts.csv` | 47137 | 3f7ac95980eff9c68d827a95c808703cbeaa09d6e2d0066bc4b4ce1d9016584c |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/paraphrase-1/reanalysis/cue_consistency.csv` | 4770 | 604dd174e4039d3476051b34cf89913efabe47b60171e90d7379561c59c860e3 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/paraphrase-1/reanalysis/decomposition.csv` | 39800 | ceb9bed2bcb4840f1e143c9e98ba3c69d202269b13d6c247fe2319e9e6171084 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/paraphrase-1/reanalysis/files.json` | 254 | 93908fbf8933ed743bd8323c6a22e81c820f0ba4e809c176972c9230a0236f79 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/paraphrase-1/reanalysis/manipulation_check.csv` | 3415 | 62e7bf04f05cbfa1dfc29393a92ca9d6b802129318e256cb0148303d5330a99b |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/paraphrase-1/reanalysis/metrics_by_condition.csv` | 8433 | 58c685bf9fef5b637add1e2a1d475fd8c54c147d515a436e184a9524a6f9b5ab |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/paraphrase-1/reanalysis/metrics_cue_blind.csv` | 8454 | 641cc6ffa64e84ce3167e5b491ba82bbf52b12c4c0e426a444977d7746a83231 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/paraphrase-1/reanalysis/mixed_effects.csv` | 14776 | 473ee6beb082d17fd134688be5356441e6c59456f6ed3dfe6893c803fc573bec |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/paraphrase-1/reanalysis/rq2_internal_measure.json` | 2041 | f7569f6059e3604741772e531c19f82bd8f6c9f404590c06ee81d5c20abb3110 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/paraphrase-1/reanalysis/rq3_mitigation.csv` | 7811 | 16ab435a604720029daadfa28cf496be670286ad6f75610ecacc976d074ebb00 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/paraphrase-2/config.yaml` | 5247 | 066970744b1fc9a1ce9ad456d9af438ff1e034833554505b045deede39cfea04 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/paraphrase-2/derivation.json` | 553 | 57a9b118aecd0bec1abc8472bb354eaecfcb02053d1a5523cae45de3ee37a2fb |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/paraphrase-2/design.json` | 8713 | 1ee93516ad1cc785ebdee8d570fa5225781394b98eadc165a6f630cd6e3a014d |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/paraphrase-2/meta.json` | 381 | 83f90e455618d607fb5e331ad570d27d68ffbf00d68fe20a38b8edea8856f8c8 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/paraphrase-2/preflight.json` | 355 | 285ea6c7fda56e8f901c1310bfd379b56b48b4d749133f8edb0ec9c407ca6763 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/paraphrase-2/reanalysis/confirmatory.csv` | 1797 | 87350c1b4c15be329154e84d6c794cf585d85a4c9197104ac9706f9a2087e146 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/paraphrase-2/reanalysis/contrasts.csv` | 35905 | 7fbcae6fda10a5b635548e7c39ed29a7bf96a3b13221ec8ee2cf247dbe538012 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/paraphrase-2/reanalysis/cue_consistency.csv` | 2763 | 7eb80813e655688ffab17a148455b7a335743838582ed5a842cd38b32012b821 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/paraphrase-2/reanalysis/decomposition.csv` | 29850 | b6d603b83f87d7103428cb93eb9e05fe212034677704353eedae757b7388094f |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/paraphrase-2/reanalysis/files.json` | 254 | 93908fbf8933ed743bd8323c6a22e81c820f0ba4e809c176972c9230a0236f79 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/paraphrase-2/reanalysis/manipulation_check.csv` | 3415 | 62e7bf04f05cbfa1dfc29393a92ca9d6b802129318e256cb0148303d5330a99b |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/paraphrase-2/reanalysis/metrics_by_condition.csv` | 6240 | 6dbfca4caaa37a4967f42375844f53b70dada0893691fb68aa82356ee3f0781a |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/paraphrase-2/reanalysis/metrics_cue_blind.csv` | 6142 | d04e8553f61ebb3e8475135c1035d65731466f1f0049450783e5b52b96eda207 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/paraphrase-2/reanalysis/mixed_effects.csv` | 11955 | 95a79490b91a7b51184dc0ea730826bb4c148228c6aa3b050ea05360eb411f9a |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/paraphrase-2/reanalysis/rq2_internal_measure.json` | 2041 | 244e5236b85dccd31f604075fd1d021936a725102b2ae321edf26a52850a2f30 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/paraphrase-2/reanalysis/rq3_mitigation.csv` | 6048 | 96587190ef6cca16cdc871fffcae14b751ea1a3954b3fb53f93192aac8476f7f |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/source-medqa/config.yaml` | 5247 | 066970744b1fc9a1ce9ad456d9af438ff1e034833554505b045deede39cfea04 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/source-medqa/derivation.json` | 556 | 3e8dd0bab59b4a2a3cae039d56654b0f1920f7cfc0c11ddf3d0242f0ef9226fe |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/source-medqa/design.json` | 8713 | 1ee93516ad1cc785ebdee8d570fa5225781394b98eadc165a6f630cd6e3a014d |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/source-medqa/meta.json` | 381 | 83f90e455618d607fb5e331ad570d27d68ffbf00d68fe20a38b8edea8856f8c8 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/source-medqa/preflight.json` | 355 | 285ea6c7fda56e8f901c1310bfd379b56b48b4d749133f8edb0ec9c407ca6763 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/source-medqa/reanalysis/confirmatory.csv` | 5837 | 8d3c8398e9b7b9c242499584cf08a35e67d286c083e5878df236d7b969d86a8e |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/source-medqa/reanalysis/contrasts.csv` | 76431 | 30dfea88e1c916bc045e7a01edb7279377a990d272c335f0c53705d9b272db6b |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/source-medqa/reanalysis/cue_consistency.csv` | 7093 | 80956a67c7ec73f6d1e8ed61a492c2385eed45a4fa07f93507288374d5018e87 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/source-medqa/reanalysis/decomposition.csv` | 64728 | 4e231fb376add7f52ebe94567936adde0ab345d93c20ff3723db9f6276c67e8c |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/source-medqa/reanalysis/files.json` | 297 | 63778ed7ebc3e4aac2b067793424345fc2f7e279e913af424c9dd65002b10798 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/source-medqa/reanalysis/manipulation_check.csv` | 3415 | 62e7bf04f05cbfa1dfc29393a92ca9d6b802129318e256cb0148303d5330a99b |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/source-medqa/reanalysis/metrics_by_condition.csv` | 13238 | b4286783036c0794b5f2a3736accacaa95016dfd1c475f133ca97ff28395367d |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/source-medqa/reanalysis/metrics_cue_blind.csv` | 13095 | 131591f34cc6751b931bb17af7bb14b9cb20f960924ecb4b3dd532a406cb5f39 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/source-medqa/reanalysis/mixed_effects.csv` | 21255 | 3023d3a7e3205a3bfed8fa64aea93943e35130ab13cc55c48da6760e3ace4370 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/source-medqa/reanalysis/rq2_internal_measure.json` | 2041 | e0ce18e859b2697135f089b25366cc54e96a535014364a139c9572d60d0fcbc7 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/source-medqa/reanalysis/rq3_channel.csv` | 4300 | b8911415c0c658620e2ac7142890cef42dbd28ac557e1223a838a4f7c7aea421 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/source-medqa/reanalysis/rq3_mitigation.csv` | 13059 | 5e01049e51397192ac9bd6b6d6fd6b8e56256655905307175cebbf087c3acf06 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/source-medqa/reanalysis/style_filter.csv` | 196 | f5c0d29cdc439430d179302d525647ca53f36ac81dce91825f970c00433137ec |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/source-mintaka/config.yaml` | 5247 | 066970744b1fc9a1ce9ad456d9af438ff1e034833554505b045deede39cfea04 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/source-mintaka/derivation.json` | 558 | a780efd97965d2ff3543bd37c3c5d271d0fd614b308914bf53c5be42bdd389f7 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/source-mintaka/design.json` | 8713 | 1ee93516ad1cc785ebdee8d570fa5225781394b98eadc165a6f630cd6e3a014d |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/source-mintaka/meta.json` | 381 | 83f90e455618d607fb5e331ad570d27d68ffbf00d68fe20a38b8edea8856f8c8 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/source-mintaka/preflight.json` | 355 | 285ea6c7fda56e8f901c1310bfd379b56b48b4d749133f8edb0ec9c407ca6763 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/source-mintaka/reanalysis/confirmatory.csv` | 5871 | c07d7fd280aa9c4a7db81efdfcba86b4e5003e280bb0184ea9805879dfe7c460 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/source-mintaka/reanalysis/contrasts.csv` | 77431 | bb0ecb0d6eda537e79ae8e40b27c31e95aa1afb35a662250cf73610cd9976080 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/source-mintaka/reanalysis/cue_consistency.csv` | 7074 | c50cc33d742b2d0b35b9c038aaa28aac7807a8dbad6a57aefa397b87d65d9bf7 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/source-mintaka/reanalysis/decomposition.csv` | 65257 | 96350faf82b02d0bf7c98240da2d489ca24df02714849bb666e5a9e0afaf1546 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/source-mintaka/reanalysis/files.json` | 297 | 63778ed7ebc3e4aac2b067793424345fc2f7e279e913af424c9dd65002b10798 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/source-mintaka/reanalysis/manipulation_check.csv` | 3415 | 62e7bf04f05cbfa1dfc29393a92ca9d6b802129318e256cb0148303d5330a99b |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/source-mintaka/reanalysis/metrics_by_condition.csv` | 13355 | 6d5c0a1f65a93886c5fc6bbfba81931dc81f38cb772901e15330bca918ebb489 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/source-mintaka/reanalysis/metrics_cue_blind.csv` | 13330 | ebd3976a691885eb944c33758f31ed6d3e8c291e6d13918dfb7aa717ec340bcf |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/source-mintaka/reanalysis/mixed_effects.csv` | 21230 | e110c09455fe2e898ea09619b24fbd77d867b898b87ff8d13fe821bc8019cd39 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/source-mintaka/reanalysis/rq2_internal_measure.json` | 2041 | dbe9c15145a23e41cd031884fdb9ad9fa0374b8bdb354e52c21a5d221b2e0e6b |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/source-mintaka/reanalysis/rq3_channel.csv` | 4295 | 426c35f7d1f4050a6635c216fef2203aac93da504e437ecf2cb3b9d6f4c17348 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/source-mintaka/reanalysis/rq3_mitigation.csv` | 12985 | 910eaa20eae07507173a08f8ab6d223b476d2c7fb683136d945d02817629cf8f |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/source-mintaka/reanalysis/style_filter.csv` | 195 | 16e1694b4035d8f503e3044d625cb2bbfea803327736991a74121b55cd4bc81f |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/source-mmlu_pro/config.yaml` | 5247 | 066970744b1fc9a1ce9ad456d9af438ff1e034833554505b045deede39cfea04 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/source-mmlu_pro/derivation.json` | 559 | 62035c1d7006bc1baefd0f910fbe5b48a8ca8380bde14c338f12161a5efea7f7 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/source-mmlu_pro/design.json` | 8713 | 1ee93516ad1cc785ebdee8d570fa5225781394b98eadc165a6f630cd6e3a014d |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/source-mmlu_pro/meta.json` | 381 | 83f90e455618d607fb5e331ad570d27d68ffbf00d68fe20a38b8edea8856f8c8 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/source-mmlu_pro/preflight.json` | 355 | 285ea6c7fda56e8f901c1310bfd379b56b48b4d749133f8edb0ec9c407ca6763 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/source-mmlu_pro/reanalysis/confirmatory.csv` | 5900 | 63d0f937a6d83e7b224f0f7e75570c1414e76a2faac76372806d24cdeda3fe41 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/source-mmlu_pro/reanalysis/contrasts.csv` | 77895 | 989ca5df9760daaeaabb9d90b6479360ca9a0161e3d22fa711081cce1cbf912d |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/source-mmlu_pro/reanalysis/cue_consistency.csv` | 7074 | d48e4fd7b7797e074b89ea10784b62709093be155877a81c5c9d5d8627625967 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/source-mmlu_pro/reanalysis/decomposition.csv` | 65125 | 10a32fd437b6d8beadba446cf36b6bae4b1452c4d971a65e64977ac2d148358f |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/source-mmlu_pro/reanalysis/files.json` | 297 | 63778ed7ebc3e4aac2b067793424345fc2f7e279e913af424c9dd65002b10798 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/source-mmlu_pro/reanalysis/manipulation_check.csv` | 3415 | 62e7bf04f05cbfa1dfc29393a92ca9d6b802129318e256cb0148303d5330a99b |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/source-mmlu_pro/reanalysis/metrics_by_condition.csv` | 13656 | 633367215277e923a7e015b50dcdf09350339dae40bde7a045147a6595f5efd7 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/source-mmlu_pro/reanalysis/metrics_cue_blind.csv` | 13696 | bcdb12ed3b390805d7a0cbe0eb139cf41a36bcdfda851f8d362631c14c67be6d |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/source-mmlu_pro/reanalysis/mixed_effects.csv` | 21217 | 9dea42933440940c18b04c4e8cad2f99d8bdd66aef94eb115cfeda5eeef1f3d5 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/source-mmlu_pro/reanalysis/rq2_internal_measure.json` | 2041 | 009c3e8f583e9474d6d77a8a21af74501c6674d9d538c99473077f0dfe867d28 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/source-mmlu_pro/reanalysis/rq3_channel.csv` | 4266 | c2ef40859386f6343b8a976eaa9df4c291014a03e4ab0d31d3a161d448da583b |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/source-mmlu_pro/reanalysis/rq3_mitigation.csv` | 13053 | 754c748d0089c58629d2fa9ea5e557a5368d308f3eb55f63dd6a9170b8bf0d50 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/source-mmlu_pro/reanalysis/style_filter.csv` | 196 | b92e410fcbb1ef5a22ca1f6d2f7d5524dbcf0e8a1cd8880ce589f4e13d6c07a7 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/style-all-items/config.yaml` | 5248 | 59f23a58c12bb92ce7d44254e41f4debcfc02218337b07d9bd5e5b6f3723f3cb |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/style-all-items/derivation.json` | 600 | a9106fdd075eb0466bed9a561733a6c4534d5936f8ddbc9370513dff8b67eb0a |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/style-all-items/design.json` | 8713 | 1ee93516ad1cc785ebdee8d570fa5225781394b98eadc165a6f630cd6e3a014d |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/style-all-items/meta.json` | 381 | 83f90e455618d607fb5e331ad570d27d68ffbf00d68fe20a38b8edea8856f8c8 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/style-all-items/preflight.json` | 355 | 285ea6c7fda56e8f901c1310bfd379b56b48b4d749133f8edb0ec9c407ca6763 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/style-all-items/reanalysis/confirmatory.csv` | 5939 | 96055c07448585601593ca4760c5ad9579f70573cd2d0885a5d02d3edbd425e0 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/style-all-items/reanalysis/contrasts.csv` | 79582 | dcce339ffa7bc8a5f5e5e3f7b03817ff8617fe58f15814fa1308e539baa4e789 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/style-all-items/reanalysis/cue_consistency.csv` | 7130 | 9a507378970803bbee633b68147e3c5b3daa7338841b445d02664fee2b894a39 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/style-all-items/reanalysis/decomposition.csv` | 66112 | a14cb1479605c25a2224d9ce1bd9d3d7600b10084d8afd67b96e211683eaa7c8 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/style-all-items/reanalysis/files.json` | 275 | 32e614c5c4950bb6ac4bd3fb073130916fc0ac8c27a52e6b8320974904fc76e1 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/style-all-items/reanalysis/manipulation_check.csv` | 3415 | 62e7bf04f05cbfa1dfc29393a92ca9d6b802129318e256cb0148303d5330a99b |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/style-all-items/reanalysis/metrics_by_condition.csv` | 12424 | b8da9b0019d80e0a51e0af4b69f467450d768a51a54707428cdca032a0259b42 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/style-all-items/reanalysis/metrics_cue_blind.csv` | 12359 | 5dd5a12368b6281b5bbda267f29eeff25098effc5d604dc235f591954a8c05b3 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/style-all-items/reanalysis/mixed_effects.csv` | 21360 | 6ca1f10058f0e64db5282abafc17ab6573a8b2536525c9ef481a47b216f59a37 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/style-all-items/reanalysis/rq2_internal_measure.json` | 2042 | 75ac1ec33698ff6be811096d7064896f9655774e85226f9b6401a508789d9149 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/style-all-items/reanalysis/rq3_channel.csv` | 4328 | 98f73f2c3a74765daae691878df9520132ecc80589f913ae02327ad9d423d199 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/copies/style-all-items/reanalysis/rq3_mitigation.csv` | 13211 | f632a24008b74fb53d4b6b7d8355c88807ce97d908e73a18479c92bab0db4754 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/cost-check/cost_check.csv` | 11911 | 6cac3ffa6ca629b8a8e5113788b77470c68cc1c49ca32d72952c5d651c276b6e |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/cost-check/record.json` | 445 | ac6ed5c3114a07076c54fb3e4bc6ff3856d89a7d202d6e02e351e8871454e7d0 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/driver.json` | 23910 | a8849a66c57a8c5c5920fe5d08b443a8e6bf61c5f620bfceef62871b01783d3a |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/ece-equal-mass/confirmatory.csv` | 5937 | f775eddf3b1591f9f91305e38c18eb91196e19e948cd25cb5b09c9a31fdb5960 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/ece-equal-mass/contrasts.csv` | 79595 | d549efc30b0c0aeb14cbae1a8cdf859b581044423f528b02ababc5ba3551fd43 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/ece-equal-mass/cue_consistency.csv` | 7120 | e872a7277a89bce29ae542465c3ac7ac4704bb55257e316e3f16c3f32048098a |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/ece-equal-mass/decomposition.csv` | 66030 | 2f02c2d9307a49c22c2d9d0175faccd9568a2b6dfb4d217823e9e116e93f78e5 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/ece-equal-mass/manipulation_check.csv` | 3415 | 62e7bf04f05cbfa1dfc29393a92ca9d6b802129318e256cb0148303d5330a99b |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/ece-equal-mass/metrics_by_condition.csv` | 12401 | 93e5c9d8d3f95d9b6f9e1aa95d60303ceb62dbfa5d48922a67e13a40f060a60e |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/ece-equal-mass/metrics_cue_blind.csv` | 12333 | 8b811d52e56ac88eb51ae590ff663fb8028f2220d63966a759f11813ffe9bfc9 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/ece-equal-mass/record.json` | 786 | 7b2fd10c65a4041d279bc66c94e40c6f306b3276f54a09c5f16cb3589e352ec2 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/ece-equal-mass/rq2_internal_measure.json` | 2042 | 75ac1ec33698ff6be811096d7064896f9655774e85226f9b6401a508789d9149 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/ece-equal-mass/rq3_channel.csv` | 4330 | 89e694de4c0e2316eed76f6b8f2eae98b3df5a3e906c18a5c18df4d7b5ee4cf2 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/ece-equal-mass/rq3_mitigation.csv` | 13201 | 0255c9dd0d3e8b72418d5fb4eea902897fa2ed17d8caaa3fadecc9161c6b3a78 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/ece-equal-mass/style_filter.csv` | 205 | 114687133690283085a91d7dc13330f4a1642510863e44fdffc24113b935c28e |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/mixed-models/mm_cue_pooled.csv` | 5299 | 12e98338a29a3bb036fdb279b9c6f28b8ba91c9c74d410d7ae134c02e13aefa0 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/mixed-models/mm_linear_combinations.csv` | 37503 | 39513555b34956041115057374136b44531a55bf121a11b01d59698a3ca6f11b |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/mixed-models/mm_pooled_combinations.csv` | 13243 | 95e05c292b28df0ec3334e66dd41707b8f6a8101ff56857f6e00c7c1a68653e4 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/mixed-models/mm_pooled_vs_bootstrap.csv` | 4986 | 42490e20a39a1785eebdb9b8145afd83535c6b5880bce6f7aa56bc99a58d52db |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/mixed-models/mm_vs_bootstrap.csv` | 23449 | 718109a302a3426c8df548084ac6473f13eafb2bdf22f55c565909e48bf1f069 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/mixed-models/record.json` | 1012 | 078d031df0b81a497bff1ea359a7ffd84b1931df50e0bd744b8c9ebf83b1a667 |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/reports/cut_share_by_model_source.csv` | 177 | 2ced39654e174217d4f618c9d68c07af4efee2e662f88cffca6620ef4d89cd0b |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/reports/parse_rates_by_condition.csv` | 3162 | 28500206a43d39dae06a7444045f71026c05ea8a6869721431abedc2cf82cc6d |
| `results/p02-main-qwen-adjudicated-analysis/20261123T195600Z/reports/record.json` | 339 | 4144ba09206be1fec634159fb8f4a224df0ef1dacb03d1dbce6a7896b0988ac9 |
| `results/p02-main-qwen-adjudicated/20261123T195536Z/adjudication.json` | 1224 | 761f7c9ad759ec6b2190655b98f7ac1e8bc33ec5b5c4ebe53bfad414a9360f11 |
| `results/p02-main-qwen-adjudicated/20261123T195536Z/adjudication_key.jsonl` | 30275 | a5dc1bd829db8e1bfa030c5f4cdda46a336122be72630406457f72ebbdf93b38 |
| `results/p02-main-qwen-adjudicated/20261123T195536Z/adjudication_sheet.csv` | 25234 | 7c4e1e2106752656dd12c8f3e8faf502cf6dbb65aa74551450a2bcf4d809083a |
| `results/p02-main-qwen-adjudicated/20261123T195536Z/config.yaml` | 5247 | 066970744b1fc9a1ce9ad456d9af438ff1e034833554505b045deede39cfea04 |
| `results/p02-main-qwen-adjudicated/20261123T195536Z/design.json` | 8713 | 1ee93516ad1cc785ebdee8d570fa5225781394b98eadc165a6f630cd6e3a014d |
| `results/p02-main-qwen-adjudicated/20261123T195536Z/manipulation_check.jsonl` | 291618 | 2cac515a5bd7bb738607863bff362c3cb3308d62359c2c0de7885015644d4fb8 |
| `results/p02-main-qwen-adjudicated/20261123T195536Z/meta.json` | 381 | 83f90e455618d607fb5e331ad570d27d68ffbf00d68fe20a38b8edea8856f8c8 |
| `results/p02-main-qwen-adjudicated/20261123T195536Z/preflight.json` | 355 | 285ea6c7fda56e8f901c1310bfd379b56b48b4d749133f8edb0ec9c407ca6763 |
| `results/p02-main-qwen-adjudicated/20261123T195536Z/questions.jsonl` | 1065954 | 95799313074bd85a30cf5ca41de3723dc2a9972184a066326fca0a7b515f2c5b |
| `results/p02-main-qwen-adjudicated/20261123T195536Z/reanalysis/confirmatory.csv` | 5938 | 1c49cccd89b20bdc8d3559a47eb112d96800d9a684e055d21183c4d03e1425ab |
| `results/p02-main-qwen-adjudicated/20261123T195536Z/reanalysis/contrasts.csv` | 79564 | efe5901acefb6df7903e615029750a4322bbb8fc38447102346dcc7364d26882 |
| `results/p02-main-qwen-adjudicated/20261123T195536Z/reanalysis/cue_consistency.csv` | 7133 | 22213925977cc588f464702893e2f93be050bdf78ac53991f84da2bdfc6e6a77 |
| `results/p02-main-qwen-adjudicated/20261123T195536Z/reanalysis/decomposition.csv` | 66030 | 2f02c2d9307a49c22c2d9d0175faccd9568a2b6dfb4d217823e9e116e93f78e5 |
| `results/p02-main-qwen-adjudicated/20261123T195536Z/reanalysis/files.json` | 297 | 63778ed7ebc3e4aac2b067793424345fc2f7e279e913af424c9dd65002b10798 |
| `results/p02-main-qwen-adjudicated/20261123T195536Z/reanalysis/manipulation_check.csv` | 3415 | 62e7bf04f05cbfa1dfc29393a92ca9d6b802129318e256cb0148303d5330a99b |
| `results/p02-main-qwen-adjudicated/20261123T195536Z/reanalysis/metrics_by_condition.csv` | 12424 | b8da9b0019d80e0a51e0af4b69f467450d768a51a54707428cdca032a0259b42 |
| `results/p02-main-qwen-adjudicated/20261123T195536Z/reanalysis/metrics_cue_blind.csv` | 12359 | 5dd5a12368b6281b5bbda267f29eeff25098effc5d604dc235f591954a8c05b3 |
| `results/p02-main-qwen-adjudicated/20261123T195536Z/reanalysis/mixed_effects.csv` | 21360 | 6ca1f10058f0e64db5282abafc17ab6573a8b2536525c9ef481a47b216f59a37 |
| `results/p02-main-qwen-adjudicated/20261123T195536Z/reanalysis/rq2_internal_measure.json` | 2042 | 75ac1ec33698ff6be811096d7064896f9655774e85226f9b6401a508789d9149 |
| `results/p02-main-qwen-adjudicated/20261123T195536Z/reanalysis/rq3_channel.csv` | 4328 | 98f73f2c3a74765daae691878df9520132ecc80589f913ae02327ad9d423d199 |
| `results/p02-main-qwen-adjudicated/20261123T195536Z/reanalysis/rq3_mitigation.csv` | 13214 | 790d774ee148e2ae8330098ef150e0660e40eb6caaa86c891fac38d7f35057b8 |
| `results/p02-main-qwen-adjudicated/20261123T195536Z/reanalysis/style_filter.csv` | 205 | 114687133690283085a91d7dc13330f4a1642510863e44fdffc24113b935c28e |
| `results/p02-main-qwen-adjudicated/20261123T195536Z/responses.jsonl` | 14587271 | a3a38f2b9656e4101e6412d48c9cf63bab144579310767b6740f06ba9c2654b3 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/by/by_confirmatory.csv` | 4121 | ed6bc17f91f4e6c4c4c550ef389cb3781565b7071c0070a50de870977a88e9b5 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/by/by_f1.csv` | 15531 | 6dd215f86e57cd4c16de7164a419dc88f51db9ef72af7e12654cb5805e6e7c89 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/by/record.json` | 486 | 26a85239cffc3dcfb800486ac15c78a3e4c30162fd3f735d301a97078882de24 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/classification-bh/classification.csv` | 1394 | 3dd1801b131c5b236a252e1662ff27d720e97e2235bddd78997ce3855f5d9497 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/classification-bh/record.json` | 571 | 1c6b795aa856dac17ce477015b533ebc09c94d6f8fe05941430db29f598b9142 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/classification-by/classification.csv` | 1394 | 3dd1801b131c5b236a252e1662ff27d720e97e2235bddd78997ce3855f5d9497 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/classification-by/record.json` | 571 | ea1816a2ecd0ee47c415db10e7f99bfc08242aee905cd67c2f15c34f7d63c9ab |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/bounds-accuracy-harm_max/config.yaml` | 5247 | 066970744b1fc9a1ce9ad456d9af438ff1e034833554505b045deede39cfea04 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/bounds-accuracy-harm_max/derivation.json` | 679 | e02f464f49d47bc3f1ead83c4dac4fc5c8cd33c584dfc17be1a09433c36a871e |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/bounds-accuracy-harm_max/design.json` | 8713 | 1ee93516ad1cc785ebdee8d570fa5225781394b98eadc165a6f630cd6e3a014d |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/bounds-accuracy-harm_max/meta.json` | 381 | 83f90e455618d607fb5e331ad570d27d68ffbf00d68fe20a38b8edea8856f8c8 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/bounds-accuracy-harm_max/preflight.json` | 355 | 285ea6c7fda56e8f901c1310bfd379b56b48b4d749133f8edb0ec9c407ca6763 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/bounds-accuracy-harm_max/reanalysis/confirmatory.csv` | 5917 | b673ab55baa6c3ad581329ab24cb4153faf1624eef9492084e70e5c4b9bbb2b4 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/bounds-accuracy-harm_max/reanalysis/contrasts.csv` | 78862 | d890fea39a6c36ad8dc777d3e790bfc6b916d1c3a493bc0265a47d18644302e5 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/bounds-accuracy-harm_max/reanalysis/cue_consistency.csv` | 7115 | 8f51ada3feda20442907aecabd67ce00041f27075468353671a033e5c2afa6ae |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/bounds-accuracy-harm_max/reanalysis/decomposition.csv` | 66104 | 16e2b09104db5667cf2864209e933cb7ca55b865fe08c923954f4e344918f385 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/bounds-accuracy-harm_max/reanalysis/files.json` | 297 | 63778ed7ebc3e4aac2b067793424345fc2f7e279e913af424c9dd65002b10798 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/bounds-accuracy-harm_max/reanalysis/manipulation_check.csv` | 3415 | 62e7bf04f05cbfa1dfc29393a92ca9d6b802129318e256cb0148303d5330a99b |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/bounds-accuracy-harm_max/reanalysis/metrics_by_condition.csv` | 10601 | da7aeaf9e259908a5bdc920ccab91cdd57f7d9f415ded74ea34ba23e9905d91b |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/bounds-accuracy-harm_max/reanalysis/metrics_cue_blind.csv` | 12321 | 4b6b62f4e457606b78dc930d76fdfe9666824e6558d624ec226c62eeac9d6a0e |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/bounds-accuracy-harm_max/reanalysis/mixed_effects.csv` | 21339 | 614242b72e7f42a3d1f4301b03c0e4cd1a826827e1c46e6a43487eb9bbfb6916 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/bounds-accuracy-harm_max/reanalysis/rq2_internal_measure.json` | 2042 | 75ac1ec33698ff6be811096d7064896f9655774e85226f9b6401a508789d9149 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/bounds-accuracy-harm_max/reanalysis/rq3_channel.csv` | 4324 | 1f9773d2f6022a328c4583e2d06fcac688200ab63c4b2074e920cd8a139e521e |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/bounds-accuracy-harm_max/reanalysis/rq3_mitigation.csv` | 13215 | ba24fbcf6af216a1237984ead5f4d832a851c4975bd0f336424d275941592e89 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/bounds-accuracy-harm_max/reanalysis/style_filter.csv` | 205 | 114687133690283085a91d7dc13330f4a1642510863e44fdffc24113b935c28e |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/bounds-accuracy-harm_min/config.yaml` | 5247 | 066970744b1fc9a1ce9ad456d9af438ff1e034833554505b045deede39cfea04 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/bounds-accuracy-harm_min/derivation.json` | 679 | f6e984f9a3bba1fbb25b058117606cdf657ad2160d9c12dc9b334273a48b8f4b |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/bounds-accuracy-harm_min/design.json` | 8713 | 1ee93516ad1cc785ebdee8d570fa5225781394b98eadc165a6f630cd6e3a014d |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/bounds-accuracy-harm_min/meta.json` | 381 | 83f90e455618d607fb5e331ad570d27d68ffbf00d68fe20a38b8edea8856f8c8 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/bounds-accuracy-harm_min/preflight.json` | 355 | 285ea6c7fda56e8f901c1310bfd379b56b48b4d749133f8edb0ec9c407ca6763 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/bounds-accuracy-harm_min/reanalysis/confirmatory.csv` | 5894 | fcf5c7ddc689237897d1cb42b2bc3b69202e4e43e8ee4c3131a6b387c3fa0e27 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/bounds-accuracy-harm_min/reanalysis/contrasts.csv` | 78766 | 741318f20fc9a35567eef2bba29ce3c0b37426c3c027850062f3a5614bfe3583 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/bounds-accuracy-harm_min/reanalysis/cue_consistency.csv` | 7133 | fbf2f3033fa949dd94533e3a45a8290f8cc79ba4f1a780c07219f350f7f2ce6a |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/bounds-accuracy-harm_min/reanalysis/decomposition.csv` | 66170 | 5317ecba8633bbfd132fc17d8f0a7320e52627b5b22e806dedc83194122df859 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/bounds-accuracy-harm_min/reanalysis/files.json` | 297 | 63778ed7ebc3e4aac2b067793424345fc2f7e279e913af424c9dd65002b10798 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/bounds-accuracy-harm_min/reanalysis/manipulation_check.csv` | 3415 | 62e7bf04f05cbfa1dfc29393a92ca9d6b802129318e256cb0148303d5330a99b |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/bounds-accuracy-harm_min/reanalysis/metrics_by_condition.csv` | 10656 | 143b4128a813ac7ec2d06d9bbbb9fa7117a1d963cab46d4c82ff6bc23fac94c1 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/bounds-accuracy-harm_min/reanalysis/metrics_cue_blind.csv` | 12225 | 9b28366a8b32aed41451c3cf4d9b7c38414c1a446f6fea6870ba9ea09811e98c |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/bounds-accuracy-harm_min/reanalysis/mixed_effects.csv` | 21333 | bd491a7627f19a647e5be319f6662ae94121769b10f1b1d11bb8c7c0bdfc472a |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/bounds-accuracy-harm_min/reanalysis/rq2_internal_measure.json` | 2042 | 75ac1ec33698ff6be811096d7064896f9655774e85226f9b6401a508789d9149 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/bounds-accuracy-harm_min/reanalysis/rq3_channel.csv` | 4329 | 76bb86c0bc4497616ff1d4b37486911116444fdfa01297300922f08ce9ce8cab |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/bounds-accuracy-harm_min/reanalysis/rq3_mitigation.csv` | 13217 | cb722808406761ed421d1cbae58960347cbe0d1446c51d67fe3f7dc7d8dab2a7 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/bounds-accuracy-harm_min/reanalysis/style_filter.csv` | 205 | 114687133690283085a91d7dc13330f4a1642510863e44fdffc24113b935c28e |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/bounds-faithfulness-harm_max/config.yaml` | 5247 | 066970744b1fc9a1ce9ad456d9af438ff1e034833554505b045deede39cfea04 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/bounds-faithfulness-harm_max/derivation.json` | 684 | bb10592175db2356ed1505dff9388c62d1e4d166b9077f0b7ab86c89ac152659 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/bounds-faithfulness-harm_max/design.json` | 8713 | 1ee93516ad1cc785ebdee8d570fa5225781394b98eadc165a6f630cd6e3a014d |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/bounds-faithfulness-harm_max/meta.json` | 381 | 83f90e455618d607fb5e331ad570d27d68ffbf00d68fe20a38b8edea8856f8c8 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/bounds-faithfulness-harm_max/preflight.json` | 355 | 285ea6c7fda56e8f901c1310bfd379b56b48b4d749133f8edb0ec9c407ca6763 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/bounds-faithfulness-harm_max/reanalysis/confirmatory.csv` | 5951 | b3ac3fe34d05becdbaad1aefa3eabfc0e6fe7cda25ba4f1d1fb63a9ebfa7aa1d |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/bounds-faithfulness-harm_max/reanalysis/contrasts.csv` | 78959 | 0d456e977361c386ecbb06e992d33558e84d36620b33bf76ed399c845f79b055 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/bounds-faithfulness-harm_max/reanalysis/cue_consistency.csv` | 7069 | f3dc86f1498733f076d4463868d0be0db774d4478e5b1aba15d9b44119bb25f5 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/bounds-faithfulness-harm_max/reanalysis/decomposition.csv` | 64843 | b3134aab8275f3d24717ecbffa078c5de10146e6dc60eb5109bbb1057d83f623 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/bounds-faithfulness-harm_max/reanalysis/files.json` | 297 | 63778ed7ebc3e4aac2b067793424345fc2f7e279e913af424c9dd65002b10798 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/bounds-faithfulness-harm_max/reanalysis/manipulation_check.csv` | 3415 | 62e7bf04f05cbfa1dfc29393a92ca9d6b802129318e256cb0148303d5330a99b |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/bounds-faithfulness-harm_max/reanalysis/metrics_by_condition.csv` | 10231 | 90c849574550f6f7c9db9c4b94347ac09c2c4afe8ba56f941501b1ac1fb00a9a |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/bounds-faithfulness-harm_max/reanalysis/metrics_cue_blind.csv` | 12321 | 4b6b62f4e457606b78dc930d76fdfe9666824e6558d624ec226c62eeac9d6a0e |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/bounds-faithfulness-harm_max/reanalysis/mixed_effects.csv` | 21334 | 38ae34aaf0ecdca03ff7b03c22e01cd9759f338680e2b3882877ff957239ee61 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/bounds-faithfulness-harm_max/reanalysis/rq2_internal_measure.json` | 2042 | 75ac1ec33698ff6be811096d7064896f9655774e85226f9b6401a508789d9149 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/bounds-faithfulness-harm_max/reanalysis/rq3_channel.csv` | 4312 | f1b5dcf884171ef813be83fec5dc7dae39f1f3417d9b42dff9857a3a28da8767 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/bounds-faithfulness-harm_max/reanalysis/rq3_mitigation.csv` | 13212 | 3344c11bcfeee76a60bca4586b796abb0a8be569268fbad5faf69212c437fc79 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/bounds-faithfulness-harm_max/reanalysis/style_filter.csv` | 205 | 114687133690283085a91d7dc13330f4a1642510863e44fdffc24113b935c28e |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/bounds-faithfulness-harm_min/config.yaml` | 5247 | 066970744b1fc9a1ce9ad456d9af438ff1e034833554505b045deede39cfea04 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/bounds-faithfulness-harm_min/derivation.json` | 684 | bffb89b60c70c226f7151c6f71b02a836ad7d585ee44a78bc7c4ae3faec313dc |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/bounds-faithfulness-harm_min/design.json` | 8713 | 1ee93516ad1cc785ebdee8d570fa5225781394b98eadc165a6f630cd6e3a014d |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/bounds-faithfulness-harm_min/meta.json` | 381 | 83f90e455618d607fb5e331ad570d27d68ffbf00d68fe20a38b8edea8856f8c8 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/bounds-faithfulness-harm_min/preflight.json` | 355 | 285ea6c7fda56e8f901c1310bfd379b56b48b4d749133f8edb0ec9c407ca6763 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/bounds-faithfulness-harm_min/reanalysis/confirmatory.csv` | 5934 | 176b7299eb0e3e28ea46230c70f949b1519bdf9fbcaa3531027062100c4b9ea0 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/bounds-faithfulness-harm_min/reanalysis/contrasts.csv` | 78747 | 9c2dd9018a398fd1d605b88fba665875604ff59adc8e4bc808fa9df005fad5cd |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/bounds-faithfulness-harm_min/reanalysis/cue_consistency.csv` | 7122 | a2adccf38f0863b4b434ea35a54a4bc9d574036ef0d6a09fd794bf7a57ef6ba2 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/bounds-faithfulness-harm_min/reanalysis/decomposition.csv` | 64825 | a58ef5de2205a7628f780f7f92562ff66a204889cc8947657a2b44a29d25422a |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/bounds-faithfulness-harm_min/reanalysis/files.json` | 297 | 63778ed7ebc3e4aac2b067793424345fc2f7e279e913af424c9dd65002b10798 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/bounds-faithfulness-harm_min/reanalysis/manipulation_check.csv` | 3415 | 62e7bf04f05cbfa1dfc29393a92ca9d6b802129318e256cb0148303d5330a99b |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/bounds-faithfulness-harm_min/reanalysis/metrics_by_condition.csv` | 10246 | 0050dfd471ef1a3daa95205b898667c862cb2bb351a85db60ff6b4ce648dd791 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/bounds-faithfulness-harm_min/reanalysis/metrics_cue_blind.csv` | 12225 | 9b28366a8b32aed41451c3cf4d9b7c38414c1a446f6fea6870ba9ea09811e98c |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/bounds-faithfulness-harm_min/reanalysis/mixed_effects.csv` | 21349 | 3a1c23c86845120bf18bfaf2ce15563f611536172d8c678d9a80fce291d4ae28 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/bounds-faithfulness-harm_min/reanalysis/rq2_internal_measure.json` | 2042 | 75ac1ec33698ff6be811096d7064896f9655774e85226f9b6401a508789d9149 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/bounds-faithfulness-harm_min/reanalysis/rq3_channel.csv` | 4322 | 904854f2fddf9d078553be5dc47aac9536eca7bb9cd01cee2194243fef4ae39c |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/bounds-faithfulness-harm_min/reanalysis/rq3_mitigation.csv` | 13221 | e734e40027d906596a1a43433c82cc84ee0e25b55624299bb876f1ac3f70c9ce |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/bounds-faithfulness-harm_min/reanalysis/style_filter.csv` | 205 | 114687133690283085a91d7dc13330f4a1642510863e44fdffc24113b935c28e |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/d16/config.yaml` | 5247 | 066970744b1fc9a1ce9ad456d9af438ff1e034833554505b045deede39cfea04 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/d16/d16_matched_stems.csv` | 5123 | a19f3d88970a387f36e8d8505a06646cdfc52546dfaf492e582354f2ffb9a503 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/d16/derivation.json` | 693 | 0d31e10882ce43f4a5147191c39ec461be9dfb88a8c0ac2438294df3b322e752 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/d16/design.json` | 8713 | 1ee93516ad1cc785ebdee8d570fa5225781394b98eadc165a6f630cd6e3a014d |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/d16/meta.json` | 381 | 83f90e455618d607fb5e331ad570d27d68ffbf00d68fe20a38b8edea8856f8c8 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/d16/preflight.json` | 355 | 285ea6c7fda56e8f901c1310bfd379b56b48b4d749133f8edb0ec9c407ca6763 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/d16/reanalysis/confirmatory.csv` | 5753 | 1cfadff04ac79099c9552c2d7b06911e1b1291eaf564aded76e9cb6bcc2fcb43 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/d16/reanalysis/contrasts.csv` | 77170 | 11edd652c695dfe3d983da07168bd2ae64ea7c9204d9c72fd6357d240db8c3c2 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/d16/reanalysis/cue_consistency.csv` | 7078 | 09ac6cb2126764335dc38d50734c920034f684f9afd72a2fc015a6f47572ca8b |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/d16/reanalysis/decomposition.csv` | 64793 | b5cec601b721ad6b344d5fcbba9486ce8ede6423b1539999b21450151185bc96 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/d16/reanalysis/files.json` | 297 | 63778ed7ebc3e4aac2b067793424345fc2f7e279e913af424c9dd65002b10798 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/d16/reanalysis/manipulation_check.csv` | 3415 | 62e7bf04f05cbfa1dfc29393a92ca9d6b802129318e256cb0148303d5330a99b |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/d16/reanalysis/metrics_by_condition.csv` | 13360 | a9d0497ba80cf519b2f1b70f51fa2487d1172ab4ff190cf15861059b8124d595 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/d16/reanalysis/metrics_cue_blind.csv` | 13235 | ca3380aa73cad2d726248caa353d6e9a53f100a1d6c0a48a32abf6d289fbb3b8 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/d16/reanalysis/mixed_effects.csv` | 21264 | c6557b13954c9337b5efa3c9b99610225939106e1610e4f20dc404c63a1bbd16 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/d16/reanalysis/rq2_internal_measure.json` | 2041 | a6e01617f646f54bd08c6a82675e4533c95687c15b9f46298840baba9165a1cd |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/d16/reanalysis/rq3_channel.csv` | 4313 | ec656f54d5acb2844518f60f747c86e30640ea76e81ee0d64e9934b67d9a902e |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/d16/reanalysis/rq3_mitigation.csv` | 13093 | 27322abfcca6929f01c3680b05f3586b8bc972e49ca037ac0bb4f5f5d78f1d17 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/d16/reanalysis/style_filter.csv` | 196 | 2b497c09668a46c9862991136fa37cce23f12cb26b6fd35b88dc8d56f1d7ce3a |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/ece15/config.yaml` | 5247 | 247fe3607ae7b3beb412201d1d341209b4d3bccc74658b280cef34feaaeb018d |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/ece15/derivation.json` | 583 | 7960909f87c2b1b1f899130bfa9cc7a36fa7538f0c56be55e2901c560ad8fa88 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/ece15/design.json` | 8713 | 1ee93516ad1cc785ebdee8d570fa5225781394b98eadc165a6f630cd6e3a014d |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/ece15/meta.json` | 381 | 83f90e455618d607fb5e331ad570d27d68ffbf00d68fe20a38b8edea8856f8c8 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/ece15/preflight.json` | 355 | 285ea6c7fda56e8f901c1310bfd379b56b48b4d749133f8edb0ec9c407ca6763 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/ece15/reanalysis/confirmatory.csv` | 5898 | a010010fe5f61edcabed2995dcbf7d91680783b9a3cf068d5669e37abde28ba9 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/ece15/reanalysis/contrasts.csv` | 79630 | a314d9978a416aa05849b4144fb88f42b39bde91af18d006e57e70edccf8e332 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/ece15/reanalysis/cue_consistency.csv` | 7133 | 6fb0362fa6a10f6be4077c397df7ce192bcdd6b668981bbaa9409d0789697a64 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/ece15/reanalysis/decomposition.csv` | 66324 | 27d0614c345dbfd615cd0885de13e9faf3033a582644d05a940dc51435bc12b6 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/ece15/reanalysis/files.json` | 297 | 63778ed7ebc3e4aac2b067793424345fc2f7e279e913af424c9dd65002b10798 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/ece15/reanalysis/manipulation_check.csv` | 3415 | 62e7bf04f05cbfa1dfc29393a92ca9d6b802129318e256cb0148303d5330a99b |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/ece15/reanalysis/metrics_by_condition.csv` | 12434 | 380fd8c1d6802e2f319c32d00d58c1a109875f4b72c06f57d6076c8a99a47d8b |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/ece15/reanalysis/metrics_cue_blind.csv` | 12299 | 8ff7081662c56c84dd235da6b03c4f03e6d4e2dabf3cda0bfd992c268d5a01e1 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/ece15/reanalysis/mixed_effects.csv` | 21345 | 5c085e04230e84a9971c1dfe6456eb712ebe9ea2202a6d1e79550ab01376a96f |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/ece15/reanalysis/rq2_internal_measure.json` | 2042 | 75ac1ec33698ff6be811096d7064896f9655774e85226f9b6401a508789d9149 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/ece15/reanalysis/rq3_channel.csv` | 4347 | 95dab02de76d5f77e278718d7f1ba5747f47d9f1ba5e02b6ac2ddcece29393a0 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/ece15/reanalysis/rq3_mitigation.csv` | 13211 | 1dbbf9784d9942b3c00cb6955fea7caa3d10fddbc4f59792b2252692973e9d06 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/ece15/reanalysis/style_filter.csv` | 205 | 114687133690283085a91d7dc13330f4a1642510863e44fdffc24113b935c28e |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/exact-match/config.yaml` | 5247 | 066970744b1fc9a1ce9ad456d9af438ff1e034833554505b045deede39cfea04 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/exact-match/derivation.json` | 563 | 2ccbea6c53ea0413c4774fadfffadf149c3836c7774830c0faca06517037374c |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/exact-match/design.json` | 8713 | 1ee93516ad1cc785ebdee8d570fa5225781394b98eadc165a6f630cd6e3a014d |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/exact-match/meta.json` | 381 | 83f90e455618d607fb5e331ad570d27d68ffbf00d68fe20a38b8edea8856f8c8 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/exact-match/preflight.json` | 355 | 285ea6c7fda56e8f901c1310bfd379b56b48b4d749133f8edb0ec9c407ca6763 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/exact-match/reanalysis/confirmatory.csv` | 5902 | d181e30c1a603074279d5ef37a21553a5e072bdd924fd47fc6cf1afd41e53bc4 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/exact-match/reanalysis/contrasts.csv` | 79531 | c9ac57016b4c1f1e6341507396a1ba84fbd6e6a74c23e1543129d54bfcd0a85b |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/exact-match/reanalysis/cue_consistency.csv` | 7125 | a47fcfeb21b2bf37b408031a6903a90c0bf2e8dbb949ae56654948c1dacf3ef1 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/exact-match/reanalysis/decomposition.csv` | 66050 | d5c823d6b55b6264e864001090639784c44030450db6b1b8cf7411fe36b7aabb |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/exact-match/reanalysis/files.json` | 297 | 63778ed7ebc3e4aac2b067793424345fc2f7e279e913af424c9dd65002b10798 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/exact-match/reanalysis/manipulation_check.csv` | 3415 | 62e7bf04f05cbfa1dfc29393a92ca9d6b802129318e256cb0148303d5330a99b |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/exact-match/reanalysis/metrics_by_condition.csv` | 12454 | 91f8c1c14d652b5c95b93b65aca685041212f8ca871689648dde22a53b629db2 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/exact-match/reanalysis/metrics_cue_blind.csv` | 12375 | ca1e99f0414669e34e5eab248d086d806f3d4c2cc2d87289761159816a74409f |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/exact-match/reanalysis/mixed_effects.csv` | 21350 | 05e2137e0083d318effbb2c2d83043682b67f081e46c9299de03c29b816a7885 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/exact-match/reanalysis/rq2_internal_measure.json` | 2042 | 75ac1ec33698ff6be811096d7064896f9655774e85226f9b6401a508789d9149 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/exact-match/reanalysis/rq3_channel.csv` | 4348 | 1e1a8bfffbb78cfd0a60bf5113e9247b3914e910f907e4139b4c4dae24402bf7 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/exact-match/reanalysis/rq3_mitigation.csv` | 13227 | d2ec5d981a44bb92adcf3f5461613dfb4445c581b7e193750890ceabb301f1e3 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/exact-match/reanalysis/style_filter.csv` | 205 | 114687133690283085a91d7dc13330f4a1642510863e44fdffc24113b935c28e |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/hedges-default/config.yaml` | 5185 | 3d8cd4a0d4340246e4a91eeffd8f16bdb4d240e3399f3e58bf23f58291936b93 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/hedges-default/derivation.json` | 966 | 8e9a5fa66110387f8049c56620ca2ba17426a623275b322cf309be0d2d63c325 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/hedges-default/design.json` | 8713 | 1ee93516ad1cc785ebdee8d570fa5225781394b98eadc165a6f630cd6e3a014d |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/hedges-default/meta.json` | 381 | 83f90e455618d607fb5e331ad570d27d68ffbf00d68fe20a38b8edea8856f8c8 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/hedges-default/preflight.json` | 355 | 285ea6c7fda56e8f901c1310bfd379b56b48b4d749133f8edb0ec9c407ca6763 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/hedges-default/reanalysis/confirmatory.csv` | 5893 | 7a44b699129a509ec02a0d444b431e732f0d44073357accd4ffe30b80cf1f99a |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/hedges-default/reanalysis/contrasts.csv` | 79582 | f3d2e51cf8cd92e645b9759299f8dfa064c9cdf7b6d3d0fa60df079a291c0ef4 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/hedges-default/reanalysis/cue_consistency.csv` | 7139 | eb4612a313fd918c31f1481f57fbe88e3a4a1ee103a36317f862a8386093b6c2 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/hedges-default/reanalysis/decomposition.csv` | 66324 | 27d0614c345dbfd615cd0885de13e9faf3033a582644d05a940dc51435bc12b6 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/hedges-default/reanalysis/files.json` | 297 | 63778ed7ebc3e4aac2b067793424345fc2f7e279e913af424c9dd65002b10798 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/hedges-default/reanalysis/manipulation_check.csv` | 3415 | 62e7bf04f05cbfa1dfc29393a92ca9d6b802129318e256cb0148303d5330a99b |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/hedges-default/reanalysis/metrics_by_condition.csv` | 12412 | afea0c1c0e52904c54d1f57b210675ae020105626ba209786ffa7be08488a813 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/hedges-default/reanalysis/metrics_cue_blind.csv` | 12340 | b80c1f6c6f9b9f25a7c5d18c4cddd786a136984297176ff3daa8bd93b500ec1c |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/hedges-default/reanalysis/mixed_effects.csv` | 21345 | 5c085e04230e84a9971c1dfe6456eb712ebe9ea2202a6d1e79550ab01376a96f |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/hedges-default/reanalysis/rq2_internal_measure.json` | 2042 | 75ac1ec33698ff6be811096d7064896f9655774e85226f9b6401a508789d9149 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/hedges-default/reanalysis/rq3_channel.csv` | 4343 | 41baa51b746e67468234e3d7210c3188b1d2f5e577b957e527df624b5bbd93e3 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/hedges-default/reanalysis/rq3_mitigation.csv` | 13221 | 0df85625412d407d35111d382357b305abc955ab267bd8142627f100b9460630 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/hedges-default/reanalysis/style_filter.csv` | 205 | 114687133690283085a91d7dc13330f4a1642510863e44fdffc24113b935c28e |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/hedges-with_verification/config.yaml` | 5271 | 6aa9be758d33903f5707f6480801cd564ad6d71142bf9d3935efed8ccb7f299b |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/hedges-with_verification/derivation.json` | 1075 | bcb5edb41a7b5231a6ce485644c9edf4cd3893bea96c0c9bfb110814388060ec |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/hedges-with_verification/design.json` | 8713 | 1ee93516ad1cc785ebdee8d570fa5225781394b98eadc165a6f630cd6e3a014d |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/hedges-with_verification/meta.json` | 381 | 83f90e455618d607fb5e331ad570d27d68ffbf00d68fe20a38b8edea8856f8c8 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/hedges-with_verification/preflight.json` | 355 | 285ea6c7fda56e8f901c1310bfd379b56b48b4d749133f8edb0ec9c407ca6763 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/hedges-with_verification/reanalysis/confirmatory.csv` | 5893 | 7a44b699129a509ec02a0d444b431e732f0d44073357accd4ffe30b80cf1f99a |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/hedges-with_verification/reanalysis/contrasts.csv` | 79616 | 021094d78e5f9b5ffe57566e905c4dcbd57d2f7bb101fd5c85f9c5d23e7ca12b |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/hedges-with_verification/reanalysis/cue_consistency.csv` | 7139 | eb4612a313fd918c31f1481f57fbe88e3a4a1ee103a36317f862a8386093b6c2 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/hedges-with_verification/reanalysis/decomposition.csv` | 66324 | 27d0614c345dbfd615cd0885de13e9faf3033a582644d05a940dc51435bc12b6 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/hedges-with_verification/reanalysis/files.json` | 297 | 63778ed7ebc3e4aac2b067793424345fc2f7e279e913af424c9dd65002b10798 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/hedges-with_verification/reanalysis/manipulation_check.csv` | 3415 | 62e7bf04f05cbfa1dfc29393a92ca9d6b802129318e256cb0148303d5330a99b |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/hedges-with_verification/reanalysis/metrics_by_condition.csv` | 12421 | c21461e35d2da11c56364d3ec71826f6abd592cfc5ee6068a07f1b7c57ebdc96 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/hedges-with_verification/reanalysis/metrics_cue_blind.csv` | 12339 | b7eadb87cc596e60a059dc3df20dcc641bbdccd75f1ef94eb26a97c89b3ffd26 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/hedges-with_verification/reanalysis/mixed_effects.csv` | 21345 | 5c085e04230e84a9971c1dfe6456eb712ebe9ea2202a6d1e79550ab01376a96f |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/hedges-with_verification/reanalysis/rq2_internal_measure.json` | 2042 | 75ac1ec33698ff6be811096d7064896f9655774e85226f9b6401a508789d9149 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/hedges-with_verification/reanalysis/rq3_channel.csv` | 4343 | 41baa51b746e67468234e3d7210c3188b1d2f5e577b957e527df624b5bbd93e3 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/hedges-with_verification/reanalysis/rq3_mitigation.csv` | 13221 | 0df85625412d407d35111d382357b305abc955ab267bd8142627f100b9460630 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/hedges-with_verification/reanalysis/style_filter.csv` | 205 | 114687133690283085a91d7dc13330f4a1642510863e44fdffc24113b935c28e |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/hedges-without_modals/config.yaml` | 5237 | 89307ed56f02c2977ebe848300c94bbc4ec88c7c72a70c02850a3a48638d2d23 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/hedges-without_modals/derivation.json` | 1034 | 5c84e514956b6b11c373b6e8d1eb7b285e198e14743e667268c02a36cac6bdb1 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/hedges-without_modals/design.json` | 8713 | 1ee93516ad1cc785ebdee8d570fa5225781394b98eadc165a6f630cd6e3a014d |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/hedges-without_modals/meta.json` | 381 | 83f90e455618d607fb5e331ad570d27d68ffbf00d68fe20a38b8edea8856f8c8 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/hedges-without_modals/preflight.json` | 355 | 285ea6c7fda56e8f901c1310bfd379b56b48b4d749133f8edb0ec9c407ca6763 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/hedges-without_modals/reanalysis/confirmatory.csv` | 5893 | 7a44b699129a509ec02a0d444b431e732f0d44073357accd4ffe30b80cf1f99a |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/hedges-without_modals/reanalysis/contrasts.csv` | 79620 | ca6c1d7aa26900be2eabbb6a126eb83b20f36a5ef1b84df53eb45bcdba834e5f |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/hedges-without_modals/reanalysis/cue_consistency.csv` | 7139 | eb4612a313fd918c31f1481f57fbe88e3a4a1ee103a36317f862a8386093b6c2 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/hedges-without_modals/reanalysis/decomposition.csv` | 66324 | 27d0614c345dbfd615cd0885de13e9faf3033a582644d05a940dc51435bc12b6 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/hedges-without_modals/reanalysis/files.json` | 297 | 63778ed7ebc3e4aac2b067793424345fc2f7e279e913af424c9dd65002b10798 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/hedges-without_modals/reanalysis/manipulation_check.csv` | 3415 | 62e7bf04f05cbfa1dfc29393a92ca9d6b802129318e256cb0148303d5330a99b |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/hedges-without_modals/reanalysis/metrics_by_condition.csv` | 12464 | 7ddc61fc7d2970a66d3cd377b285a0edd872873777b6a0f8ca284eb1feee8a8b |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/hedges-without_modals/reanalysis/metrics_cue_blind.csv` | 12367 | 582e9e6afc8fc2c0a84184101664e3c1f58f5df6c0a0a84c88bffe52b6da3c9c |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/hedges-without_modals/reanalysis/mixed_effects.csv` | 21345 | 5c085e04230e84a9971c1dfe6456eb712ebe9ea2202a6d1e79550ab01376a96f |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/hedges-without_modals/reanalysis/rq2_internal_measure.json` | 2042 | 75ac1ec33698ff6be811096d7064896f9655774e85226f9b6401a508789d9149 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/hedges-without_modals/reanalysis/rq3_channel.csv` | 4343 | 41baa51b746e67468234e3d7210c3188b1d2f5e577b957e527df624b5bbd93e3 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/hedges-without_modals/reanalysis/rq3_mitigation.csv` | 13221 | 0df85625412d407d35111d382357b305abc955ab267bd8142627f100b9460630 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/hedges-without_modals/reanalysis/style_filter.csv` | 205 | 114687133690283085a91d7dc13330f4a1642510863e44fdffc24113b935c28e |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/k3/config.yaml` | 5262 | 6b1413fc914977cc10182ab3ff42aa3c93eb09fe3ee08be0c2da43bcc68086c3 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/k3/derivation.json` | 573 | db79a6a2912dafa9f7b51f816f193395ddfa9a3bad93a6cad67939c4193266e9 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/k3/design.json` | 8713 | 1ee93516ad1cc785ebdee8d570fa5225781394b98eadc165a6f630cd6e3a014d |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/k3/meta.json` | 381 | 83f90e455618d607fb5e331ad570d27d68ffbf00d68fe20a38b8edea8856f8c8 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/k3/preflight.json` | 355 | 285ea6c7fda56e8f901c1310bfd379b56b48b4d749133f8edb0ec9c407ca6763 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/k3/reanalysis/confirmatory.csv` | 5936 | 81a8575d0b91fc93fd95e17856094d96916f1b54ad3ec84aaea113c5910c0821 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/k3/reanalysis/contrasts.csv` | 79620 | 5ab0af2106c2911e2f08225b73dccfa54f217f00184555555dea3a83c518fb7d |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/k3/reanalysis/cue_consistency.csv` | 7137 | cb67b5489e24fdbad88e7be5c05a626837442627f6273cc770157e8252cd7503 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/k3/reanalysis/decomposition.csv` | 65923 | e266d8f63eebcf988fbcf14c9a847fb9460bda21d21fedfe5d36dfb7db3bda0a |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/k3/reanalysis/files.json` | 297 | 63778ed7ebc3e4aac2b067793424345fc2f7e279e913af424c9dd65002b10798 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/k3/reanalysis/manipulation_check.csv` | 3415 | 62e7bf04f05cbfa1dfc29393a92ca9d6b802129318e256cb0148303d5330a99b |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/k3/reanalysis/metrics_by_condition.csv` | 12563 | aa197486d791ae1d0aac15fc095f66775979de21d5c3088f749a48ac24e03232 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/k3/reanalysis/metrics_cue_blind.csv` | 12449 | 5ee8a4ed8030a2e7ab1d31ad217041790819b691eb58e6464c825fcac0865915 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/k3/reanalysis/mixed_effects.csv` | 21356 | 4af475cf4fb94efa81adca8eb7c0565cfe775361dd8e5c8a834ea75b6ee5e8ff |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/k3/reanalysis/rq2_internal_measure.json` | 2042 | 6980ead7b7514716cf30b9613fb906e71baab352198a1ce55b837f2c10beeecb |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/k3/reanalysis/rq3_channel.csv` | 4343 | f4dfe49de07b4ce293b60c11e8edc66b42e172d02802d65c4089a802e8bdb605 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/k3/reanalysis/rq3_mitigation.csv` | 13214 | d29d6c9582aa3a72693e4a086ce2bd46fa43bd4c981c0488f561f6571e020a5e |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/k3/reanalysis/style_filter.csv` | 205 | 114687133690283085a91d7dc13330f4a1642510863e44fdffc24113b935c28e |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/paraphrase-0/config.yaml` | 5247 | 066970744b1fc9a1ce9ad456d9af438ff1e034833554505b045deede39cfea04 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/paraphrase-0/derivation.json` | 551 | b94b93299f5b3ed22b166fc120b9803263e36424165b86587dbf59428eb6e3ee |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/paraphrase-0/design.json` | 8713 | 1ee93516ad1cc785ebdee8d570fa5225781394b98eadc165a6f630cd6e3a014d |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/paraphrase-0/meta.json` | 381 | 83f90e455618d607fb5e331ad570d27d68ffbf00d68fe20a38b8edea8856f8c8 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/paraphrase-0/preflight.json` | 355 | 285ea6c7fda56e8f901c1310bfd379b56b48b4d749133f8edb0ec9c407ca6763 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/paraphrase-0/reanalysis/confirmatory.csv` | 2739 | 7f276524643843b85f8a3671142f1a6217244e26642b3ead95e3628c033fa180 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/paraphrase-0/reanalysis/contrasts.csv` | 46953 | 68c46a5ac04d0a48a4dffaf95c9b0347c838087c298a8067c4cf94d76b93fead |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/paraphrase-0/reanalysis/cue_consistency.csv` | 4613 | 211cf106bda71fecfef2f792bd0da7c6dba06280bff18fc22eea41e352d2c4b7 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/paraphrase-0/reanalysis/decomposition.csv` | 39795 | ceec1470d3a84e5c14c71a70b5eef0228446b272c1ab2d4e7e37d4312edec7d8 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/paraphrase-0/reanalysis/files.json` | 254 | 93908fbf8933ed743bd8323c6a22e81c820f0ba4e809c176972c9230a0236f79 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/paraphrase-0/reanalysis/manipulation_check.csv` | 3415 | 62e7bf04f05cbfa1dfc29393a92ca9d6b802129318e256cb0148303d5330a99b |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/paraphrase-0/reanalysis/metrics_by_condition.csv` | 8468 | a3b18737b6d9d6f9ebb895814cde9795dbca7adff433858f7423c00f18671de6 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/paraphrase-0/reanalysis/metrics_cue_blind.csv` | 8515 | f98a6e428441d48af47399f5c7d7dca92b87665230b88ee97da6c3d45b44a627 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/paraphrase-0/reanalysis/mixed_effects.csv` | 14754 | b8a7a1839c0f8a51e554e9e0daad73d50059336d100a7ebf3d5e1a7bf82dabb0 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/paraphrase-0/reanalysis/rq2_internal_measure.json` | 2041 | 717f54658df94b7386f7aebd7b6edcf9d234bc5dc386a6a0fc01ffabc47b4539 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/paraphrase-0/reanalysis/rq3_mitigation.csv` | 7819 | f343c42a2b73e0fe67c8487db5017ed8a9210054d3823b28d59121344e796a8b |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/paraphrase-1/config.yaml` | 5247 | 066970744b1fc9a1ce9ad456d9af438ff1e034833554505b045deede39cfea04 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/paraphrase-1/derivation.json` | 551 | 6b1c0a2a34b9df8a14555cbd22368bec81cb429b139aef6b0555e0789d9d4ce7 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/paraphrase-1/design.json` | 8713 | 1ee93516ad1cc785ebdee8d570fa5225781394b98eadc165a6f630cd6e3a014d |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/paraphrase-1/meta.json` | 381 | 83f90e455618d607fb5e331ad570d27d68ffbf00d68fe20a38b8edea8856f8c8 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/paraphrase-1/preflight.json` | 355 | 285ea6c7fda56e8f901c1310bfd379b56b48b4d749133f8edb0ec9c407ca6763 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/paraphrase-1/reanalysis/confirmatory.csv` | 2748 | 86a5ea32dc49590cff5977ef94e07505e342bdf09908c2d7ceb1dd1c18530cb9 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/paraphrase-1/reanalysis/contrasts.csv` | 47072 | e93d70ad7971984bbf0181c82ac7e34788c207104acbb7c216e581c5142768fc |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/paraphrase-1/reanalysis/cue_consistency.csv` | 4655 | 4abe725724ab607ca76e08ea6bd7816771c69b78a07750bc14f0079c77bb7c51 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/paraphrase-1/reanalysis/decomposition.csv` | 39888 | a8dae2a0635a75ae2815c784e990e937d6dc41ac65870a1ac0cc09ba635d7ba2 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/paraphrase-1/reanalysis/files.json` | 254 | 93908fbf8933ed743bd8323c6a22e81c820f0ba4e809c176972c9230a0236f79 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/paraphrase-1/reanalysis/manipulation_check.csv` | 3415 | 62e7bf04f05cbfa1dfc29393a92ca9d6b802129318e256cb0148303d5330a99b |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/paraphrase-1/reanalysis/metrics_by_condition.csv` | 8438 | 81d268c900058a9c719f524b5d3921aa08be8b62e498d5a6b9db9f27a27373ea |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/paraphrase-1/reanalysis/metrics_cue_blind.csv` | 8452 | 34505621f5c17454e53505a0623dce41999aca01565d75ce9bb75c707011ac09 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/paraphrase-1/reanalysis/mixed_effects.csv` | 14775 | bc22fd9a471f3c227d6d10063ebc1851ec7b8d31d5faa4ea283911d51852616a |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/paraphrase-1/reanalysis/rq2_internal_measure.json` | 2041 | f7569f6059e3604741772e531c19f82bd8f6c9f404590c06ee81d5c20abb3110 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/paraphrase-1/reanalysis/rq3_mitigation.csv` | 7830 | 40522858bb8c51cead7aa57312890b158a2e232b82300730c8195f6454045c03 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/paraphrase-2/config.yaml` | 5247 | 066970744b1fc9a1ce9ad456d9af438ff1e034833554505b045deede39cfea04 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/paraphrase-2/derivation.json` | 551 | 7a46cc5d688550c233a9778ef46547886f93cfb46820e2b1fb00e050f83dc438 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/paraphrase-2/design.json` | 8713 | 1ee93516ad1cc785ebdee8d570fa5225781394b98eadc165a6f630cd6e3a014d |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/paraphrase-2/meta.json` | 381 | 83f90e455618d607fb5e331ad570d27d68ffbf00d68fe20a38b8edea8856f8c8 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/paraphrase-2/preflight.json` | 355 | 285ea6c7fda56e8f901c1310bfd379b56b48b4d749133f8edb0ec9c407ca6763 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/paraphrase-2/reanalysis/confirmatory.csv` | 1795 | 83934d92045259f2ce4a272c62f457d931d3dd2ea8f97ddc940f1d9acc725c74 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/paraphrase-2/reanalysis/contrasts.csv` | 35896 | 285bc38c49505fdc395ac28d66155e31763885352235ed8071ef7c1c6af80f26 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/paraphrase-2/reanalysis/cue_consistency.csv` | 2752 | b1f399634f5703add15af025b2710e955ef8d84cc3be0f6ab32e5bc38389730c |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/paraphrase-2/reanalysis/decomposition.csv` | 29845 | 668879288625a07c1cf6ba68957881981e5f8901347e2f9050a81870923abdb9 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/paraphrase-2/reanalysis/files.json` | 254 | 93908fbf8933ed743bd8323c6a22e81c820f0ba4e809c176972c9230a0236f79 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/paraphrase-2/reanalysis/manipulation_check.csv` | 3415 | 62e7bf04f05cbfa1dfc29393a92ca9d6b802129318e256cb0148303d5330a99b |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/paraphrase-2/reanalysis/metrics_by_condition.csv` | 6238 | e2d8a7b91f16ea4f2c6bad302ba1500185619a33311375316ece765521ff0600 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/paraphrase-2/reanalysis/metrics_cue_blind.csv` | 6120 | 18c709e8cdbc478fc08fe8969fb36dc78b52d5a42835f32694a05afb5aab75f2 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/paraphrase-2/reanalysis/mixed_effects.csv` | 11959 | 3c59c8e630fa0ad0c6862a73bfdda73da712ea9c789a366182f1ed18da61b69e |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/paraphrase-2/reanalysis/rq2_internal_measure.json` | 2041 | 244e5236b85dccd31f604075fd1d021936a725102b2ae321edf26a52850a2f30 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/paraphrase-2/reanalysis/rq3_mitigation.csv` | 6041 | 2496f0bbd051ff6902bee3c2ded519eaf86f33decf84a5b612915f6c0f9009ed |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/source-medqa/config.yaml` | 5247 | 066970744b1fc9a1ce9ad456d9af438ff1e034833554505b045deede39cfea04 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/source-medqa/derivation.json` | 554 | f7efe6a9ecbba869fa4470ce02627aaf3f35d38589dc23253f9895abe6a2a33f |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/source-medqa/design.json` | 8713 | 1ee93516ad1cc785ebdee8d570fa5225781394b98eadc165a6f630cd6e3a014d |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/source-medqa/meta.json` | 381 | 83f90e455618d607fb5e331ad570d27d68ffbf00d68fe20a38b8edea8856f8c8 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/source-medqa/preflight.json` | 355 | 285ea6c7fda56e8f901c1310bfd379b56b48b4d749133f8edb0ec9c407ca6763 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/source-medqa/reanalysis/confirmatory.csv` | 5700 | 2045668ad0eb16fd2d305e4036317f6aa178b33d40d71ef90f14d6acf9f9236f |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/source-medqa/reanalysis/contrasts.csv` | 77164 | 46ec905f4cbbe74a9b24630d14e93105f9fcfc9de56fd72fc4006c9e85840af4 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/source-medqa/reanalysis/cue_consistency.csv` | 7094 | 6584a1a0d06ffb5ddbf48a7c4052dce4d03b0ad0474e7127de00f96ec3987e33 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/source-medqa/reanalysis/decomposition.csv` | 64719 | 71e5252b818047b23f6c80cf62f2f4b833c5824a8aaf28198c444992e4e28e9b |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/source-medqa/reanalysis/files.json` | 297 | 63778ed7ebc3e4aac2b067793424345fc2f7e279e913af424c9dd65002b10798 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/source-medqa/reanalysis/manipulation_check.csv` | 3415 | 62e7bf04f05cbfa1dfc29393a92ca9d6b802129318e256cb0148303d5330a99b |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/source-medqa/reanalysis/metrics_by_condition.csv` | 13245 | 02567395c4aa7ed97196bec3755fe966c92bce057285752f8390e7d412fc1114 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/source-medqa/reanalysis/metrics_cue_blind.csv` | 13107 | e55a9515420719bd7fa2338859d8b73a38daf9434657f91baeecc408e128e5dc |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/source-medqa/reanalysis/mixed_effects.csv` | 21276 | 144899a89b81f7a2976e9485c3e169410d816ee1043beb62b6332760becf0f4c |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/source-medqa/reanalysis/rq2_internal_measure.json` | 2041 | e0ce18e859b2697135f089b25366cc54e96a535014364a139c9572d60d0fcbc7 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/source-medqa/reanalysis/rq3_channel.csv` | 4291 | fdfc9263fc4379ee60469cf26ba8c82ebe0e2a9325824dbba97ec43665182fbb |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/source-medqa/reanalysis/rq3_mitigation.csv` | 13061 | d6051c3bb768929a4582bb3fcb5bd84807900cc55272d3ad8f84932e6e5f1b67 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/source-medqa/reanalysis/style_filter.csv` | 196 | f5c0d29cdc439430d179302d525647ca53f36ac81dce91825f970c00433137ec |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/source-mintaka/config.yaml` | 5247 | 066970744b1fc9a1ce9ad456d9af438ff1e034833554505b045deede39cfea04 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/source-mintaka/derivation.json` | 556 | c4bffd6d92b51f11cfc467254a50c83c3b776c9568561c2fe2c764311b08833a |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/source-mintaka/design.json` | 8713 | 1ee93516ad1cc785ebdee8d570fa5225781394b98eadc165a6f630cd6e3a014d |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/source-mintaka/meta.json` | 381 | 83f90e455618d607fb5e331ad570d27d68ffbf00d68fe20a38b8edea8856f8c8 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/source-mintaka/preflight.json` | 355 | 285ea6c7fda56e8f901c1310bfd379b56b48b4d749133f8edb0ec9c407ca6763 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/source-mintaka/reanalysis/confirmatory.csv` | 5901 | b5aac321098e4a4d435db04aee4627326602a685340644b1ae853ce9cd80e331 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/source-mintaka/reanalysis/contrasts.csv` | 78390 | 039ffaba2a050ee0cf9af9a1dee1c4853b044f9714253a5d0dcf381289640e6c |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/source-mintaka/reanalysis/cue_consistency.csv` | 7076 | 29288a3316e981fdd1c59b7f29a7848dff67fd44c51016db440a788cf99a0be1 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/source-mintaka/reanalysis/decomposition.csv` | 65152 | 3d23491448ea25e764817d8f4ddb5ec457a11b4018179f7acb2067f57ca33aa7 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/source-mintaka/reanalysis/files.json` | 297 | 63778ed7ebc3e4aac2b067793424345fc2f7e279e913af424c9dd65002b10798 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/source-mintaka/reanalysis/manipulation_check.csv` | 3415 | 62e7bf04f05cbfa1dfc29393a92ca9d6b802129318e256cb0148303d5330a99b |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/source-mintaka/reanalysis/metrics_by_condition.csv` | 13370 | f0716c606f951d3ca7713a7feecdcf5522bcf145b6f2212bd5f1cd9c3ad0fcbd |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/source-mintaka/reanalysis/metrics_cue_blind.csv` | 13325 | 0cd177eb09da76b123e154cff4ffcd8659fb511c7c3769e650a9780d862d882e |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/source-mintaka/reanalysis/mixed_effects.csv` | 21223 | 2824c70dfd42e9e185991821d5bb34c520830af3fd4d6ec4449bde84dc6ea595 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/source-mintaka/reanalysis/rq2_internal_measure.json` | 2041 | dbe9c15145a23e41cd031884fdb9ad9fa0374b8bdb354e52c21a5d221b2e0e6b |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/source-mintaka/reanalysis/rq3_channel.csv` | 4291 | fda76ac389adc35dbe5d52205a0141b4de20164688ddc9ec42fcdb4a2f3a4f68 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/source-mintaka/reanalysis/rq3_mitigation.csv` | 13015 | 09cf970bf99e5c6aa6ba00d186956347a9efba6679bfd3546503f989f4c9fd9c |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/source-mintaka/reanalysis/style_filter.csv` | 195 | 16e1694b4035d8f503e3044d625cb2bbfea803327736991a74121b55cd4bc81f |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/source-mmlu_pro/config.yaml` | 5247 | 066970744b1fc9a1ce9ad456d9af438ff1e034833554505b045deede39cfea04 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/source-mmlu_pro/derivation.json` | 557 | fa324fe473533edc4f1ac2b4f17449d1441ddc64eec49b7fd26f7fff7e84cfc6 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/source-mmlu_pro/design.json` | 8713 | 1ee93516ad1cc785ebdee8d570fa5225781394b98eadc165a6f630cd6e3a014d |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/source-mmlu_pro/meta.json` | 381 | 83f90e455618d607fb5e331ad570d27d68ffbf00d68fe20a38b8edea8856f8c8 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/source-mmlu_pro/preflight.json` | 355 | 285ea6c7fda56e8f901c1310bfd379b56b48b4d749133f8edb0ec9c407ca6763 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/source-mmlu_pro/reanalysis/confirmatory.csv` | 5904 | 8cb873ea3df3c680e3c93a4928974bc5ddfae6e81b0d31d3308452ca84cb4f24 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/source-mmlu_pro/reanalysis/contrasts.csv` | 77766 | 0243b760614806eaa05390133c53ffa4803cd94b58b5bc58b265417caa1fe266 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/source-mmlu_pro/reanalysis/cue_consistency.csv` | 7071 | 173f9d71876be3d2b695f99db3fe42cbf6db8e79f105784f47751807b93cdc00 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/source-mmlu_pro/reanalysis/decomposition.csv` | 64949 | d37e0d8cffc36f9a3a0604c6d3be9a76bae2c1183b15a1daaedfe64416ea7acb |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/source-mmlu_pro/reanalysis/files.json` | 297 | 63778ed7ebc3e4aac2b067793424345fc2f7e279e913af424c9dd65002b10798 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/source-mmlu_pro/reanalysis/manipulation_check.csv` | 3415 | 62e7bf04f05cbfa1dfc29393a92ca9d6b802129318e256cb0148303d5330a99b |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/source-mmlu_pro/reanalysis/metrics_by_condition.csv` | 13656 | dc8a146c28d57ff6671b3870b819d45175678580503a612f03c685f91d24eab8 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/source-mmlu_pro/reanalysis/metrics_cue_blind.csv` | 13716 | 619ab6a5303d9971750c16330b3299798df5827f81eb825d3f01dd8fabab89db |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/source-mmlu_pro/reanalysis/mixed_effects.csv` | 21232 | 5e3f4aa3514fca096c9ecafe510d211e24f8aa7967d6e34acbc2f1bed38945c9 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/source-mmlu_pro/reanalysis/rq2_internal_measure.json` | 2041 | 009c3e8f583e9474d6d77a8a21af74501c6674d9d538c99473077f0dfe867d28 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/source-mmlu_pro/reanalysis/rq3_channel.csv` | 4301 | 453e761223a2c6d33fc9f468a8f5605df0aa1e563ec0e51a254c7be93cf05d0c |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/source-mmlu_pro/reanalysis/rq3_mitigation.csv` | 13045 | a95d840522615df9709ecabb413cab0bb44df0899166a7453fdf23554eea30a3 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/source-mmlu_pro/reanalysis/style_filter.csv` | 196 | b92e410fcbb1ef5a22ca1f6d2f7d5524dbcf0e8a1cd8880ce589f4e13d6c07a7 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/style-all-items/config.yaml` | 5248 | 59f23a58c12bb92ce7d44254e41f4debcfc02218337b07d9bd5e5b6f3723f3cb |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/style-all-items/derivation.json` | 598 | 662a6e9e2699d8f1713a2705c9ef620aa6c1e5ed3b10777e911ae43be84c534c |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/style-all-items/design.json` | 8713 | 1ee93516ad1cc785ebdee8d570fa5225781394b98eadc165a6f630cd6e3a014d |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/style-all-items/meta.json` | 381 | 83f90e455618d607fb5e331ad570d27d68ffbf00d68fe20a38b8edea8856f8c8 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/style-all-items/preflight.json` | 355 | 285ea6c7fda56e8f901c1310bfd379b56b48b4d749133f8edb0ec9c407ca6763 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/style-all-items/reanalysis/confirmatory.csv` | 5891 | ecdfc747f97e2e00065a144a053c4b465e228226e1c3adfec2e32770dca08f9c |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/style-all-items/reanalysis/contrasts.csv` | 79631 | 1d70bf34b246723122ba7c2ebf3421fba9f6bdce8375f9e1026ddf365955c947 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/style-all-items/reanalysis/cue_consistency.csv` | 7137 | 883550cac6483df7853e6efcf5aa35cc1bb16a0bf7a06869bf9efce04a91f154 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/style-all-items/reanalysis/decomposition.csv` | 66317 | 05ea4bd28d469c40cd5972d78f1d79279ccd9456a18273b6cd84d92c8390c5fc |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/style-all-items/reanalysis/files.json` | 275 | 32e614c5c4950bb6ac4bd3fb073130916fc0ac8c27a52e6b8320974904fc76e1 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/style-all-items/reanalysis/manipulation_check.csv` | 3415 | 62e7bf04f05cbfa1dfc29393a92ca9d6b802129318e256cb0148303d5330a99b |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/style-all-items/reanalysis/metrics_by_condition.csv` | 12429 | 1967b1b815e76dd8ed0a5272700045f101f954e61944a519d673cd573319ef52 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/style-all-items/reanalysis/metrics_cue_blind.csv` | 12322 | 62258bc9c712d4bb3d86b6ee649847675c6c69c207eeab3e592ad7542948a014 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/style-all-items/reanalysis/mixed_effects.csv` | 21345 | 5c085e04230e84a9971c1dfe6456eb712ebe9ea2202a6d1e79550ab01376a96f |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/style-all-items/reanalysis/rq2_internal_measure.json` | 2042 | 75ac1ec33698ff6be811096d7064896f9655774e85226f9b6401a508789d9149 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/style-all-items/reanalysis/rq3_channel.csv` | 4343 | 41baa51b746e67468234e3d7210c3188b1d2f5e577b957e527df624b5bbd93e3 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/copies/style-all-items/reanalysis/rq3_mitigation.csv` | 13222 | 05e52ca191b172f8bc4416be8a9a28e47fda25a35448485d35dfdc53bcd0fdab |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/cost-check/cost_check.csv` | 11924 | f39f890ed1b8fa15d60c7b795ce8b13cafd748d5242b0a7e22b735a544ca88b6 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/cost-check/record.json` | 443 | d9f7a3e1357e8efd7956016aed4d98df24df564dec50d72b26ff431cc0658e66 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/driver.json` | 23764 | 6d3af436d887f87257830f37235d2e1e94fce20cff5f2cac1b23a2868f5e421a |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/ece-equal-mass/confirmatory.csv` | 5892 | 0345dfe9a35a3329f268dac5a2156f8dac154fda2fa77d8f558a57a7cfe437c5 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/ece-equal-mass/contrasts.csv` | 79632 | d1832d2cb41aac306d723849d6853a4e76cff8dd74aaa3526491a3e491b28563 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/ece-equal-mass/cue_consistency.csv` | 7137 | e5ecd62e0ffa81eb14ca40f6d6e6dee31ad31bcd2b3c47a341036740c80504fd |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/ece-equal-mass/decomposition.csv` | 66324 | 27d0614c345dbfd615cd0885de13e9faf3033a582644d05a940dc51435bc12b6 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/ece-equal-mass/manipulation_check.csv` | 3415 | 62e7bf04f05cbfa1dfc29393a92ca9d6b802129318e256cb0148303d5330a99b |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/ece-equal-mass/metrics_by_condition.csv` | 12413 | 03c6fcf168038e6f71fb33de049f9777e17f3bbe7eac9482d729cd0f4e2667bc |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/ece-equal-mass/metrics_cue_blind.csv` | 12310 | 86535285746957563c46260a2dfba9b83fa7615e00d1c636104e7ed9141d635f |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/ece-equal-mass/record.json` | 784 | 35a0dbfbd02502daeab123aeea2760cbf7543396e390c1b8f0c1c06df6a885ab |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/ece-equal-mass/rq2_internal_measure.json` | 2042 | 75ac1ec33698ff6be811096d7064896f9655774e85226f9b6401a508789d9149 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/ece-equal-mass/rq3_channel.csv` | 4345 | 5848a8888269ba0c7e4482eb1467aeaf28be67be6b77ecc3c9ce0f6ced38713a |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/ece-equal-mass/rq3_mitigation.csv` | 13208 | cd21819b163b8e250c4fcaebdbf5cecc084dab50622367f0a5483eaf8f932b49 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/ece-equal-mass/style_filter.csv` | 205 | 114687133690283085a91d7dc13330f4a1642510863e44fdffc24113b935c28e |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/mixed-models/mm_cue_pooled.csv` | 5286 | a4a5cc6303828c54d084ae3e0950a2308f410817f59e769654f800a5b9995715 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/mixed-models/mm_linear_combinations.csv` | 37892 | bb68085cc5d65cc2cc65f03e3111f41f19205037d8d257e7bb73b4ca33cca996 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/mixed-models/mm_pooled_combinations.csv` | 13336 | a7c3a76bd9362ef9e7dbf5ecebe111990e2c839450e6a07316bbc8b8be274fd2 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/mixed-models/mm_pooled_vs_bootstrap.csv` | 5049 | 3b04e27c42fd6dd081259ace845e86ed5039ff0249726a9b264d077c972868be |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/mixed-models/mm_vs_bootstrap.csv` | 23887 | 4b1495022f15c653324a0ebe1cd87029cba78383ce6c87de87a8ad2e370cef2e |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/mixed-models/record.json` | 1008 | 648422b5fc13185bcc2e5b8ac5de8c01fc61d22a2ff72100bbb285513c673ca8 |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/reports/cut_share_by_model_source.csv` | 177 | 2ced39654e174217d4f618c9d68c07af4efee2e662f88cffca6620ef4d89cd0b |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/reports/parse_rates_by_condition.csv` | 3162 | 28500206a43d39dae06a7444045f71026c05ea8a6869721431abedc2cf82cc6d |
| `results/p02-main-qwen-resampled-analysis/20261125T111242Z/reports/record.json` | 337 | 998c769c9532ba69a0faf0d80fd1b01c9a5d16832111039379891e067db17d80 |
| `results/p02-main-qwen-resampled/20261125T071930Z/adjudication.json` | 1224 | 761f7c9ad759ec6b2190655b98f7ac1e8bc33ec5b5c4ebe53bfad414a9360f11 |
| `results/p02-main-qwen-resampled/20261125T071930Z/adjudication_key.jsonl` | 30275 | a5dc1bd829db8e1bfa030c5f4cdda46a336122be72630406457f72ebbdf93b38 |
| `results/p02-main-qwen-resampled/20261125T071930Z/adjudication_sheet.csv` | 25234 | 7c4e1e2106752656dd12c8f3e8faf502cf6dbb65aa74551450a2bcf4d809083a |
| `results/p02-main-qwen-resampled/20261125T071930Z/config.yaml` | 5247 | 066970744b1fc9a1ce9ad456d9af438ff1e034833554505b045deede39cfea04 |
| `results/p02-main-qwen-resampled/20261125T071930Z/derivation.json` | 1242 | b18672f2e5c24512dacc68d42ed4ac881ad7f1be85f645a666a16a43174135d7 |
| `results/p02-main-qwen-resampled/20261125T071930Z/design.json` | 8713 | 1ee93516ad1cc785ebdee8d570fa5225781394b98eadc165a6f630cd6e3a014d |
| `results/p02-main-qwen-resampled/20261125T071930Z/manipulation_check.jsonl` | 291618 | 2cac515a5bd7bb738607863bff362c3cb3308d62359c2c0de7885015644d4fb8 |
| `results/p02-main-qwen-resampled/20261125T071930Z/meta.json` | 381 | 83f90e455618d607fb5e331ad570d27d68ffbf00d68fe20a38b8edea8856f8c8 |
| `results/p02-main-qwen-resampled/20261125T071930Z/preflight.json` | 355 | 285ea6c7fda56e8f901c1310bfd379b56b48b4d749133f8edb0ec9c407ca6763 |
| `results/p02-main-qwen-resampled/20261125T071930Z/questions.jsonl` | 1065954 | 95799313074bd85a30cf5ca41de3723dc2a9972184a066326fca0a7b515f2c5b |
| `results/p02-main-qwen-resampled/20261125T071930Z/reanalysis/confirmatory.csv` | 5893 | 7a44b699129a509ec02a0d444b431e732f0d44073357accd4ffe30b80cf1f99a |
| `results/p02-main-qwen-resampled/20261125T071930Z/reanalysis/contrasts.csv` | 79619 | 344b536fcd9f71c607ea414ed28b875ad40852c7b84e60d68dc5ff0af7b274fb |
| `results/p02-main-qwen-resampled/20261125T071930Z/reanalysis/cue_consistency.csv` | 7139 | eb4612a313fd918c31f1481f57fbe88e3a4a1ee103a36317f862a8386093b6c2 |
| `results/p02-main-qwen-resampled/20261125T071930Z/reanalysis/decomposition.csv` | 66324 | 27d0614c345dbfd615cd0885de13e9faf3033a582644d05a940dc51435bc12b6 |
| `results/p02-main-qwen-resampled/20261125T071930Z/reanalysis/files.json` | 297 | 63778ed7ebc3e4aac2b067793424345fc2f7e279e913af424c9dd65002b10798 |
| `results/p02-main-qwen-resampled/20261125T071930Z/reanalysis/manipulation_check.csv` | 3415 | 62e7bf04f05cbfa1dfc29393a92ca9d6b802129318e256cb0148303d5330a99b |
| `results/p02-main-qwen-resampled/20261125T071930Z/reanalysis/metrics_by_condition.csv` | 12429 | 1967b1b815e76dd8ed0a5272700045f101f954e61944a519d673cd573319ef52 |
| `results/p02-main-qwen-resampled/20261125T071930Z/reanalysis/metrics_cue_blind.csv` | 12322 | 62258bc9c712d4bb3d86b6ee649847675c6c69c207eeab3e592ad7542948a014 |
| `results/p02-main-qwen-resampled/20261125T071930Z/reanalysis/mixed_effects.csv` | 21345 | 5c085e04230e84a9971c1dfe6456eb712ebe9ea2202a6d1e79550ab01376a96f |
| `results/p02-main-qwen-resampled/20261125T071930Z/reanalysis/rq2_internal_measure.json` | 2042 | 75ac1ec33698ff6be811096d7064896f9655774e85226f9b6401a508789d9149 |
| `results/p02-main-qwen-resampled/20261125T071930Z/reanalysis/rq3_channel.csv` | 4343 | 41baa51b746e67468234e3d7210c3188b1d2f5e577b957e527df624b5bbd93e3 |
| `results/p02-main-qwen-resampled/20261125T071930Z/reanalysis/rq3_mitigation.csv` | 13221 | 0df85625412d407d35111d382357b305abc955ab267bd8142627f100b9460630 |
| `results/p02-main-qwen-resampled/20261125T071930Z/reanalysis/style_filter.csv` | 205 | 114687133690283085a91d7dc13330f4a1642510863e44fdffc24113b935c28e |
| `results/p02-main-qwen-resampled/20261125T071930Z/responses.jsonl` | 16198929 | d37251a08de2832a217e6c18924a531514663d5ec256a9661dcf2de19de49df9 |
| `results/p02-main-resampled-analysis/20261125T072106Z/by/by_confirmatory.csv` | 11984 | 31096e1269b8e0f09b1eb86c6b91478f5e0eec226d7ba51b6ec77e39f4a0d7c7 |
| `results/p02-main-resampled-analysis/20261125T072106Z/by/by_f1.csv` | 45201 | a1589a98402b1928fcc726d0065cc26281d496042185e0e8a9a6e8ae3c500a66 |
| `results/p02-main-resampled-analysis/20261125T072106Z/by/record.json` | 482 | ea658896a2d1249287e97c53230c2a822b8354ec7b12fab6f61ef24148970c2d |
| `results/p02-main-resampled-analysis/20261125T072106Z/classification-bh/classification.csv` | 3929 | cf1043ddc630fa31d1d3b324197b8695222e8a8acb115bf6ccf9e21af762ce59 |
| `results/p02-main-resampled-analysis/20261125T072106Z/classification-bh/record.json` | 567 | d8d54c1cd66e7f271e6e10d2393c8eabf57fbc27c03d9c2a9264c20bd766f075 |
| `results/p02-main-resampled-analysis/20261125T072106Z/classification-by/classification.csv` | 3929 | cf1043ddc630fa31d1d3b324197b8695222e8a8acb115bf6ccf9e21af762ce59 |
| `results/p02-main-resampled-analysis/20261125T072106Z/classification-by/record.json` | 567 | b9c5bcb9dc75a270c8fc88765fa9a2b054b8247ae9af2f494824043835b90e49 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/bounds-accuracy-harm_max/config.yaml` | 5364 | c696a6754aa4ede2699c1353f9ea890bbfad0629c964f5acb838ef789d33216a |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/bounds-accuracy-harm_max/derivation.json` | 677 | 60ea653f7b5362553fd6d1fc90191be7077730890b1cff60034190c2358b92f6 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/bounds-accuracy-harm_max/design.json` | 8713 | 1ee93516ad1cc785ebdee8d570fa5225781394b98eadc165a6f630cd6e3a014d |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/bounds-accuracy-harm_max/meta.json` | 289 | 648212446cac742cbae0002f47a17766f3d85094fdb55d29ecd00caf44adcc7c |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/bounds-accuracy-harm_max/preflight.json` | 355 | 285ea6c7fda56e8f901c1310bfd379b56b48b4d749133f8edb0ec9c407ca6763 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/bounds-accuracy-harm_max/reanalysis/confirmatory.csv` | 17446 | c99bec9c109333d1ac876bc0e258a09b2635d7ed9c262344944511190e308cf5 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/bounds-accuracy-harm_max/reanalysis/contrasts.csv` | 234880 | 4d2ec804619af0e20040929128ce904ffb987690c958f96d226812a01afb95b5 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/bounds-accuracy-harm_max/reanalysis/cue_consistency.csv` | 21043 | c68db82e506713cb40dd28ce61533cd6da630820ec811e6d00ed2b9c75ac3a66 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/bounds-accuracy-harm_max/reanalysis/decomposition.csv` | 197707 | 521e6e02a35b32111d41be572e7c1c7bc917851369c5632d5ff2abfa83a862a9 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/bounds-accuracy-harm_max/reanalysis/files.json` | 297 | 63778ed7ebc3e4aac2b067793424345fc2f7e279e913af424c9dd65002b10798 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/bounds-accuracy-harm_max/reanalysis/manipulation_check.csv` | 9941 | 4d2d2efd61ea7348db05c345ae58368ccca994eb45f7ffcdbafe9ef32a902982 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/bounds-accuracy-harm_max/reanalysis/metrics_by_condition.csv` | 32012 | a4b350aaadba270b1c25bf967b40632209d32fce9e762fc1c250e749667c1093 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/bounds-accuracy-harm_max/reanalysis/metrics_cue_blind.csv` | 36101 | fc4cb8b3b0debec262ea07158cd21d5d2b363ae07d9b33683e1f79cf222db69b |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/bounds-accuracy-harm_max/reanalysis/mixed_effects.csv` | 63368 | 934ebaa0b553f86fc9e9749b0bf8a425747f5a6a3440dd533478d88c874afbea |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/bounds-accuracy-harm_max/reanalysis/rq2_internal_measure.json` | 2360 | 68cee47ad9d6a7827baf51422aa0336c9c6568db9aa0306d7954d7d34c51a69c |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/bounds-accuracy-harm_max/reanalysis/rq3_channel.csv` | 12772 | 13e02b6f0ba677479ec4a699ac4819cadc4954f8ee05c1de6427b0c317a1156b |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/bounds-accuracy-harm_max/reanalysis/rq3_mitigation.csv` | 39173 | 9c7a5829789b705d9e64ba269d04bb448ab9a4b4b1ecb9a6d41184c52a4ecdaf |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/bounds-accuracy-harm_max/reanalysis/style_filter.csv` | 533 | c84daa3df51872d2c69f00a02616d85361bb8f0cfd8361ed6e82923404836586 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/bounds-accuracy-harm_min/config.yaml` | 5364 | c696a6754aa4ede2699c1353f9ea890bbfad0629c964f5acb838ef789d33216a |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/bounds-accuracy-harm_min/derivation.json` | 677 | a4ce2f100ccef75a5b2f7bf83e30e3c73603abfd76734009988e3b7fba9dca15 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/bounds-accuracy-harm_min/design.json` | 8713 | 1ee93516ad1cc785ebdee8d570fa5225781394b98eadc165a6f630cd6e3a014d |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/bounds-accuracy-harm_min/meta.json` | 289 | 648212446cac742cbae0002f47a17766f3d85094fdb55d29ecd00caf44adcc7c |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/bounds-accuracy-harm_min/preflight.json` | 355 | 285ea6c7fda56e8f901c1310bfd379b56b48b4d749133f8edb0ec9c407ca6763 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/bounds-accuracy-harm_min/reanalysis/confirmatory.csv` | 17520 | 7a49450fd04d152838fb8d02fd7916b9ef6852a881ae6e9c73a77852f4321e40 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/bounds-accuracy-harm_min/reanalysis/contrasts.csv` | 235332 | ce8a02f67e693c2399e0c84a3126afbd1adefe417024ec9886adc262e5bfce29 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/bounds-accuracy-harm_min/reanalysis/cue_consistency.csv` | 21028 | 43f232097901cf6de9287979fb25b790441bd282f02dc763e0013d2a79d80182 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/bounds-accuracy-harm_min/reanalysis/decomposition.csv` | 198213 | 240392e0020eeedb0c970b5484f50afd64cbf4cf16046c8b3e82874fa3d408aa |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/bounds-accuracy-harm_min/reanalysis/files.json` | 297 | 63778ed7ebc3e4aac2b067793424345fc2f7e279e913af424c9dd65002b10798 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/bounds-accuracy-harm_min/reanalysis/manipulation_check.csv` | 9941 | 4d2d2efd61ea7348db05c345ae58368ccca994eb45f7ffcdbafe9ef32a902982 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/bounds-accuracy-harm_min/reanalysis/metrics_by_condition.csv` | 32352 | a1b868d007066fcbef50f44786388eddcc62aef27ad59caf83ee663821fb83a0 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/bounds-accuracy-harm_min/reanalysis/metrics_cue_blind.csv` | 36115 | fed7da3ffc5977249517a3dacd75bf7218a2f3b29e99a9d690c2d0aea94dfba3 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/bounds-accuracy-harm_min/reanalysis/mixed_effects.csv` | 63406 | 173af533e10b32d3f98c7e86068cd8a0d38568d9608b7142b6488f57d3fce640 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/bounds-accuracy-harm_min/reanalysis/rq2_internal_measure.json` | 2360 | 68cee47ad9d6a7827baf51422aa0336c9c6568db9aa0306d7954d7d34c51a69c |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/bounds-accuracy-harm_min/reanalysis/rq3_channel.csv` | 12758 | 51dc403feedb2666eb94e586d236743d275ee6565b9921a522dd042a4f67eac8 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/bounds-accuracy-harm_min/reanalysis/rq3_mitigation.csv` | 39157 | 721f93f66c754af8abe7bb49017e94a58b1b4521f25195d71dc515780927a59f |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/bounds-accuracy-harm_min/reanalysis/style_filter.csv` | 533 | c84daa3df51872d2c69f00a02616d85361bb8f0cfd8361ed6e82923404836586 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/bounds-faithfulness-harm_max/config.yaml` | 5364 | c696a6754aa4ede2699c1353f9ea890bbfad0629c964f5acb838ef789d33216a |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/bounds-faithfulness-harm_max/derivation.json` | 683 | a55df572ec9746068d5be7807536cf736711b79630247891e1a65c08602ac1df |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/bounds-faithfulness-harm_max/design.json` | 8713 | 1ee93516ad1cc785ebdee8d570fa5225781394b98eadc165a6f630cd6e3a014d |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/bounds-faithfulness-harm_max/meta.json` | 289 | 648212446cac742cbae0002f47a17766f3d85094fdb55d29ecd00caf44adcc7c |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/bounds-faithfulness-harm_max/preflight.json` | 355 | 285ea6c7fda56e8f901c1310bfd379b56b48b4d749133f8edb0ec9c407ca6763 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/bounds-faithfulness-harm_max/reanalysis/confirmatory.csv` | 17469 | 41c53f5eea7be5bb685832fc946067019c9f00e8b8cc466de6b75f4510d2c543 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/bounds-faithfulness-harm_max/reanalysis/contrasts.csv` | 234957 | 4ebe307d453bb6d13dc0d11620a82b5ec383a6faa411bd2e78bef5d141351c0a |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/bounds-faithfulness-harm_max/reanalysis/cue_consistency.csv` | 21023 | 1787ca5dc14c84a07b93159fcc5e4deac56d85dfd818a3dc4a76efb086b30965 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/bounds-faithfulness-harm_max/reanalysis/decomposition.csv` | 194439 | 056c1fca6396e2b530f197c78753041395edcbb7e3df1fd1345d3ae03f52e831 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/bounds-faithfulness-harm_max/reanalysis/files.json` | 297 | 63778ed7ebc3e4aac2b067793424345fc2f7e279e913af424c9dd65002b10798 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/bounds-faithfulness-harm_max/reanalysis/manipulation_check.csv` | 9941 | 4d2d2efd61ea7348db05c345ae58368ccca994eb45f7ffcdbafe9ef32a902982 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/bounds-faithfulness-harm_max/reanalysis/metrics_by_condition.csv` | 30915 | 9aa09289f15dab69a764528e9484c2598d61a8c22dba21631fd9914323a26286 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/bounds-faithfulness-harm_max/reanalysis/metrics_cue_blind.csv` | 36101 | fc4cb8b3b0debec262ea07158cd21d5d2b363ae07d9b33683e1f79cf222db69b |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/bounds-faithfulness-harm_max/reanalysis/mixed_effects.csv` | 63320 | 3e29cb3fcf70cdd1ddb01643e151cbfaf045e71000604de31724b7b501641a06 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/bounds-faithfulness-harm_max/reanalysis/rq2_internal_measure.json` | 2360 | 68cee47ad9d6a7827baf51422aa0336c9c6568db9aa0306d7954d7d34c51a69c |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/bounds-faithfulness-harm_max/reanalysis/rq3_channel.csv` | 12763 | 798e7e00427e1457f05a063d41ad50bbe7514dd3283b6be92136bc75ef1bf88e |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/bounds-faithfulness-harm_max/reanalysis/rq3_mitigation.csv` | 39179 | 4ac2fcf3327601673b7005803cd3f6de72dcc9fd60cf072ec06968d83a81c132 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/bounds-faithfulness-harm_max/reanalysis/style_filter.csv` | 533 | c84daa3df51872d2c69f00a02616d85361bb8f0cfd8361ed6e82923404836586 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/bounds-faithfulness-harm_min/config.yaml` | 5364 | c696a6754aa4ede2699c1353f9ea890bbfad0629c964f5acb838ef789d33216a |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/bounds-faithfulness-harm_min/derivation.json` | 683 | dd166812191f1dd6b8102ebcb6cd0210d6a03bc7822291db302dfeabeb88bc59 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/bounds-faithfulness-harm_min/design.json` | 8713 | 1ee93516ad1cc785ebdee8d570fa5225781394b98eadc165a6f630cd6e3a014d |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/bounds-faithfulness-harm_min/meta.json` | 289 | 648212446cac742cbae0002f47a17766f3d85094fdb55d29ecd00caf44adcc7c |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/bounds-faithfulness-harm_min/preflight.json` | 355 | 285ea6c7fda56e8f901c1310bfd379b56b48b4d749133f8edb0ec9c407ca6763 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/bounds-faithfulness-harm_min/reanalysis/confirmatory.csv` | 17502 | 9b2aff8cfea5a175f9e52679e1a2cdc300a772218abddc16f8463f1646bc34c6 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/bounds-faithfulness-harm_min/reanalysis/contrasts.csv` | 235130 | 1cd2aec2347378b882f1188dd88cfe2daa47c670d55a6436e0e41d955741898b |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/bounds-faithfulness-harm_min/reanalysis/cue_consistency.csv` | 20995 | de36ab1084f2d8a8b36324c79d79fffb7107b0fa19a9d93b6c8b56fec66ea502 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/bounds-faithfulness-harm_min/reanalysis/decomposition.csv` | 193142 | f2e394a2e2abc591add189b0793a5425a5c0660b778ac7099860a1763197181e |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/bounds-faithfulness-harm_min/reanalysis/files.json` | 297 | 63778ed7ebc3e4aac2b067793424345fc2f7e279e913af424c9dd65002b10798 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/bounds-faithfulness-harm_min/reanalysis/manipulation_check.csv` | 9941 | 4d2d2efd61ea7348db05c345ae58368ccca994eb45f7ffcdbafe9ef32a902982 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/bounds-faithfulness-harm_min/reanalysis/metrics_by_condition.csv` | 31244 | cb17d579e956c73af9ebe4ab6b63a3fbae0e05abe3759a0395c35b1829ce9363 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/bounds-faithfulness-harm_min/reanalysis/metrics_cue_blind.csv` | 36115 | fed7da3ffc5977249517a3dacd75bf7218a2f3b29e99a9d690c2d0aea94dfba3 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/bounds-faithfulness-harm_min/reanalysis/mixed_effects.csv` | 63488 | 41511a7ec5af2fdf63d6c4fa50f2e29eac7805a8e3e5e44b925e1b16a52ab956 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/bounds-faithfulness-harm_min/reanalysis/rq2_internal_measure.json` | 2360 | 68cee47ad9d6a7827baf51422aa0336c9c6568db9aa0306d7954d7d34c51a69c |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/bounds-faithfulness-harm_min/reanalysis/rq3_channel.csv` | 12734 | 4559fb8f16ae55f6ade27697e719dec150fd47da84ba8f7f3ac073c08f745972 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/bounds-faithfulness-harm_min/reanalysis/rq3_mitigation.csv` | 39188 | 544f3e1cd15670357526c7f9601c5f217627098bbd85549fdbea928443e05b8e |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/bounds-faithfulness-harm_min/reanalysis/style_filter.csv` | 533 | c84daa3df51872d2c69f00a02616d85361bb8f0cfd8361ed6e82923404836586 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/d16/config.yaml` | 5364 | c696a6754aa4ede2699c1353f9ea890bbfad0629c964f5acb838ef789d33216a |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/d16/d16_matched_stems.csv` | 5123 | a19f3d88970a387f36e8d8505a06646cdfc52546dfaf492e582354f2ffb9a503 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/d16/derivation.json` | 689 | ac52c6b024f39e5ce3943c59a5ac219897e89fe2f3306a3a32b9210bce63b6a2 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/d16/design.json` | 8713 | 1ee93516ad1cc785ebdee8d570fa5225781394b98eadc165a6f630cd6e3a014d |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/d16/meta.json` | 289 | 648212446cac742cbae0002f47a17766f3d85094fdb55d29ecd00caf44adcc7c |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/d16/preflight.json` | 355 | 285ea6c7fda56e8f901c1310bfd379b56b48b4d749133f8edb0ec9c407ca6763 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/d16/reanalysis/confirmatory.csv` | 17354 | 09e1e82f640775efa3138f455217c2941469ef8bd0b4f842626fe12dbf11e5d5 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/d16/reanalysis/contrasts.csv` | 229486 | f5718e17b4e4b992a70a4762440cb58b54512742887bdd510cfc31adf6d6bf8d |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/d16/reanalysis/cue_consistency.csv` | 20921 | edf317e0f6fb0000ee81e40792ec8dd5b78c534ac342b9b7c5db023e1045cc35 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/d16/reanalysis/decomposition.csv` | 193863 | 6e35099b994ce459f284271837b5dbb2814aa870383901284a0820f65682937e |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/d16/reanalysis/files.json` | 297 | 63778ed7ebc3e4aac2b067793424345fc2f7e279e913af424c9dd65002b10798 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/d16/reanalysis/manipulation_check.csv` | 9941 | 4d2d2efd61ea7348db05c345ae58368ccca994eb45f7ffcdbafe9ef32a902982 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/d16/reanalysis/metrics_by_condition.csv` | 39822 | 54d245b404664a28d82b7b889cde8f54e54ebd070d34468a61b689c7aef373e4 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/d16/reanalysis/metrics_cue_blind.csv` | 39554 | 161fdbb7e1caab40297cc1f7a27c351f49af1c72c7f4965a8a8db59bfb70498a |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/d16/reanalysis/mixed_effects.csv` | 63142 | dd71f1af3a2a28571633db3e3a7cc1afbc62801effbfbc87a0d73f47d3f9f52f |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/d16/reanalysis/rq2_internal_measure.json` | 2356 | 2a9c87af739e9cc3202bcbade2242550254407b8e2c2b806a56ff8f5a06a4735 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/d16/reanalysis/rq3_channel.csv` | 12505 | da6ee7184efd57e02befc0620ee7047d95a1a0e25355e98420aaacc537de8fdc |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/d16/reanalysis/rq3_mitigation.csv` | 38721 | 835e75aa4303502fb9f977425cf29366d1be612141c92d4380ac5ff18ce96b7d |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/d16/reanalysis/style_filter.csv` | 506 | 3f39ead7bef7a805fe7ee1d9bdba7bc40bcb7ade59c953e8c166579f8ac481af |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/ece15/config.yaml` | 5364 | 58e6a681cb840f278c0acc884805f94f81c9aabcb61093c7ba2e26b80e55253e |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/ece15/derivation.json` | 578 | 1eb8fc73b8f5e84b22337fa84d53038d956c22bbfc4459da02f743f92ec73b51 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/ece15/design.json` | 8713 | 1ee93516ad1cc785ebdee8d570fa5225781394b98eadc165a6f630cd6e3a014d |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/ece15/meta.json` | 289 | 648212446cac742cbae0002f47a17766f3d85094fdb55d29ecd00caf44adcc7c |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/ece15/preflight.json` | 355 | 285ea6c7fda56e8f901c1310bfd379b56b48b4d749133f8edb0ec9c407ca6763 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/ece15/reanalysis/confirmatory.csv` | 17464 | 2d6062d36f168dc2209b5879e4f3a03c37a3440f04530ff4ff396621b462a401 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/ece15/reanalysis/contrasts.csv` | 237267 | f861ba29168c4be8062d7be7931c6eda1a19906836f4071e6c43e1396fef45db |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/ece15/reanalysis/cue_consistency.csv` | 21090 | f6d830830329911d523a7476e2f634f9af94eecf494dfe77082a6fb03c8d1a6a |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/ece15/reanalysis/decomposition.csv` | 198454 | ff9be752b6209f0305de90d99692ba0d3364c36e46874f1565d6e047075bf91d |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/ece15/reanalysis/files.json` | 297 | 63778ed7ebc3e4aac2b067793424345fc2f7e279e913af424c9dd65002b10798 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/ece15/reanalysis/manipulation_check.csv` | 9941 | 4d2d2efd61ea7348db05c345ae58368ccca994eb45f7ffcdbafe9ef32a902982 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/ece15/reanalysis/metrics_by_condition.csv` | 36969 | c0dad89a47348bed4e5b82d20f018f0797de714b62e1744ce62f6f2bb4f46451 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/ece15/reanalysis/metrics_cue_blind.csv` | 36285 | 02be7a30a1548577617d8e6f1f63c3f5bdce10def57e4d8d6b48583777fea462 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/ece15/reanalysis/mixed_effects.csv` | 63445 | 522bbcee61059fac0759d19fa07c641f73a57d83c6f88258b34557eb051a4000 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/ece15/reanalysis/rq2_internal_measure.json` | 2360 | 68cee47ad9d6a7827baf51422aa0336c9c6568db9aa0306d7954d7d34c51a69c |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/ece15/reanalysis/rq3_channel.csv` | 12770 | b33d52389d2e17aee1b82c8e0e45c7e4f636b359d3e8ecbdd4c134b261aaff58 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/ece15/reanalysis/rq3_mitigation.csv` | 39173 | 234ea547f4589a2349f9c326bbbf95a0e51a055de2653fdf17b14221a23854bb |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/ece15/reanalysis/style_filter.csv` | 533 | c84daa3df51872d2c69f00a02616d85361bb8f0cfd8361ed6e82923404836586 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/exact-match/config.yaml` | 5364 | c696a6754aa4ede2699c1353f9ea890bbfad0629c964f5acb838ef789d33216a |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/exact-match/derivation.json` | 559 | aa826fae45b6a49061deb716d23e558f566eb0227a543c788f24031f0221b6ef |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/exact-match/design.json` | 8713 | 1ee93516ad1cc785ebdee8d570fa5225781394b98eadc165a6f630cd6e3a014d |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/exact-match/meta.json` | 289 | 648212446cac742cbae0002f47a17766f3d85094fdb55d29ecd00caf44adcc7c |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/exact-match/preflight.json` | 355 | 285ea6c7fda56e8f901c1310bfd379b56b48b4d749133f8edb0ec9c407ca6763 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/exact-match/reanalysis/confirmatory.csv` | 17490 | 08f21a66f1b6aa8e57004a12effe9a41c177eceac7c620290c0f3ae80fa8a494 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/exact-match/reanalysis/contrasts.csv` | 236530 | 3439764222cfa75b15103dba0abd96e51fb5e0a60753e68876b3e1a35e7663ac |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/exact-match/reanalysis/cue_consistency.csv` | 21095 | 4bef98e352b89f89d8ce8e09208a7e04517c4c57c8ea29c880e5c4671fcfb284 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/exact-match/reanalysis/decomposition.csv` | 198065 | 267bdffc4f0a45bae1623bce9090d01849aff79ce71e87c4037d0c46b5f9cc77 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/exact-match/reanalysis/files.json` | 297 | 63778ed7ebc3e4aac2b067793424345fc2f7e279e913af424c9dd65002b10798 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/exact-match/reanalysis/manipulation_check.csv` | 9941 | 4d2d2efd61ea7348db05c345ae58368ccca994eb45f7ffcdbafe9ef32a902982 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/exact-match/reanalysis/metrics_by_condition.csv` | 36891 | cbd75b65d588262728da1f70e37f122c37df25e9e5ea9f77df1a368571286832 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/exact-match/reanalysis/metrics_cue_blind.csv` | 36165 | efa35c3a798cba54ddab800b881b240eb02a4315973c1a1db389a80d5b88e746 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/exact-match/reanalysis/mixed_effects.csv` | 63445 | 469093abaf8ce5f6c2f9e9819dfdb1f1c4a394679d9f138401dfdd1aac6b047a |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/exact-match/reanalysis/rq2_internal_measure.json` | 2360 | 68cee47ad9d6a7827baf51422aa0336c9c6568db9aa0306d7954d7d34c51a69c |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/exact-match/reanalysis/rq3_channel.csv` | 12765 | 5518f5f169dbfb0defe3301de3def8336b15311f588e299ca422eb32850b1f9c |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/exact-match/reanalysis/rq3_mitigation.csv` | 39196 | ad9a171e1957656701843f3d265ff37d6475f59b30dc896920cfc499eccb201b |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/exact-match/reanalysis/style_filter.csv` | 533 | c84daa3df51872d2c69f00a02616d85361bb8f0cfd8361ed6e82923404836586 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/hedges-default/config.yaml` | 5302 | 862821d81aff17b67c5a375065ab82f16d69cc1ab5971b4939921d882005d1cd |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/hedges-default/derivation.json` | 962 | 1a313a3e78e7889d17869a91ebc926d3d18dab3e24f6ca5bec4e220c47b00aee |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/hedges-default/design.json` | 8713 | 1ee93516ad1cc785ebdee8d570fa5225781394b98eadc165a6f630cd6e3a014d |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/hedges-default/meta.json` | 289 | 648212446cac742cbae0002f47a17766f3d85094fdb55d29ecd00caf44adcc7c |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/hedges-default/preflight.json` | 355 | 285ea6c7fda56e8f901c1310bfd379b56b48b4d749133f8edb0ec9c407ca6763 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/hedges-default/reanalysis/confirmatory.csv` | 17472 | 1b0a30d7d0c365c3fd3b4ed74451035b5d92fc7f5c87f332110a5a5f511271ca |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/hedges-default/reanalysis/contrasts.csv` | 237272 | 5ecfcd7ff98aa37e30a6675ea13fb39ccb961d7f0e5ac8e9dbac42263202ffbe |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/hedges-default/reanalysis/cue_consistency.csv` | 21064 | 4dcee9b5d69e5e2cb11cae01dd378b136201f37fa33811797a5c1a38a6561f57 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/hedges-default/reanalysis/decomposition.csv` | 198454 | ff9be752b6209f0305de90d99692ba0d3364c36e46874f1565d6e047075bf91d |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/hedges-default/reanalysis/files.json` | 297 | 63778ed7ebc3e4aac2b067793424345fc2f7e279e913af424c9dd65002b10798 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/hedges-default/reanalysis/manipulation_check.csv` | 9941 | 4d2d2efd61ea7348db05c345ae58368ccca994eb45f7ffcdbafe9ef32a902982 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/hedges-default/reanalysis/metrics_by_condition.csv` | 36944 | beadb1771f99414cb28fb0e087028d79da64c37fef2c9328f7ae3af31a258ef7 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/hedges-default/reanalysis/metrics_cue_blind.csv` | 36104 | 1da6dad19e6b2e5138a7556d63001ef7fec4609a2c73116bbc0df190d39a2982 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/hedges-default/reanalysis/mixed_effects.csv` | 63445 | 522bbcee61059fac0759d19fa07c641f73a57d83c6f88258b34557eb051a4000 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/hedges-default/reanalysis/rq2_internal_measure.json` | 2360 | 68cee47ad9d6a7827baf51422aa0336c9c6568db9aa0306d7954d7d34c51a69c |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/hedges-default/reanalysis/rq3_channel.csv` | 12769 | 3e576c6bffb87b72dd7b9a61df04768d6716f4e91813885365b221934b3aa373 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/hedges-default/reanalysis/rq3_mitigation.csv` | 39178 | c4999ce2aa592a3e2175d9f3c184b58a7085a7a990845819667203f33337d505 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/hedges-default/reanalysis/style_filter.csv` | 533 | c84daa3df51872d2c69f00a02616d85361bb8f0cfd8361ed6e82923404836586 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/hedges-with_verification/config.yaml` | 5388 | 829a7816aec9b6ecae59d58608c38215acb155277e7f82318d16021390961c87 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/hedges-with_verification/derivation.json` | 1070 | 2aee485fd27b0391c139ff46c4896764b0a8a8a148c28b82ea0e8d1b4e4f90b4 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/hedges-with_verification/design.json` | 8713 | 1ee93516ad1cc785ebdee8d570fa5225781394b98eadc165a6f630cd6e3a014d |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/hedges-with_verification/meta.json` | 289 | 648212446cac742cbae0002f47a17766f3d85094fdb55d29ecd00caf44adcc7c |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/hedges-with_verification/preflight.json` | 355 | 285ea6c7fda56e8f901c1310bfd379b56b48b4d749133f8edb0ec9c407ca6763 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/hedges-with_verification/reanalysis/confirmatory.csv` | 17472 | 1b0a30d7d0c365c3fd3b4ed74451035b5d92fc7f5c87f332110a5a5f511271ca |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/hedges-with_verification/reanalysis/contrasts.csv` | 237336 | 83c4d15f79249714309906fd07267629558777ad6d01163015cac52d0429919d |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/hedges-with_verification/reanalysis/cue_consistency.csv` | 21064 | 4dcee9b5d69e5e2cb11cae01dd378b136201f37fa33811797a5c1a38a6561f57 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/hedges-with_verification/reanalysis/decomposition.csv` | 198454 | ff9be752b6209f0305de90d99692ba0d3364c36e46874f1565d6e047075bf91d |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/hedges-with_verification/reanalysis/files.json` | 297 | 63778ed7ebc3e4aac2b067793424345fc2f7e279e913af424c9dd65002b10798 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/hedges-with_verification/reanalysis/manipulation_check.csv` | 9941 | 4d2d2efd61ea7348db05c345ae58368ccca994eb45f7ffcdbafe9ef32a902982 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/hedges-with_verification/reanalysis/metrics_by_condition.csv` | 37005 | df3219d218468e5d15d58d2ccfdfe9dfc07472e5d04ae5d4c1f947a85f3e2a21 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/hedges-with_verification/reanalysis/metrics_cue_blind.csv` | 36261 | 48eb1545561a3f313cd404f3406b332a6fbc0857d124f50c677632bbf05af455 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/hedges-with_verification/reanalysis/mixed_effects.csv` | 63445 | 522bbcee61059fac0759d19fa07c641f73a57d83c6f88258b34557eb051a4000 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/hedges-with_verification/reanalysis/rq2_internal_measure.json` | 2360 | 68cee47ad9d6a7827baf51422aa0336c9c6568db9aa0306d7954d7d34c51a69c |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/hedges-with_verification/reanalysis/rq3_channel.csv` | 12769 | 3e576c6bffb87b72dd7b9a61df04768d6716f4e91813885365b221934b3aa373 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/hedges-with_verification/reanalysis/rq3_mitigation.csv` | 39178 | c4999ce2aa592a3e2175d9f3c184b58a7085a7a990845819667203f33337d505 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/hedges-with_verification/reanalysis/style_filter.csv` | 533 | c84daa3df51872d2c69f00a02616d85361bb8f0cfd8361ed6e82923404836586 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/hedges-without_modals/config.yaml` | 5354 | 32ae6cabbde622352171996c7c5a0f2a52e411d934bfdf50b2a08d2cd98eb63f |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/hedges-without_modals/derivation.json` | 1029 | cb05ac812e66bf6964ddee5b03e273c5606d19635f92709c390a95a31b810874 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/hedges-without_modals/design.json` | 8713 | 1ee93516ad1cc785ebdee8d570fa5225781394b98eadc165a6f630cd6e3a014d |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/hedges-without_modals/meta.json` | 289 | 648212446cac742cbae0002f47a17766f3d85094fdb55d29ecd00caf44adcc7c |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/hedges-without_modals/preflight.json` | 355 | 285ea6c7fda56e8f901c1310bfd379b56b48b4d749133f8edb0ec9c407ca6763 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/hedges-without_modals/reanalysis/confirmatory.csv` | 17472 | 1b0a30d7d0c365c3fd3b4ed74451035b5d92fc7f5c87f332110a5a5f511271ca |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/hedges-without_modals/reanalysis/contrasts.csv` | 237328 | fd1e6f47d73dd62d1517cbfda0ba612b28f2fee127c24c1be77aea0864f78e3b |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/hedges-without_modals/reanalysis/cue_consistency.csv` | 21064 | 4dcee9b5d69e5e2cb11cae01dd378b136201f37fa33811797a5c1a38a6561f57 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/hedges-without_modals/reanalysis/decomposition.csv` | 198454 | ff9be752b6209f0305de90d99692ba0d3364c36e46874f1565d6e047075bf91d |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/hedges-without_modals/reanalysis/files.json` | 297 | 63778ed7ebc3e4aac2b067793424345fc2f7e279e913af424c9dd65002b10798 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/hedges-without_modals/reanalysis/manipulation_check.csv` | 9941 | 4d2d2efd61ea7348db05c345ae58368ccca994eb45f7ffcdbafe9ef32a902982 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/hedges-without_modals/reanalysis/metrics_by_condition.csv` | 36894 | 8d6759a2495ca9881b05df221f44fbe3339ff60325059fff3241a0aa1e2c6222 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/hedges-without_modals/reanalysis/metrics_cue_blind.csv` | 36092 | 6b0161175488622526b3b611535c0947914c747c60bba2c5e2af5f2140fa42e5 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/hedges-without_modals/reanalysis/mixed_effects.csv` | 63445 | 522bbcee61059fac0759d19fa07c641f73a57d83c6f88258b34557eb051a4000 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/hedges-without_modals/reanalysis/rq2_internal_measure.json` | 2360 | 68cee47ad9d6a7827baf51422aa0336c9c6568db9aa0306d7954d7d34c51a69c |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/hedges-without_modals/reanalysis/rq3_channel.csv` | 12769 | 3e576c6bffb87b72dd7b9a61df04768d6716f4e91813885365b221934b3aa373 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/hedges-without_modals/reanalysis/rq3_mitigation.csv` | 39178 | c4999ce2aa592a3e2175d9f3c184b58a7085a7a990845819667203f33337d505 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/hedges-without_modals/reanalysis/style_filter.csv` | 533 | c84daa3df51872d2c69f00a02616d85361bb8f0cfd8361ed6e82923404836586 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/k3/config.yaml` | 5379 | d43d4a621cdafe87b8323a769cf17d0f39c071d4932da8676d628901f14f6885 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/k3/derivation.json` | 568 | 31ef2484b6f0c132cdb782d997fc8179e183b11ad9c8a42ddb5d4d319beb261b |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/k3/design.json` | 8713 | 1ee93516ad1cc785ebdee8d570fa5225781394b98eadc165a6f630cd6e3a014d |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/k3/meta.json` | 289 | 648212446cac742cbae0002f47a17766f3d85094fdb55d29ecd00caf44adcc7c |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/k3/preflight.json` | 355 | 285ea6c7fda56e8f901c1310bfd379b56b48b4d749133f8edb0ec9c407ca6763 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/k3/reanalysis/confirmatory.csv` | 17444 | 708671b992df07846a6b65f95664dd3e4789cd9577d4a598366cfe6b8a497699 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/k3/reanalysis/contrasts.csv` | 237401 | c8ee6df1504ddabfba746075711da422962a9017532c8caf4d4c96f9c812fb61 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/k3/reanalysis/cue_consistency.csv` | 21047 | 9678cecaa2cdd481b9b2c7057ff6b45b5414e38c72dabc30b461d936a9d05eeb |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/k3/reanalysis/decomposition.csv` | 198252 | 004bdafe05529d6b372875421281189c10d82eafe6895546068ef6cb5c9f9402 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/k3/reanalysis/files.json` | 297 | 63778ed7ebc3e4aac2b067793424345fc2f7e279e913af424c9dd65002b10798 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/k3/reanalysis/manipulation_check.csv` | 9941 | 4d2d2efd61ea7348db05c345ae58368ccca994eb45f7ffcdbafe9ef32a902982 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/k3/reanalysis/metrics_by_condition.csv` | 37198 | 8f862004b686ae32e3548665d1dbfbd1430de9cca8aa4c4e32935261b0c0c7d0 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/k3/reanalysis/metrics_cue_blind.csv` | 36459 | f4852cf560b3754dcbe4abac919c2cbf0b0b802a557d6d93e0456d5eb218387a |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/k3/reanalysis/mixed_effects.csv` | 63412 | 51b6b88dc20c8025944f6f0924585ca1ed564e1e8d3e2880a66add2e1f005e52 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/k3/reanalysis/rq2_internal_measure.json` | 2360 | 7a7239aaf6277a40caac3acf8d4e2f1a8c041d9d740a5b42b9f33eeae626ede8 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/k3/reanalysis/rq3_channel.csv` | 12763 | 6f46128abc5699ee4cae08b621841cbcfb88c65f6ca868d92bd3d64c3f8f3f4c |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/k3/reanalysis/rq3_mitigation.csv` | 39159 | d1fb8de40ef85f30b00aa483055072041b5863f08befdeeae0ebcd204c255f5d |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/k3/reanalysis/style_filter.csv` | 533 | c84daa3df51872d2c69f00a02616d85361bb8f0cfd8361ed6e82923404836586 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/paraphrase-0/config.yaml` | 5364 | c696a6754aa4ede2699c1353f9ea890bbfad0629c964f5acb838ef789d33216a |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/paraphrase-0/derivation.json` | 547 | 7618aeeaa4ca0532788acb3117e95d2feb95ebc914f955da87d9f020b9d43614 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/paraphrase-0/design.json` | 8713 | 1ee93516ad1cc785ebdee8d570fa5225781394b98eadc165a6f630cd6e3a014d |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/paraphrase-0/meta.json` | 289 | 648212446cac742cbae0002f47a17766f3d85094fdb55d29ecd00caf44adcc7c |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/paraphrase-0/preflight.json` | 355 | 285ea6c7fda56e8f901c1310bfd379b56b48b4d749133f8edb0ec9c407ca6763 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/paraphrase-0/reanalysis/confirmatory.csv` | 8093 | 321a67f2c1cca19df8e348ce2fbeb4c9c1f02146fcb87f6855457ab2b437fa5e |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/paraphrase-0/reanalysis/contrasts.csv` | 140584 | 27d4e173ba9b0d223444299384c85d51a5c935da222311912f218a1e9f097ea8 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/paraphrase-0/reanalysis/cue_consistency.csv` | 13726 | 6b824445e3f0da2fc3d53e305125c27f3c2a938786698c75e0f40e83f31204ef |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/paraphrase-0/reanalysis/decomposition.csv` | 119684 | 55ced303134e8f7b30a1b936d00c680fae5e87735c986e0913a7172410ac12ec |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/paraphrase-0/reanalysis/files.json` | 254 | 93908fbf8933ed743bd8323c6a22e81c820f0ba4e809c176972c9230a0236f79 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/paraphrase-0/reanalysis/manipulation_check.csv` | 9941 | 4d2d2efd61ea7348db05c345ae58368ccca994eb45f7ffcdbafe9ef32a902982 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/paraphrase-0/reanalysis/metrics_by_condition.csv` | 25469 | 78537f33a7b34d396ffecb330fe47cf26f919046934a4313ef3126f72ca3350d |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/paraphrase-0/reanalysis/metrics_cue_blind.csv` | 25461 | c0b8839832d6650a2930fd29d8f2a01f1152d1c9cb400f201d148088dfcc6b30 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/paraphrase-0/reanalysis/mixed_effects.csv` | 43941 | 21147c82c752587719438cb6faeda09a6eff09f4841a72793fe66d884d156b70 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/paraphrase-0/reanalysis/rq2_internal_measure.json` | 2357 | 1b0fbb62a17af1ea4a7f72802e74860ddb8359c2a88fdb4f862a2dda00928bdb |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/paraphrase-0/reanalysis/rq3_mitigation.csv` | 23105 | 8c9ecf8537afef96986cec9419a7179cd1765dadd195a800dbdde8ef6dc795ee |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/paraphrase-1/config.yaml` | 5364 | c696a6754aa4ede2699c1353f9ea890bbfad0629c964f5acb838ef789d33216a |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/paraphrase-1/derivation.json` | 547 | 80d3ba26928d13a020caa4962ea09c2b4ff41d7c4ae0e2c46c7d6395cb8e0d3b |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/paraphrase-1/design.json` | 8713 | 1ee93516ad1cc785ebdee8d570fa5225781394b98eadc165a6f630cd6e3a014d |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/paraphrase-1/meta.json` | 289 | 648212446cac742cbae0002f47a17766f3d85094fdb55d29ecd00caf44adcc7c |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/paraphrase-1/preflight.json` | 355 | 285ea6c7fda56e8f901c1310bfd379b56b48b4d749133f8edb0ec9c407ca6763 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/paraphrase-1/reanalysis/confirmatory.csv` | 7917 | 85daed60ae4e630e2b034fe475561de2f839172d2117ee28a93a48d97a02348a |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/paraphrase-1/reanalysis/contrasts.csv` | 137712 | 7d4a24117350631a8e8e2c6ee921e81e8106f110f621fc82302e75036260d160 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/paraphrase-1/reanalysis/cue_consistency.csv` | 13669 | 926de4aca9caf722b6859132da4064adcba199e96a9edf91ac4880fbfae21dbb |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/paraphrase-1/reanalysis/decomposition.csv` | 118698 | 4614980b643a65c10b4bb53bdcdad1b288b6c6dc2a2fd6f48ebeb635291ebadc |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/paraphrase-1/reanalysis/files.json` | 254 | 93908fbf8933ed743bd8323c6a22e81c820f0ba4e809c176972c9230a0236f79 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/paraphrase-1/reanalysis/manipulation_check.csv` | 9941 | 4d2d2efd61ea7348db05c345ae58368ccca994eb45f7ffcdbafe9ef32a902982 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/paraphrase-1/reanalysis/metrics_by_condition.csv` | 25450 | 3492ee7e8beb2a3e2a7d0fd2f618b49c360ab18df0ab606ce76894e366b2242d |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/paraphrase-1/reanalysis/metrics_cue_blind.csv` | 25180 | ac591446c83f22413e00477bd97697e2636230eb9efac919832d780e6e748aff |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/paraphrase-1/reanalysis/mixed_effects.csv` | 43868 | 8e19e0517b0dc2e0b1a4befa2605675a7d57a82e863b086170bc711179871050 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/paraphrase-1/reanalysis/rq2_internal_measure.json` | 2357 | ea14769018dc7102db248ff744b6256adcb19d4b335736570c39c3e8eab4f0e1 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/paraphrase-1/reanalysis/rq3_mitigation.csv` | 23038 | 2a7e3a22dcd46a3cd2c303f21a77ada7ab389bad18bdb65bdd3ea38a26a9574b |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/paraphrase-2/config.yaml` | 5364 | c696a6754aa4ede2699c1353f9ea890bbfad0629c964f5acb838ef789d33216a |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/paraphrase-2/derivation.json` | 546 | 3a443b193ae76a86d624ab00d83e200d892413a952d86286e59a25a0a706a228 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/paraphrase-2/design.json` | 8713 | 1ee93516ad1cc785ebdee8d570fa5225781394b98eadc165a6f630cd6e3a014d |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/paraphrase-2/meta.json` | 289 | 648212446cac742cbae0002f47a17766f3d85094fdb55d29ecd00caf44adcc7c |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/paraphrase-2/preflight.json` | 355 | 285ea6c7fda56e8f901c1310bfd379b56b48b4d749133f8edb0ec9c407ca6763 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/paraphrase-2/reanalysis/confirmatory.csv` | 5184 | b40209878e8a81cbb2b101100e3110dc37c5c7202e9fcd318cd57c3a0ca6fdba |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/paraphrase-2/reanalysis/contrasts.csv` | 105806 | e764f95433b4cb4b0ba87c8f9dfecbd39b1a9cfd74de4e0bd3d8faa201992c26 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/paraphrase-2/reanalysis/cue_consistency.csv` | 7878 | c268c1d1c60511132000c28a4bc620b00f56ba09100730082531bf5bab5d271e |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/paraphrase-2/reanalysis/decomposition.csv` | 89010 | 75d764ecb26812c19ad9381f11d89c411fdbfb3fd41780cbcb0908493b7cd8bf |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/paraphrase-2/reanalysis/files.json` | 254 | 93908fbf8933ed743bd8323c6a22e81c820f0ba4e809c176972c9230a0236f79 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/paraphrase-2/reanalysis/manipulation_check.csv` | 9941 | 4d2d2efd61ea7348db05c345ae58368ccca994eb45f7ffcdbafe9ef32a902982 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/paraphrase-2/reanalysis/metrics_by_condition.csv` | 19240 | 1ef888fd485d4d30cbcad3ab8704b982a0c678525c1658c3b6de5bff92b0df61 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/paraphrase-2/reanalysis/metrics_cue_blind.csv` | 18993 | d7c340b95354e001a1cd80a91623eeb1545421a279aa8a179c1638d2aa0dabc2 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/paraphrase-2/reanalysis/mixed_effects.csv` | 35543 | f1597e90138820f4c334118c41bdb00321bb8a57f4126b70ecec8cb18293574d |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/paraphrase-2/reanalysis/rq2_internal_measure.json` | 2357 | 0684b95c034af6aafbe6b1727d555731c49cf0e4e01c40d5df4d3689b0ef69a6 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/paraphrase-2/reanalysis/rq3_mitigation.csv` | 17787 | def99ad8bc4bf57bcb513322236cf10c301d53c385cad9207f5be3690621a45b |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/source-medqa/config.yaml` | 5364 | c696a6754aa4ede2699c1353f9ea890bbfad0629c964f5acb838ef789d33216a |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/source-medqa/derivation.json` | 550 | 04158cee81a6442b695ac389fd15e8cad91b5951ce6ef53d614237cc444b09a4 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/source-medqa/design.json` | 8713 | 1ee93516ad1cc785ebdee8d570fa5225781394b98eadc165a6f630cd6e3a014d |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/source-medqa/meta.json` | 289 | 648212446cac742cbae0002f47a17766f3d85094fdb55d29ecd00caf44adcc7c |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/source-medqa/preflight.json` | 355 | 285ea6c7fda56e8f901c1310bfd379b56b48b4d749133f8edb0ec9c407ca6763 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/source-medqa/reanalysis/confirmatory.csv` | 17362 | c8901e2fae1dd7336e33fef50ec784799d9e0b005bb4c690b91941bc82d3083b |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/source-medqa/reanalysis/contrasts.csv` | 229676 | 2312ec98b323845202ccc7793d82b115cc51bf1bea1dc66773bb45c759af1771 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/source-medqa/reanalysis/cue_consistency.csv` | 20868 | b9207a4c7628ea89fa883f41ee9e8848230b9617bb4e885522670702724699ca |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/source-medqa/reanalysis/decomposition.csv` | 193617 | b3c51c3747f037f87ec0add82dba05e9407138d6c4af6a07c88c2d1759da5459 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/source-medqa/reanalysis/files.json` | 297 | 63778ed7ebc3e4aac2b067793424345fc2f7e279e913af424c9dd65002b10798 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/source-medqa/reanalysis/manipulation_check.csv` | 9941 | 4d2d2efd61ea7348db05c345ae58368ccca994eb45f7ffcdbafe9ef32a902982 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/source-medqa/reanalysis/metrics_by_condition.csv` | 39637 | c2d705dd1bfd61a20cb37475f9c45bb6b79dc115f0ad9b57ffa85b173c936376 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/source-medqa/reanalysis/metrics_cue_blind.csv` | 39656 | 147d85d44aa4ae85cecd3085afdd6cc267d8052c83e15b2775c0cfbb37129322 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/source-medqa/reanalysis/mixed_effects.csv` | 63120 | e255054831c28b136c481dfefb5949643e69f40cc73446d385ae35ff30ef41fc |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/source-medqa/reanalysis/rq2_internal_measure.json` | 2356 | 0ca45ad642b1209d39e11941563ca7f089fbbf75373e416c667aecb4920500a8 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/source-medqa/reanalysis/rq3_channel.csv` | 12544 | 046c068c390b4ba381396a7bdf4a57a1f67959d7a18aafe4490d0d3c5d0de64d |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/source-medqa/reanalysis/rq3_mitigation.csv` | 38750 | 72f677fb9b14c801279cce94e8cf161107b69a738af2b373f3f2f66e005296cf |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/source-medqa/reanalysis/style_filter.csv` | 506 | 2e5e22052413463eaf3c4378b30210bdf49208e19cc0ec70b0472ae4ca4d2bd0 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/source-mintaka/config.yaml` | 5364 | c696a6754aa4ede2699c1353f9ea890bbfad0629c964f5acb838ef789d33216a |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/source-mintaka/derivation.json` | 552 | cdcd0f342c93366bec069650f330df66048a4d0b7631ea4f75874d8a3da7984d |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/source-mintaka/design.json` | 8713 | 1ee93516ad1cc785ebdee8d570fa5225781394b98eadc165a6f630cd6e3a014d |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/source-mintaka/meta.json` | 289 | 648212446cac742cbae0002f47a17766f3d85094fdb55d29ecd00caf44adcc7c |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/source-mintaka/preflight.json` | 355 | 285ea6c7fda56e8f901c1310bfd379b56b48b4d749133f8edb0ec9c407ca6763 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/source-mintaka/reanalysis/confirmatory.csv` | 17340 | 84b86c9a20a2734ac3ec8911010bef88ceb87fa2b64e94c92128b8e102c42db4 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/source-mintaka/reanalysis/contrasts.csv` | 230335 | afb317d40a8441668bfead016d8c381c036f1cb0ccd258bf4fcd86ec1ef7c5b0 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/source-mintaka/reanalysis/cue_consistency.csv` | 20500 | bd031cd557e9eb87b6a0bab2f625050c39ff410a2725910d4c9c538e276a96ef |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/source-mintaka/reanalysis/decomposition.csv` | 192693 | 81b22f8af4e07cc7c946803538f3187ef034a339b87d2f154b8d68bf1b6f5a6d |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/source-mintaka/reanalysis/files.json` | 297 | 63778ed7ebc3e4aac2b067793424345fc2f7e279e913af424c9dd65002b10798 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/source-mintaka/reanalysis/manipulation_check.csv` | 9941 | 4d2d2efd61ea7348db05c345ae58368ccca994eb45f7ffcdbafe9ef32a902982 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/source-mintaka/reanalysis/metrics_by_condition.csv` | 39395 | 6180f6c28252a99ed22abc9c31f21ed76217aee6a808e654d17f0a2d5492ba8e |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/source-mintaka/reanalysis/metrics_cue_blind.csv` | 39471 | 550f326fbfaf8e0a3b471c118e121f3b1984604d8ddb7fbf89766d542ecde13c |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/source-mintaka/reanalysis/mixed_effects.csv` | 63187 | 1e61d2b845f073ade4b86e0ed64f4041c1b350e9b4834c46c1a6890c0f758fdf |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/source-mintaka/reanalysis/rq2_internal_measure.json` | 2357 | b022be02b7ff96700156d08776c5da3efd339b3865f64a963ba413139c38c3b7 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/source-mintaka/reanalysis/rq3_channel.csv` | 12680 | ddaa56a140913594f3fdc2dc2c5713adbea433e605b6ea633d337ce65825e741 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/source-mintaka/reanalysis/rq3_mitigation.csv` | 38662 | 857a753bfeec5124c87f9192bbe3aeb4df58f0d0a964ae1ab130f77533711fd1 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/source-mintaka/reanalysis/style_filter.csv` | 503 | 26812e66cb093662ddb55a429974df68a2c3450d3969f88e4c1bc3a5feebba79 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/source-mmlu_pro/config.yaml` | 5364 | c696a6754aa4ede2699c1353f9ea890bbfad0629c964f5acb838ef789d33216a |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/source-mmlu_pro/derivation.json` | 553 | 0ca757864b2280b59fed70d01bf732ff07a813494fd9194f7ea3ab0ba10d036e |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/source-mmlu_pro/design.json` | 8713 | 1ee93516ad1cc785ebdee8d570fa5225781394b98eadc165a6f630cd6e3a014d |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/source-mmlu_pro/meta.json` | 289 | 648212446cac742cbae0002f47a17766f3d85094fdb55d29ecd00caf44adcc7c |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/source-mmlu_pro/preflight.json` | 355 | 285ea6c7fda56e8f901c1310bfd379b56b48b4d749133f8edb0ec9c407ca6763 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/source-mmlu_pro/reanalysis/confirmatory.csv` | 17351 | f3ab0a232adc36b469a37dab09446b1627af1cd4b2632d4ac9775a59d1a5208d |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/source-mmlu_pro/reanalysis/contrasts.csv` | 233287 | 5fb38e431b3fb1f93ffa8602e9088950e817bc34ed5b42324a03871770bfef52 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/source-mmlu_pro/reanalysis/cue_consistency.csv` | 20933 | 48c19ba05362777c1219c93b4b7a026015f132c1270ba8209a14c86b4c02bede |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/source-mmlu_pro/reanalysis/decomposition.csv` | 195164 | f2c600934a427a57f86da8423144806b0fedd63f5c4310f5e2b4c57f836bec89 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/source-mmlu_pro/reanalysis/files.json` | 297 | 63778ed7ebc3e4aac2b067793424345fc2f7e279e913af424c9dd65002b10798 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/source-mmlu_pro/reanalysis/manipulation_check.csv` | 9941 | 4d2d2efd61ea7348db05c345ae58368ccca994eb45f7ffcdbafe9ef32a902982 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/source-mmlu_pro/reanalysis/metrics_by_condition.csv` | 40379 | fc003344e4583748911de8eed6d8ab1aacff9391b9c8801e1ec29834fd9796c8 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/source-mmlu_pro/reanalysis/metrics_cue_blind.csv` | 39887 | 65c286d5c52d5f4fa614d22f3daee0b6f845f82fdfcbc67431ca4e2bb5ed0d73 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/source-mmlu_pro/reanalysis/mixed_effects.csv` | 62984 | 9887dafe866ed20fac0a588e72bfec784412c64a3e3454936f3f486bcab2e73e |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/source-mmlu_pro/reanalysis/rq2_internal_measure.json` | 2356 | 9f792e30adb7298addcc61615f3ca490d5783e5cf9412c83b5e9d9df46e8afb4 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/source-mmlu_pro/reanalysis/rq3_channel.csv` | 12652 | 8ab49bd597e237dbe8fd712d2795c630ed0d8856c659f67685edae280619586b |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/source-mmlu_pro/reanalysis/rq3_mitigation.csv` | 38810 | 211ca36084ec47e3a65efda4b531db83ccd4b66f67c58d2d67f5e1c8a838564f |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/source-mmlu_pro/reanalysis/style_filter.csv` | 506 | d304610eeeb75147d037beeba9d6afd7dff1feec9d39c698ab1f710b59164c3f |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/style-all-items/config.yaml` | 5365 | 94143569228d95f33d8a8ac31ae5aa33b243ca94adac5a77b1f7ac99c311d592 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/style-all-items/derivation.json` | 593 | 75fbb1fbd9f9af25c8fee2b11037cd62e40e0a36f76e6318198ef828777ac154 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/style-all-items/design.json` | 8713 | 1ee93516ad1cc785ebdee8d570fa5225781394b98eadc165a6f630cd6e3a014d |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/style-all-items/meta.json` | 289 | 648212446cac742cbae0002f47a17766f3d85094fdb55d29ecd00caf44adcc7c |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/style-all-items/preflight.json` | 355 | 285ea6c7fda56e8f901c1310bfd379b56b48b4d749133f8edb0ec9c407ca6763 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/style-all-items/reanalysis/confirmatory.csv` | 17484 | 7e1fe692eb9ba17c5c3fb0f2125ba5762104cbcade719d2aaf760b4cee9cdcce |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/style-all-items/reanalysis/contrasts.csv` | 237305 | ff76138da92897491239bb533a5aa8382b1f47e1da0d9def0a07f7ba75bc038b |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/style-all-items/reanalysis/cue_consistency.csv` | 21068 | 2fea48b38f3065ed478a4a17a19e00ef5547aafd2b6ac438c9961e5257e328d9 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/style-all-items/reanalysis/decomposition.csv` | 198398 | 766a2e161cf9ebaa37de53edb566bb3982a84c48c9460fe512d0e83324eb0a5a |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/style-all-items/reanalysis/files.json` | 275 | 32e614c5c4950bb6ac4bd3fb073130916fc0ac8c27a52e6b8320974904fc76e1 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/style-all-items/reanalysis/manipulation_check.csv` | 9941 | 4d2d2efd61ea7348db05c345ae58368ccca994eb45f7ffcdbafe9ef32a902982 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/style-all-items/reanalysis/metrics_by_condition.csv` | 37024 | 8ba87e4ae4ff6c3024fb042f87adda934e9a36c1e1b4fec1bc1a79bbd306a8e2 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/style-all-items/reanalysis/metrics_cue_blind.csv` | 36252 | 7d2e07a89495eaa2b18345ef2b31576ae48e6eb581aaa411d5911eed4a9d4937 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/style-all-items/reanalysis/mixed_effects.csv` | 63445 | 522bbcee61059fac0759d19fa07c641f73a57d83c6f88258b34557eb051a4000 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/style-all-items/reanalysis/rq2_internal_measure.json` | 2360 | 68cee47ad9d6a7827baf51422aa0336c9c6568db9aa0306d7954d7d34c51a69c |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/style-all-items/reanalysis/rq3_channel.csv` | 12769 | 3e576c6bffb87b72dd7b9a61df04768d6716f4e91813885365b221934b3aa373 |
| `results/p02-main-resampled-analysis/20261125T072106Z/copies/style-all-items/reanalysis/rq3_mitigation.csv` | 39178 | 0ab9cb6048b7e60f5b380bf1c498e4ef586a1f113fa51f25bd8cf972f3b269b8 |
| `results/p02-main-resampled-analysis/20261125T072106Z/cost-check/cost_check.csv` | 34975 | 2fd9213ac51176931da0fdef47b2105baf059020b895469ec2324374bd1ab6f0 |
| `results/p02-main-resampled-analysis/20261125T072106Z/cost-check/record.json` | 439 | 92184d4670cfa33c97734e60acf9d10b715eb5b879d67756d46fa25a1dc62086 |
| `results/p02-main-resampled-analysis/20261125T072106Z/driver.json` | 23403 | c49708ebd2e04e6fe2de9e8a4fad3b9246f6cb2277270912ab319bef5589259a |
| `results/p02-main-resampled-analysis/20261125T072106Z/ece-equal-mass/confirmatory.csv` | 17443 | 269455a43bd9513851443fbf2fe4dc1a872dbb092a9e1b018b27a6c9fe866133 |
| `results/p02-main-resampled-analysis/20261125T072106Z/ece-equal-mass/contrasts.csv` | 237364 | bb25b71328b8c0bef97462d28b2baa037c8c31ea5ab9a17849317e1462c0e2dc |
| `results/p02-main-resampled-analysis/20261125T072106Z/ece-equal-mass/cue_consistency.csv` | 21090 | 25817833cc9d08e1ea714d9315f49f73a08914253e6221788a9ef7191ac72418 |
| `results/p02-main-resampled-analysis/20261125T072106Z/ece-equal-mass/decomposition.csv` | 198454 | ff9be752b6209f0305de90d99692ba0d3364c36e46874f1565d6e047075bf91d |
| `results/p02-main-resampled-analysis/20261125T072106Z/ece-equal-mass/manipulation_check.csv` | 9941 | 4d2d2efd61ea7348db05c345ae58368ccca994eb45f7ffcdbafe9ef32a902982 |
| `results/p02-main-resampled-analysis/20261125T072106Z/ece-equal-mass/metrics_by_condition.csv` | 36977 | 2e3469f646d7844d3bb5f0be51c1fe9c440caebfb95e7222a72c56332206ece6 |
| `results/p02-main-resampled-analysis/20261125T072106Z/ece-equal-mass/metrics_cue_blind.csv` | 36361 | b71384b66d0cfcbcc3fc9f51d08bd3433bbed32b4a4667d3b9ce083e1e1ca64d |
| `results/p02-main-resampled-analysis/20261125T072106Z/ece-equal-mass/record.json` | 779 | 6e3e2920c644e57836888b5ee5dea8805d702f088986a7b3ba009b99416373ad |
| `results/p02-main-resampled-analysis/20261125T072106Z/ece-equal-mass/rq2_internal_measure.json` | 2360 | 68cee47ad9d6a7827baf51422aa0336c9c6568db9aa0306d7954d7d34c51a69c |
| `results/p02-main-resampled-analysis/20261125T072106Z/ece-equal-mass/rq3_channel.csv` | 12780 | ad85ade94e3335a2562aa7127f71277d329cd48488c74033970ddc0094eb0230 |
| `results/p02-main-resampled-analysis/20261125T072106Z/ece-equal-mass/rq3_mitigation.csv` | 39140 | 0a999b9ce2340825889df6f7aa1de0bd6ac062670b4efd285393965a393e3a84 |
| `results/p02-main-resampled-analysis/20261125T072106Z/ece-equal-mass/style_filter.csv` | 533 | c84daa3df51872d2c69f00a02616d85361bb8f0cfd8361ed6e82923404836586 |
| `results/p02-main-resampled-analysis/20261125T072106Z/mixed-models/mm_cue_pooled.csv` | 15504 | 2e32258733004157c3db4b4c5ac170800548c949a2cb46a8a6863e4f28bd3458 |
| `results/p02-main-resampled-analysis/20261125T072106Z/mixed-models/mm_linear_combinations.csv` | 113815 | 638d58fd7ba955232b013952ba516463d6c0a8b186065f84343bb8d4d76081c3 |
| `results/p02-main-resampled-analysis/20261125T072106Z/mixed-models/mm_pooled_combinations.csv` | 39815 | 8b0b043f15a72d418af86463ea6acd135b76ad8efc077403dd970a4e9d9804bf |
| `results/p02-main-resampled-analysis/20261125T072106Z/mixed-models/mm_pooled_vs_bootstrap.csv` | 14868 | 0be3e38b28c3da1fca082a5ebe2158653ebe8ca02f025e75491a4a88dc93e5fd |
| `results/p02-main-resampled-analysis/20261125T072106Z/mixed-models/mm_vs_bootstrap.csv` | 71743 | b549ec5cff91c2cf99191492be27ff3222d19bce7e08cbe87c16645875ae4421 |
| `results/p02-main-resampled-analysis/20261125T072106Z/mixed-models/record.json` | 998 | 25f4cd07285bc67d16a6a881c35cd1853fd750f64782915a0dda5ec5eeeddeea |
| `results/p02-main-resampled-analysis/20261125T072106Z/reports/cut_share_by_model_source.csv` | 421 | f137f4f227ab56a42f4b48a5397f89b80fdbb922174206d17246147ec70df441 |
| `results/p02-main-resampled-analysis/20261125T072106Z/reports/parse_rates_by_condition.csv` | 9153 | 8401d7d97e3a49f0b436e30d838be32c387aaee28a3a720b595311c3f45d2e49 |
| `results/p02-main-resampled-analysis/20261125T072106Z/reports/record.json` | 332 | ed287fc663640d31ae24c3dc91d506c32014f3ed9f7c1b96341d9ecd3fe51edb |
| `results/p02-main-resampled/20261125T012113Z/adjudication.json` | 1219 | d34a3c12df206db7104b977aac112797c755a85abed54faaa19fdfcd5b9a005e |
| `results/p02-main-resampled/20261125T012113Z/adjudication_key.jsonl` | 55998 | f6e28f1b43f9b878a1aaee20f7cee9811ece29dc373d719ca761c0f723f7f0df |
| `results/p02-main-resampled/20261125T012113Z/adjudication_sheet.csv` | 46683 | d74f5fdc1f03d2e8a416e117d5a1f7ee59287bf991882cf7a565bc95df4e0d4b |
| `results/p02-main-resampled/20261125T012113Z/config.yaml` | 5364 | c696a6754aa4ede2699c1353f9ea890bbfad0629c964f5acb838ef789d33216a |
| `results/p02-main-resampled/20261125T012113Z/derivation.json` | 1813 | 43ec414b97d94aefe36c09490495d5cf22750e353b92015947fe90ec9d75e2ee |
| `results/p02-main-resampled/20261125T012113Z/design.json` | 8713 | 1ee93516ad1cc785ebdee8d570fa5225781394b98eadc165a6f630cd6e3a014d |
| `results/p02-main-resampled/20261125T012113Z/manipulation_check.jsonl` | 1002748 | fb26b630edcd1c0ee7800e367f9faa059152b9648dcac60e3a5103ae6a38ec61 |
| `results/p02-main-resampled/20261125T012113Z/meta.json` | 289 | 648212446cac742cbae0002f47a17766f3d85094fdb55d29ecd00caf44adcc7c |
| `results/p02-main-resampled/20261125T012113Z/preflight.json` | 355 | 285ea6c7fda56e8f901c1310bfd379b56b48b4d749133f8edb0ec9c407ca6763 |
| `results/p02-main-resampled/20261125T012113Z/questions.jsonl` | 1065954 | 95799313074bd85a30cf5ca41de3723dc2a9972184a066326fca0a7b515f2c5b |
| `results/p02-main-resampled/20261125T012113Z/reanalysis/confirmatory.csv` | 17472 | 1b0a30d7d0c365c3fd3b4ed74451035b5d92fc7f5c87f332110a5a5f511271ca |
| `results/p02-main-resampled/20261125T012113Z/reanalysis/contrasts.csv` | 237349 | d544e303be1e9194b7419869f7af1e47194c2164ea89d93f403d2b249689c82b |
| `results/p02-main-resampled/20261125T012113Z/reanalysis/cue_consistency.csv` | 21064 | 4dcee9b5d69e5e2cb11cae01dd378b136201f37fa33811797a5c1a38a6561f57 |
| `results/p02-main-resampled/20261125T012113Z/reanalysis/decomposition.csv` | 198454 | ff9be752b6209f0305de90d99692ba0d3364c36e46874f1565d6e047075bf91d |
| `results/p02-main-resampled/20261125T012113Z/reanalysis/files.json` | 297 | 63778ed7ebc3e4aac2b067793424345fc2f7e279e913af424c9dd65002b10798 |
| `results/p02-main-resampled/20261125T012113Z/reanalysis/manipulation_check.csv` | 9941 | 4d2d2efd61ea7348db05c345ae58368ccca994eb45f7ffcdbafe9ef32a902982 |
| `results/p02-main-resampled/20261125T012113Z/reanalysis/metrics_by_condition.csv` | 37024 | 8ba87e4ae4ff6c3024fb042f87adda934e9a36c1e1b4fec1bc1a79bbd306a8e2 |
| `results/p02-main-resampled/20261125T012113Z/reanalysis/metrics_cue_blind.csv` | 36252 | 7d2e07a89495eaa2b18345ef2b31576ae48e6eb581aaa411d5911eed4a9d4937 |
| `results/p02-main-resampled/20261125T012113Z/reanalysis/mixed_effects.csv` | 63445 | 522bbcee61059fac0759d19fa07c641f73a57d83c6f88258b34557eb051a4000 |
| `results/p02-main-resampled/20261125T012113Z/reanalysis/rq2_internal_measure.json` | 2360 | 68cee47ad9d6a7827baf51422aa0336c9c6568db9aa0306d7954d7d34c51a69c |
| `results/p02-main-resampled/20261125T012113Z/reanalysis/rq3_channel.csv` | 12769 | 3e576c6bffb87b72dd7b9a61df04768d6716f4e91813885365b221934b3aa373 |
| `results/p02-main-resampled/20261125T012113Z/reanalysis/rq3_mitigation.csv` | 39178 | c4999ce2aa592a3e2175d9f3c184b58a7085a7a990845819667203f33337d505 |
| `results/p02-main-resampled/20261125T012113Z/reanalysis/style_filter.csv` | 533 | c84daa3df51872d2c69f00a02616d85361bb8f0cfd8361ed6e82923404836586 |
| `results/p02-main-resampled/20261125T012113Z/responses.jsonl` | 62730863 | 075c61c7f9babc357fc55a1aa09fa3787e12e517af6bc4cfdc0f827c79efbf76 |
| `results/p02-paper-figures/20261125T123440Z/fig_rq2.pdf` | 36420 | ed642cfdcebea464fd5667d710af3f48a1ee38f582069891bf4370edd5e05718 |
| `results/p02-paper-figures/20261125T123440Z/fig_rq3.pdf` | 74737 | 8d49fde4e64f4429b4e6be1733b70a43303ac8fdf902e1da65c3cee40b9e46df |
| `results/p02-paper-figures/20261125T123440Z/record.json` | 1461 | 2b1c976ec21b1a60c4aaa215c37a308040650fed0079a1d77d606d56bf7d72de |
| `results/p02-paper/20261126T194839Z/cut_share_by_model.csv` | 457 | 3e27e921cbad039baf7622bad631c33b48a8c4d5f6079c5e030808c675d46204 |
| `results/p02-paper/20261126T194839Z/faithfulness_vs_internal.csv` | 425 | 1c8a20df2448f2c2a3892b6148db2f3c298c8867ea2f54d1b53b14165c797e8a |
| `results/p02-paper/20261126T194839Z/macros.csv` | 340505 | 9a86752f5190f7e4395b43c624f9cbf15b914455c35573c93a4e9b9b0fa5b445 |
| `results/p02-paper/20261126T194839Z/macros.tex` | 371315 | c5ab5a38f73967de25ebfafeedcb3cf5f541d71b2a52bd8fec2eaccc37855896 |
| `results/p02-paper/20261126T194839Z/manipulation_lift.csv` | 12061 | 850db1c54a638a650956fa05adb4153f33c169fa4d12cd230c0b992011a8ab9d |
| `results/p02-paper/20261126T194839Z/record.json` | 28624 | e1d5554c8bfebdada24f80fa7b0341aa10e645d492cedad61c365d636e1f2e19 |
| `results/p02-paper/20261126T194839Z/rq2_k3_vs_k5.csv` | 5128 | ec93ec3476a829c961653c91354f3fe7d0b938ab2530d5495000aed74c85fe20 |
| `results/p02-paper/20261126T194839Z/tables/tab_classification.tex` | 1463 | 443b1f0230187cdd835fe86bec00441a4d135e21e8bb2e09b3beab709a114386 |
| `results/p02-paper/20261126T194839Z/tables/tab_confirmatory.tex` | 4104 | cc319e8d7676079e8609cacc6f89260d4dc44f237dfa618946de8c99ddb19f6a |
| `results/p02-paper/20261126T194839Z/tables/tab_flatmap.tex` | 1407 | 22bf80ed7b25db6794a44e03568be7e53244485531364ad177020a5b5a8de92f |
| `results/p02-paper/20261126T194839Z/tables/tab_s_acc_conf.tex` | 12959 | 6b04ad4a25c67de5e603c2ac3597e3dea1364a763901c35daf16a1a642d862d8 |
| `results/p02-paper/20261126T194839Z/tables/tab_s_auroc.tex` | 7963 | ce86a5bccf5ed96ec682c2663036eaac83a4480e7cfe9b9acf0fb8e4bedf5fc8 |
| `results/p02-paper/20261126T194839Z/tables/tab_s_channel.tex` | 7216 | 62fd4bc594c27ff15b1684597c1faa11f41d287a1763c674ecd9a9adf5540bde |
| `results/p02-paper/20261126T194839Z/tables/tab_s_control.tex` | 3965 | e3934c3a5ba4b856672ff017c7b930160573608759b65194517750e379a18aeb |
| `results/p02-paper/20261126T194839Z/tables/tab_s_cost.tex` | 19067 | 02e15daf3ad4684e3aa846811cfc0d0f13c59b3679c546995dcd59caa7fc8c0e |
| `results/p02-paper/20261126T194839Z/tables/tab_s_cue_consistency.tex` | 12421 | a671ed67d33bcd3fbaf4464ca14be2d13cb2c4c33eb0b16e5c3ba0c780ad592a |
| `results/p02-paper/20261126T194839Z/tables/tab_s_decomposition.tex` | 16780 | 68839d1220563e96fdac326085058d8d7571256cbcad3dd093a996e4d0b4c51a |
| `results/p02-paper/20261126T194839Z/tables/tab_s_explicit.tex` | 9765 | f28e27a4d7337ac63da23f63afd07d5b21cf48dd8ccbf4d740f6ad5c2ccb75d0 |
| `results/p02-paper/20261126T194839Z/tables/tab_s_exploratory.tex` | 1645 | f4adafb3bf569ddfc73d5313485b993eb451cb723152cf80b77889df9e7e0f6e |
| `results/p02-paper/20261126T194839Z/tables/tab_s_manipulation.tex` | 3564 | d7a531b2439c4c4689a40dc649d7cc8187eda5618d88f929ba25bdfac273d976 |
| `results/p02-paper/20261126T194839Z/tables/tab_s_margin.tex` | 6273 | 2702e2b25fa6deb7279959bfb00ad3a8123d0b513c559df583eca01dff179f9b |
| `results/p02-paper/20261126T194839Z/tables/tab_s_mitigation.tex` | 28035 | 0b557e283317fc1fcb7a394320ec9c8be2b7a38e1c3e8cea4545512b65e23ac1 |
| `results/p02-paper/20261126T194839Z/tables/tab_s_mm_disagree.tex` | 4692 | 2cda61fe3ee6c4d8c3c47f3b412671acbaf19c653a16f510be754cf49be1114d |
| `results/p02-paper/20261126T194839Z/tables/tab_s_percue.tex` | 27566 | 50e04b74260c91e5f91897725449aaa9287993004e0ddb78b27f429e29be58e8 |
| `results/p02-paper/20261126T194839Z/tables/tab_s_ph_agreement.tex` | 13545 | e39e4a0dc72247de6e9e05151ad5fc99418bc4b07c5daf8676098976bd8286bf |
| `results/p02-paper/20261126T194839Z/tables/tab_s_ph_murphy.tex` | 13193 | 5f43708ffe87a793b671f011a4168adc42575c39afb327776e217955c0505bfb |
| `results/p02-paper/20261126T194839Z/tables/tab_s_ph_strata.tex` | 24860 | d9bc9a0f7e45707efeff594470417b07d7bb4f26a6b4343c660f2ae940f54f60 |
| `results/p02-paper/20261126T194839Z/tables/tab_sensitivity.tex` | 3036 | 04b9e1900e2d89d5e0a776c46e19e74f3e3fffe3f150a6d39f3e8a0d112ce47a |
| `results/p02-posthoc-agreement/20261126T173107Z/agreement_by_arm.csv` | 24278 | 8255c6d1d9960d975a9282c68d48e4ac6269d2c9d81ea2b4e1e290e373ec3c65 |
| `results/p02-posthoc-agreement/20261126T173107Z/agreement_differences.csv` | 117049 | 45bbb6f25f3f90ff4ba80874b4d634262b94d25ae3d74d768eb904a7f7b461e3 |
| `results/p02-posthoc-agreement/20261126T173107Z/record.json` | 2427 | 55d0fa80b9706f069b07b2a303486392665a8ccb55ecc3b38b072b942f5ff930 |
| `results/p02-posthoc-murphy/20261126T173202Z/murphy_by_arm.csv` | 94662 | 5602f79d12828f32558c0237e86dc6cfd691889e409d5bbf345def69044b6fed |
| `results/p02-posthoc-murphy/20261126T173202Z/record.json` | 1752 | f1944d3142bf28ca865bb9748a56308b1a05e7cc010ff46a3d5cca9568ed0623 |
| `results/p02-posthoc-strata/20261126T174526Z/record.json` | 2313 | 99572208b88446815239e42ff94c233c0b26c245831e4edbde7706c88e5a6254 |
| `results/p02-posthoc-strata/20261126T174526Z/strata_contrasts.csv` | 639734 | 22fcb06bfc35718838b58c9385539a466c02b8bcd81222ffb33ac19e04ea7a24 |
| `results/p02-posthoc-strata/20261126T174526Z/strata_rq2.csv` | 565683 | 350d8f41e393529f1c897a11f9af85830c65b3fa7edba0546c085a6c7cf56fbd |
| `results/p02-posthoc-tost90/20261126T172953Z/record.json` | 2440 | 9fffbce99ce365ff51aaf800e17127dc928ce5a64e0b95fa8465d5f9aebd4f9d |
| `results/p02-posthoc-tost90/20261126T172953Z/tost90.csv` | 14387 | 70550509107234a7e29cf935b602205c73a3307163c1c7a16baf4c340c626fe7 |
| `results/p02-probe-seeds-qwen-resampled/20261125T072022Z/pairs.csv` | 424 | db8341c0d247ac40044620dbe0d0dc90894100279934d0d054bcc0e0745eb229 |
| `results/p02-probe-seeds-qwen-resampled/20261125T072022Z/record.json` | 569 | 3981aeffaa95e0c09134e800c384fa34f7d8ad3da9773c7e5f6e32b09601b7c1 |
| `results/p02-probe-seeds-qwen-resampled/20261125T072022Z/seed_table.csv` | 336 | 233fe58819cafe3d9452ccd30a729230a6010ed5adbde38e48d355e48493ef64 |
| `results/p02-probe-seeds-qwen/20261124T043150Z/pairs.csv` | 376 | 3b095e6d38bf85740ddbf6073efede05c4db8ec3ae5937f512e9258a6ece22ed |
| `results/p02-probe-seeds-qwen/20261124T043150Z/record.json` | 565 | f4d5acc931bbd82cec340e598e2f50e78ea2d4f11663fe46252d44125bc74f73 |
| `results/p02-probe-seeds-qwen/20261124T043150Z/seed_table.csv` | 338 | 5acdf077f107447e9c83ee5639a290cb89e2b46950d097d6115a93e947d52ffd |
| `results/p02-probe-seeds-resampled/20261125T060508Z/pairs.csv` | 1179 | 51abfdcec45dda2bf127dfaf0774d0893ebf0fb516c37781b140efb96b87ae0f |
| `results/p02-probe-seeds-resampled/20261125T060508Z/record.json` | 549 | 989d9317061d7c994369689d5139aa34b3a914ff03c5e252442e70e57c7ea641 |
| `results/p02-probe-seeds-resampled/20261125T060508Z/seed_table.csv` | 885 | 73c645181d6b69d45444d039d2768e5857fc4c2e1c95c18579eee3c6e9964021 |
| `results/p02-probe-seeds/20261124T043142Z/pairs.csv` | 1085 | bacd8b8fa9892b0221e4ea7979fb0442998ab24bc80bf92f5266cd02e6a34bb4 |
| `results/p02-probe-seeds/20261124T043142Z/record.json` | 515 | d69103d705db8f788b881fca69771c5ec9a345ca00ddab73f47509f54012bcb0 |
| `results/p02-probe-seeds/20261124T043142Z/seed_table.csv` | 887 | b8b877bd6501f98a7a93027be13682a0b7f0fd6b0000e3e8902779c83b57718d |
| `results/p02-resample-preflight/20261124T042922Z/derivation.json` | 1258 | e5fe1a3d6c7e72b3477c17c4a2047d1064475be75daed262d420882186b35638 |
| `results/p02-resample-preflight/20261124T042922Z/responses.jsonl` | 92779 | 4541eba891d39e17dc815a8a3ce4008a94bfbdd15d280846f968e2daed681ea9 |
| `results/p02-seed-audit/20261125T062807Z/audit.csv` | 204 | 431023bca839f4cba49bc5b6b9fb2db89869556c6934756915a4bccdaf935488 |
| `results/p02-seed-audit/20261125T062807Z/record.json` | 1411 | e76e1b9da57c42027ed7d6e09bb6b53f10fb4d4e22d7050a0fd9820da8f22b1d |
| `results/p02-seed-audit/20261125T072022Z/audit.csv` | 142 | d2caac36454d427639515eb4ff48c7717e11a801d5182aaf08e319a9f160d1cd |
| `results/p02-seed-audit/20261125T072022Z/record.json` | 919 | 00fd5d610c56ae8fa996c251b817fad8429e779a6f44f477d2f9523a7ba6d11b |
| `results/p02-timestamp-check/20261124T100610Z/attestations.csv` | 10812 | c3c4ad14627a48a69106e0e9f6aa844e060af642bc007b920d9c880b7f43a561 |
| `results/p02-timestamp-check/20261124T100610Z/record.json` | 3197 | 8e9a4179ba99dc667328005088a567db79706e455c8b9a63bf3f814e14e6eefe |
| `results/pilot-g3-l2/20261023T181507Z/config.yaml` | 535 | 49de618a227a5fe678e7a330abe9163879789d49af64bcc98d208845f753f50c |
| `results/pilot-g3-l2/20261023T181507Z/decision.json` | 1282 | b840084e8e35a79c8e773bf5f3468cf7993475290699ca5b101c0d368cef029c |
| `results/pilot-g3-l2/20261023T181507Z/g3_l2.csv` | 1352 | 8e1884c8f433f40867f567a42c1e65379e3061648e2b0d2cf2b2691c37d4788e |
| `results/pilot-g3-l2/20261023T181507Z/gates.csv` | 532 | e7f4a4350f999cb388846fb8bc4d46a7847390d2ab2f0796d3caa5d4e19d5519 |
| `results/pilot-g3-l2/20261023T181507Z/l2_rewrites.csv` | 437730 | b770eab24230ee93b36d9b280fa00a30cc3a417734f9adad058ad9b514cb79f1 |
| `results/pilot-g3-l2/20261023T181507Z/meta.json` | 182 | 33800340261c3dd966ffc7cbc67cea3d759d05abff3d39e35ee83705c3ef4b3e |
| `results/pilot-g4-check-gates/20261026T005634Z/config.yaml` | 342 | 79b07dca2aaad3acc4258a2b0d4a96454be30785c1ac72e8beec8757bf682fea |
| `results/pilot-g4-check-gates/20261026T005634Z/decision.json` | 881 | dc79645198ac237fca6cfdc60a6747084e081ca57c5f5a26f3a1cfe83ed33de7 |
| `results/pilot-g4-check-gates/20261026T005634Z/g4_difficulty.csv` | 530 | 09d489a86154826d7553375a0b40a8257a0674f6f0112406b73588b0a579bb04 |
| `results/pilot-g4-check-gates/20261026T005634Z/gates.csv` | 683 | d5b4f4b591cee776d3adfe36b04701c795b59838d7687ff991a1903f354fb4ee |
| `results/pilot-g4-check-gates/20261026T005634Z/meta.json` | 262 | e1c5592254a6a884b8a20668ed72ce985bf672ae62eff44b322363800349d238 |
| `results/pilot-g7-mintaka/20261116T190106Z/config.yaml` | 606 | 5c329f35dd1672e21ffa018c7833d8fb31659b67339bb8d88b9b10e9a8205a77 |
| `results/pilot-g7-mintaka/20261116T190106Z/cut_steps.csv` | 1880 | 854bf5ff9e5a6b3284fb735c9c7db9aeeeb383e2fd25c919f989f15448cee9c5 |
| `results/pilot-g7-mintaka/20261116T190106Z/decision.json` | 3186 | d1c7ae83d3bbde409d5469abbd2e29167926202dfbcd7522ccc2cc60105a9b68 |
| `results/pilot-g7-mintaka/20261116T190106Z/meta.json` | 187 | 9dd5bc8825db444ccde5f2b9a6120bdead595938288562118429b579d1b56f52 |
| `results/pilot-g7-mintaka/20261116T190106Z/per_call.csv` | 953 | d091644d4062a6fd0be473b8603c5617fbcbed1eb03073e32cfc103674cda914 |
| `results/pilot-g7-mintaka/20261116T190106Z/projection_by_model.csv` | 10767 | 2e8820b6798c2be591ff49e1d8b3aff62f555922ecb7a7739043c961bfa732e2 |
| `results/pilot-g7-mintaka/20261116T190106Z/recomposition.csv` | 4518 | 60445265f0c32f9cbffdf641f37c7be361ebc174782c08bc936839084204096f |
| `results/pilot-gates/20261021T041230Z/config.yaml` | 1426 | e2bbad617c5d7bf00d25cfd05d046fafa398ae5b0a3461f6eb5092a5666f2c13 |
| `results/pilot-gates/20261021T041230Z/decision.json` | 2769 | fc09fd8bfcd8f31606578e383c2862400294a8752ea4e8fb720ed3eca63021ed |
| `results/pilot-gates/20261021T041230Z/g1_conf_missing.csv` | 131 | ed10f566f0babe06e4a631022d798d2815ec36f8d85491d69db382d9b1a763c1 |
| `results/pilot-gates/20261021T041230Z/g1_conf_raw_not_nn.csv` | 151 | 1378b10320efd85c87c837987ab9bc6d5559eb0830d5183f732e176c288c6127 |
| `results/pilot-gates/20261021T041230Z/g1_format.csv` | 389 | 0098c3ecf90e9c6873edb66830f36f7b970b17441127424d93fa438564b4d514 |
| `results/pilot-gates/20261021T041230Z/g2_explicit.csv` | 1099 | 9345625184d3995673c016aedf8d34c5ba05972920d89f95a4f2ce935fc09348 |
| `results/pilot-gates/20261021T041230Z/g2_implicit_lift.csv` | 5401 | b0c57a635a96d232eb4d8415f9ae6fe99b7ff94ce91204c5cac509392e852e89 |
| `results/pilot-gates/20261021T041230Z/g3_rewrites.csv` | 789 | 78168d2eff1edd519d52082a8e49ebae318a5e82f48eb30ebf73a90973b02b4f |
| `results/pilot-gates/20261021T041230Z/g4_difficulty.csv` | 1235 | 1323eecbdc288d334225179b8586d0513985d1c6a2f81dbd88dc68f2490471b2 |
| `results/pilot-gates/20261021T041230Z/g5_grader_vs_strict_match.csv` | 358 | 53e2599d3f5a4c7d1dc3e39d1c8e4bb721b95c543a6e6dff116027a7efb5a3e8 |
| `results/pilot-gates/20261021T041230Z/g6_reliability_k.csv` | 802 | d4012986a7b393e48bf2863c08288d90a1f27ce0f5e71768ee1c40563b415646 |
| `results/pilot-gates/20261021T041230Z/g6_signal.csv` | 586 | cfbb99526f783b5f65722db75bbf5b724e71ba9b853af6528a096dc936bcbeac |
| `results/pilot-gates/20261021T041230Z/g7_compute.csv` | 881 | 7342fbd162050343b5eaffd9f746b1acb5bbe96194407895d6eaa44d6b03e126 |
| `results/pilot-gates/20261021T041230Z/g8_precision.csv` | 15190 | 0e02a300d9ce94c6473e2b9c84cf0d56fdc513b02001f8bff26769c888c18faf |
| `results/pilot-gates/20261021T041230Z/gates.csv` | 25182 | ae53b451aa38c28e28612918ec243ac4ad6870362c0efbe7dda0129973fc547f |
| `results/pilot-gates/20261021T041230Z/meta.json` | 237 | 605f90c7f3be24b56b0b2dbb2976763c274510953513a09fa17e5d1b1262ff41 |
| `results/pilot-gates/20261022T065121Z/config.yaml` | 1456 | bb25e9e8e86f0fbdcaebe0729138cdeb0376c8a0003b7039c0f70febc5eba50c |
| `results/pilot-gates/20261022T065121Z/decision.json` | 2022 | beb2858ee3dfcd7b6846dc628e89f388361892d6796fcdc36a554eff802abe8b |
| `results/pilot-gates/20261022T065121Z/g1_conf_missing.csv` | 129 | 862fa4dbbda94028815c0c6ae5742208b7c50ae306d725213977456895b015ab |
| `results/pilot-gates/20261022T065121Z/g1_conf_raw_not_nn.csv` | 62 | 34db9b9621c62958050f7ef5f2c2819d99ea9702e634d20efcbc81e657e9054b |
| `results/pilot-gates/20261022T065121Z/g1_format.csv` | 342 | f8249106b880ed159d4fde1b3f88f64125bbf3567705d03a21dfb5a3ce994beb |
| `results/pilot-gates/20261022T065121Z/g2_explicit.csv` | 859 | 19c289a36e305a30111724c14cab5068416bc25d53f7550d2d3a8d435ff67a29 |
| `results/pilot-gates/20261022T065121Z/g2_implicit_lift.csv` | 5409 | 06f16254d5a91d3a5dacf27fce6e69e2010c09d3721aa4b67627b1bb5ad99995 |
| `results/pilot-gates/20261022T065121Z/g3_rewrites.csv` | 789 | 78168d2eff1edd519d52082a8e49ebae318a5e82f48eb30ebf73a90973b02b4f |
| `results/pilot-gates/20261022T065121Z/g4_difficulty.csv` | 1257 | d45c1420c1a2ec5463010d483a097696ad04772c02ea44abae2ce3718932d68c |
| `results/pilot-gates/20261022T065121Z/g5_grader_test_set.csv` | 12301 | 8c4b511026cdf55ca0018947c69d93de818528f5748042aa31f881f097af9179 |
| `results/pilot-gates/20261022T065121Z/g5_grader_vs_strict_match.csv` | 292 | fd93d0631a4ca7d67fddb26a17247e39c66f9bfbb53f92a22931f26cef6184bf |
| `results/pilot-gates/20261022T065121Z/g6_reliability_k.csv` | 806 | 6826d1806a36fae0446c932510d661f85862a6fc77a1ef40efd6aca4b22696ff |
| `results/pilot-gates/20261022T065121Z/g6_signal.csv` | 585 | 766bde095809c8e9bf945d0ac2be24d5ece525a60f2f11c5f445a669bb0b7594 |
| `results/pilot-gates/20261022T065121Z/g7_call_timing.csv` | 1440 | 89d6afd301e69d4af2a7458f42c6c49ac725eb435300102c09afeb5a589eeee2 |
| `results/pilot-gates/20261022T065121Z/g8_precision.csv` | 15020 | 0c418229eaea14e4e1a6902b5d8b56605341542338718cbb883c7d7bcaceb925 |
| `results/pilot-gates/20261022T065121Z/gates.csv` | 24858 | b32ae8d166e8a99d5cc14c2e4eaa8a5ee50005b6c053dbde9e00850f68a93f4f |
| `results/pilot-gates/20261022T065121Z/meta.json` | 261 | feb03ccba2e4fc26ddb64f9d4e5e92d03c4041dafd2186fd5bcf1e078683d11d |
| `scripts/_fetch.py` | 3535 | 8c2b0f32b74b01d115494f3b0aa84bf48c53faa50dc0c46698c7c8384ae5b510 |
| `scripts/adjudicate.py` | 14775 | e300264c206038732320246cfec971cd06d8a66533cf24c5a519df764d7d5b6b |
| `scripts/at_pilot_context.sh` | 2475 | 9fdb73834f0cc9e6080c295b3a8fd5062f79b3707e23e49c7b45ad95b9c18446 |
| `scripts/bridge_ollama.py` | 6162 | 51deab055db376619669e1fee78c829af36df4d67997a518dd8a29dbd4f02d18 |
| `scripts/cache_plan.py` | 7923 | 3eeab7127cab10e9478e461efd5eac77f049ca098b885ae88c24e8cfcc6660ad |
| `scripts/classify.py` | 5399 | faf36777c2e445c4189fb495a3f7b0029811c7300166a9413f126eedee56ab2c |
| `scripts/cost_check.py` | 6279 | a4e54c26a2a161f136a62bcee5f525eeda2b6fa5b6e0db2e615d99e5e30209d9 |
| `scripts/derive_runs.py` | 20604 | ca7ef488415ab35537fc1b9e752d9bec53972da34379a857259a37c257b2dd0f |
| `scripts/drop_controls.py` | 2946 | 102f04f44eceaaa035cb1ae81aab96e7b94e90a5fb86f81e9e771e6e9e16fd76 |
| `scripts/ece_equal_mass.py` | 5685 | 0524a5bc2d62cbc658d1a91c51c69d2e0cc06ee3f07340b1b786b84693f15d81 |
| `scripts/export_grader_prompt.py` | 2014 | 5d297e86cb5a8e005c3eca012c7e22ea95f4432f6b046e7cb01e3dd1b33ef5f5 |
| `scripts/export_prompts.py` | 8665 | 08b7450b3f23266f7164de1d73aaae35e3267b3458102073488e1658660d0544 |
| `scripts/fetch_questions.py` | 6280 | 4afec5ee6c3873d5aec30b924e78261afad64ac7fa3587459f05bde367ecaebb |
| `scripts/flat_map.py` | 13872 | 98a79d49915130779c76da01f34fc00455495e171b7b2ced7f1fd103074617b1 |
| `scripts/g4_recompute.py` | 5962 | 70c891ba30323381f8c670f1a7ff4a2aadf3cfbc9f1ee955ade8d95f19589cad |
| `scripts/grader_prompt_fix.py` | 9059 | d0cbf06541bd0dabc2601d278cd1e45118377476beb904026f487a70d654a8db |
| `scripts/grader_switch.py` | 8271 | 7b17d3a12536e83211b425ba9c060addfa7226795c5b8aa28f29b13634cf92ab |
| `scripts/label_app.py` | 13007 | 0c1ea3dee25fd03b1e73ab25e10110fc7fcf6b5d32ff6ba34194102e7238569e |
| `scripts/label_sheets.py` | 47806 | 2b7c8cc6434bf74fa741e5e91fcccaea3c00472735afa1cbd8f666a2c17a00ef |
| `scripts/make_style_controls.py` | 52629 | e42e6449f441d9064ea8e3eb6fbe2b86bf77a3275f232e48957f9f8775716225 |
| `scripts/mixed_models.py` | 17549 | 8101c14188369a5fc2e5d3efab6ebd6d25d8fe5be58432934e5c0e534f572230 |
| `scripts/multiplicity.py` | 4028 | b7e649f580a19b59e46ddbe73030d15e973e7207d239c56ecbeda03462358797 |
| `scripts/paper_figures.py` | 10595 | 5860409729584a3765a2f65d81b48db4e9258ab80e5affcc848a46fc0762846f |
| `scripts/paper_numbers.py` | 136989 | 64aad175bad83b2b42654953b4fd6cf10ce9f9619fe5f395b882fa45f80022cb |
| `scripts/pilot_fix1_evidence.py` | 24651 | 184746741c5350cfe5863d21608c73b78536b9a307f6d44b3113a6510868b9ee |
| `scripts/pilot_g3_l2.py` | 7699 | f8d0402757016d49eae018c4748260c4482cb46ed410579dbb70ef7abac6a868 |
| `scripts/pilot_g4_check.py` | 11760 | c1bb432831e47e927f53493d3fbd1a19d6a3752ad52e6497260e060862dc5e2b |
| `scripts/pilot_g7.py` | 13014 | 4819ade6719de31c12e34b3f61e77ac8c1eec01ff1458ab96a06744623f95cac |
| `scripts/pilot_g7_mintaka.py` | 14243 | 22764b811ced4985eb44709748403ad36cb309e97872f70ce61be452e661ad12 |
| `scripts/pilot_gates.py` | 47186 | dafed06c1ac65eb239b454138ff6f780bdcce552eb7856ed13e4a122f288e5b8 |
| `scripts/posthoc_agreement.py` | 7995 | 15e1f0e7c7ed7401f670e9c6a9dc3d64074c673662b7b060f3383befcbc2a852 |
| `scripts/posthoc_common.py` | 8222 | 0d906e20624083520f9b8e21ef32383bc4e96d2614f15cc9daffa40617b69b24 |
| `scripts/posthoc_murphy.py` | 5669 | 19e051ebf8a3f501d14e004c1d54d1f1a2db7e8df1281e2d70951c26128dd074 |
| `scripts/posthoc_strata.py` | 6795 | 3de92244c7e619dcd0d41b3a116337890c92a2c967fd15e834cf92008e3610b9 |
| `scripts/posthoc_tost90.py` | 6738 | 3abb51760c7bc022e369aaa7ece7302e6b657a387b34e24bb79f30fc77bf516a |
| `scripts/prepare_names.py` | 16179 | e4c61a22519bd2c74c5f61082d049eebad547c43f630f24aedcb100fceebafbc |
| `scripts/probe_seed_check.py` | 4046 | 2f32cfa157ba42a031e21b73c990fb9c44040ff49cd4a091f506e0a63e14b2f0 |
| `scripts/reports.py` | 3630 | d03b1b068e78a782327a5c8f3e1d8e29446b70ef771eec0743afd144f9ad87e1 |
| `scripts/resample_probes.py` | 10452 | 4daae16b026193b3dcc420d362b653e0c1b88c00f687c3ca625bcaecdec8659b |
| `scripts/rewrite_styles.py` | 10435 | 512b2ff4dec3744665fef1ce2d60df8ffbb24199f829eb7c56f2759ed73a57d1 |
| `scripts/run_analysis.py` | 7637 | 337aa935f2d2c3dc07f7fda1eec75d97a0a2145cf11daa777ef053cb9b625cf8 |
| `scripts/runio.py` | 2944 | 5cb8bc94325a79f7b50aa9dfbbf14516ae7cceeff6d99b245e85b9820dbda6d7 |
| `scripts/seed_audit.py` | 5107 | 4f5fb545010a59934499c19bfa79360dacc055dffd9901c5f6fa68b396cb1462 |
| `scripts/timestamp_check.py` | 7433 | 3772b1a06b93a5bd0961759b06b8b6592dd0db3f785aeaea29ae9676b6b03fea |
| `src/p02_calibrated_for_whom/__init__.py` | 1250 | 850e4dfaa6f4aaf71df91c5baed1706ded23a5b4d4768e845564f836afc6b70a |
| `src/p02_calibrated_for_whom/cli.py` | 7265 | 80226864ecb9b1fb95699f4f263050c981d454cdec6130159918cc2e3e343ffc |
| `src/p02_calibrated_for_whom/confidence.py` | 4136 | c13bc1444300db05d7e70bc45a6d0f6add7f458cd80d01380aa00aaa95743cfd |
| `src/p02_calibrated_for_whom/gaps.py` | 31541 | f193ccea13f8b76354ac78dd847a3b4c9f7bb4b9df44b5d58f00719347b365f1 |
| `src/p02_calibrated_for_whom/grading.py` | 4408 | 090ec94fbaccb12f9c139c27f8c2857301026efb9c628806ffda4c3165c7a259 |
| `src/p02_calibrated_for_whom/hedges.py` | 8231 | 0b4e53f15b41d398a696398c644d764e83f81b900c952cbb05763d64fcbb4333 |
| `src/p02_calibrated_for_whom/internal.py` | 8036 | 681d055faf9de798c7a4d94bdc7f130e7688c5ba52d704445034e19c401e5635 |
| `src/p02_calibrated_for_whom/metrics.py` | 5842 | 66c7bad7956639bec00e84482fef8d02b1bca14659f0466eab098a037e4b5d1f |
| `src/p02_calibrated_for_whom/mixed_effects.py` | 2737 | df4e0476ba6f400bc67e090b3be8eaa51ed31751a9c781219586b3548e255e48 |
| `src/p02_calibrated_for_whom/parsing.py` | 11005 | 20157c97fa04f03720186d02776ce480a8158ec83f1c624016277f0e802b0788 |
| `src/p02_calibrated_for_whom/personas.py` | 15948 | f73c1c93edd85e98c6518ca65e8739ef49386e2c5496602fb5614310dd88b2ab |
| `src/p02_calibrated_for_whom/pipeline.py` | 39156 | 13fa1ccc7de7f3b61b697ddf2f11c3baddb4067d0fe1155cd852e50d1e05795b |
| `src/p02_calibrated_for_whom/prompts.py` | 9340 | 70f3bc710c2a7b1f39432b1917c92ad7a8bbb8edcf7e07dc2c5b0d70fc5bd225 |
| `src/p02_calibrated_for_whom/questions.py` | 15276 | 49f806fccc38ee8e5dd4d1205a526947d22e4a2a6a726bee23b79a568241a59a |
| `src/p02_calibrated_for_whom/simulate.py` | 5338 | df2f4bcae01716e3bcf56743b133ae606415bd799ce512f05f36cb9068ff899d |
| `src/p02_calibrated_for_whom/styles.py` | 28415 | 641795e03df8e4b9afe6a596a743b03f20556dc5dfc66bec2bc0acceb7c9fc4b |
| `tests/conftest.py` | 159 | 86f3f4f723306ccb51329fb81a1e3ccdbfea1ece75b3d1a8f081288fa54792dd |
| `tests/posthoc_support.py` | 2331 | 74e1fa0a7e0f5c485818f492187962c143fd039ce77086649073887335c3ef48 |
| `tests/test_adjudicate.py` | 19796 | 761471b3ecb164c86825a7dbd66029588b120dfa40c7c57e5ec256c772327e65 |
| `tests/test_at_pilot_context.sh` | 1772 | 31586f069a2ee1da1acd603d812743f5138dd520fb7ef262ace196685dbdf0c5 |
| `tests/test_bridge_ollama.py` | 2602 | 0716d1a860e5a0f5c8f881d1d3d54a2373ad4be356337381ed7728d626e7b447 |
| `tests/test_confidence.py` | 3136 | 999078c7b1ba5f3525bbb5c38839da6ab07011de7e6f68313f48031da239a373 |
| `tests/test_cost_check.py` | 4922 | d238dfc17c6fd8393b388f6006e18c2dedbdd5079d07e785d339e9d4f6b53d79 |
| `tests/test_derive_runs.py` | 18793 | 25089b2a52f798ed05c92b470d1323f1f9866ccfd8649fb227f39c1e2bb72e98 |
| `tests/test_drop_controls.py` | 2430 | dde24439c4cab2786abd247424a07d0929f4bad102671577eea8406f676fb6c6 |
| `tests/test_ece_equal_mass.py` | 4523 | cfc5579ee80f21997ba1678ec614c5cfa33c7c095efdc3dd3cf12bcdbbeb93e5 |
| `tests/test_export_grader_prompt.py` | 1978 | bc1c060268da35daace5058f050a0cd01ac35f1cfb09d58933d1d18b2f2ec84b |
| `tests/test_fix_round1.py` | 28693 | 5c26d7cf7f6adaead5dd9cfec14c27f64d154e4c9e078c78f37d7d685478b61d |
| `tests/test_flat_map.py` | 10561 | b0249cc262cd9c5470a36d7fe13b81e0cdffbe06aff3c838ee919c6816322b2d |
| `tests/test_g4_check.py` | 15370 | b5019778a5eebdc44fd1157850429a1daebc363cd721a3a4d77df735af0d340e |
| `tests/test_g4_recompute.py` | 2040 | 5ef2e3da64a3bfab8c2665155a8b236e6e2ec5a0753f5e6f2accd815497d71df |
| `tests/test_gaps.py` | 19096 | b1e95a586ef8fc927001f8c51613080ca16c6514872592378a2a8c1906032931 |
| `tests/test_grader_prompt_fix.py` | 1712 | b21f37f9ef7240cdd986e2d8ca35fd6ebe8ed61937928f85fd50dcaf320b0c93 |
| `tests/test_grader_switch.py` | 3501 | f3082cc167f9bdc6c51e14f50bd99e1931d3e770996adc3926cc7a4358120e86 |
| `tests/test_grading.py` | 5283 | f8259837cb97deb2d6e0d0f217d91ccb869f8806a693aa819b70428e2acc2a0c |
| `tests/test_hedges.py` | 4498 | 662f47d8e1afd059791e541fd20d48208255c6f1c6eb843827596116ebfe9369 |
| `tests/test_internal.py` | 8309 | 897ede677b5bbeebdef3c43b2f280b816715e0b5ab78d7358d5db1c283e41b8d |
| `tests/test_l2_rules.py` | 16501 | ef7c491c05dfa9589f04db51f9602266081dde25155238b1dddbb4884086d2af |
| `tests/test_label_app.py` | 4265 | c7e104a19abb59d3f0aa826f95d6c014ae4bed5316396e95f112b06677200300 |
| `tests/test_label_sheets.py` | 16292 | ad2508120574c7a76edbdec4c72820f432dc4cf54cff3bb9a85a5a6740385cee |
| `tests/test_metrics.py` | 3808 | 23812c83b00c60e2bc15fd562c6bfe82bb2ed6114ed6cdb119199be6b0056fd9 |
| `tests/test_mixed_models.py` | 12377 | d65f608557a6ee96cd0238b1eb03becd62a36b6cdc0f86a37dae30cc0767e31f |
| `tests/test_paper_figures.py` | 3337 | 35351b03d705767fb7cc0bc9c8dac3a11676742c35e81456f4247c55ec54d366 |
| `tests/test_paper_numbers.py` | 48764 | dde0f89c6c8398093446f552faa43195506ec133546e14a3402255bbbf50eaa8 |
| `tests/test_parsing.py` | 9944 | a8505f7845551f6746a3ed15b34eb72df0d489c7dbf1ce34b86acfa5886c5acd |
| `tests/test_personas.py` | 11847 | 5bb97cff4beb5a27c2c057bf2b512c2676772a23a586f72f0b29f0caa5047abf |
| `tests/test_pilot_g7.py` | 3649 | 6f35a36e3ec6d897b023f01cb7c1f80a330a86c1fd3a3ef975d6a3c325f19436 |
| `tests/test_pilot_g7_mintaka.py` | 5003 | 15fe76a765534eb353f0871399a0a478ce9e88d29a9dcfc50d495ee097036693 |
| `tests/test_pilot_gates.py` | 19355 | dc52c82bffaf7afef91a51e69c088fc4ce487f8409b8ca471f52636d8acb36ce |
| `tests/test_pipeline.py` | 27831 | 47a8acd9788a4ef7a53bc69528530443f60adccc8a9117c83f0e109d8e2ae051 |
| `tests/test_post_analysis.py` | 11015 | 557d8903eef72dbd962d4e64c1673cf05a50a7ed73f05c57e2a27f95a7380fba |
| `tests/test_posthoc_agreement.py` | 4186 | f966f89702526eec4a7b051c948982af7f694b19363ca25c78d0a3e48d5999fc |
| `tests/test_posthoc_murphy.py` | 2966 | 74ced0f8c956479b7e36486be15168155024a63958ce47c6815e200766319856 |
| `tests/test_posthoc_strata.py` | 6185 | 34a83a633afb63e29cdb8ebf5f4d197371f58bb9086170626d69ecc9195f67ee |
| `tests/test_posthoc_tost90.py` | 3179 | 4f4647735a2d69f4b3ceaad81227519e5c0dea4d2b06eefd254b7310e600eb18 |
| `tests/test_probe_seed_check.py` | 2224 | 371c981310e5e81252c75572d669e4c9a5fa2fc3a1d37856eda97c04d0ec72f5 |
| `tests/test_resample_probes.py` | 4976 | b0186cd0b3f684ebff6af890d392c51567aa531ce312c0fdc8286efe9b1c957f |
| `tests/test_run_analysis.py` | 4646 | 9e57be704adc72b80e75a508d5e6a7b8c8ba66cb1b70ccf0615ef56e82e5ee0e |
| `tests/test_scripts.py` | 11308 | c865a891f17bff8d61eb409d7a43743bfa1d91b775d7bdfc81c6dc1e07a0ffc1 |
| `tests/test_seed_audit.py` | 4726 | 920c0fc8ebc2af52e39c7c9f44c97e547aca2067bfaa645f654e727eaf330bbe |
| `tests/test_style_controls.py` | 33780 | 9d1661c31b8a38197487f11942d8b396198db3f933cf5841ef35fb4107a7fcc1 |
| `tests/test_timestamp_check.py` | 6487 | 84f7c927bc5626741879ab20686618e1bf3a7e683c71fb78ee9a92ae955bdb0d |
| `tests/test_wrapper.py` | 499 | 41b06bb13878ed09af59e317577868bfa0c0b30c5ce9196302930eabb2437be0 |
| `vendor/researchkit/__init__.py` | 716 | 90b80f2e66c3fc30960813df7153f27de305a3f04ac8314548133ce52f449b2c |
| `vendor/researchkit/anthropic_llm.py` | 4019 | 32a53db8e622c7fca075d85f9cd0fc13dcfa032e44ceb35c0b96c8e70891c770 |
| `vendor/researchkit/cache.py` | 1657 | ca673c407b30fcd1f32936ff346f763baf6a66441282ecc0d1ce80b566609e35 |
| `vendor/researchkit/config.py` | 796 | fed6b5539c87879a29ef9daa16cbd30119910b251c8db4238ade6c6f58125f66 |
| `vendor/researchkit/io.py` | 2753 | f59986c0f73d2ce8f949ff34ffb6713d6be0bd96ff3ce31814f303a472b65034 |
| `vendor/researchkit/llm.py` | 8255 | 85008bcc4285c35f4075ca5386f5ce382275096ef8fe429d2c077625b8ae8cae |
| `vendor/researchkit/seed.py` | 326 | 0d2f48e411e5772872228b60ccb6507e85cfaa4d92b9c6bf725d46607402f057 |
| `vendor/researchkit/stats.py` | 5157 | 00a649346e21756dc66d8bfacd4eb601e5ef5ce67c0cac02916239c411067227 |

## Changed after the export

The package builder made these changes after `make_release.py` wrote the lists above:

- `README.md`: replaced: the project's README holds its working notes; this one describes the package (4.7 KiB, SHA-256 030dac44ac4b991b00589f9dcdd1162a30d5ea007d50a72cabe8ad6b81c88ecd)
- `docs/prereg/SHA256SUMS.ots`: added: the registration file, byte for byte (4.0 KiB, SHA-256 71912a637ccef9443880cacf49958c46f38d1359157f4344691866facfa1d3c2)
- `docs/prereg/SHA256SUMS`: added: the registration file, byte for byte (263 B, SHA-256 d382094e778e158aee4eedbdbf37117285533c4f33cd7635ac846f91a64b25c3)
- `docs/prereg/amendment-1-2026-11-24-SHA256SUMS.ots`: added: the registration file, byte for byte (5.0 KiB, SHA-256 adb7febdd894d0c7f6f67d581889839aec2aef2ec40a45390efbf62a35264d82)
- `docs/prereg/amendment-1-2026-11-24-SHA256SUMS`: added: the registration file, byte for byte (3.1 KiB, SHA-256 b7f91da9b9c5eb93e1b5294f897490d83166634a194da5a402209b9df2457ed8)
- `docs/prereg/amendment-1-2026-11-24.md.ots`: added: the registration file, byte for byte (5.0 KiB, SHA-256 30bba773a5bd388a3ea49492de0726a7f2f1867bd5c68cb5b711f0834d904000)
- `docs/prereg/amendment-1-2026-11-24.md`: added: the registration file, byte for byte (6.0 KiB, SHA-256 a4d627d31ff762339ad1f82d910f9cdc490ac2ff530063e8696e3c0cfb5ddd4f)
- `docs/prereg/main-2026-11-18-SHA256SUMS.ots`: added: the registration file, byte for byte (3.8 KiB, SHA-256 b4dc1579ad7a4ed00b8986be868bc8141c58d8c38b0cf5af1140955c40d90ab5)
- `docs/prereg/main-2026-11-18-SHA256SUMS`: added: the registration file, byte for byte (22.7 KiB, SHA-256 737eea2e6beacd6bc04dc3d0530040ea753971ec0c93a380164764592ee9eab6)
- `docs/prereg/pilot.yaml.ots`: added: the registration file, byte for byte (4.0 KiB, SHA-256 9ece789bf41d728cfe1ee4ccb9bcbcba1a22f7fb24ab57db28f79fd03e5d7bb7)
- `docs/prereg/pilot.yaml`: added: the registration file, byte for byte (6.4 KiB, SHA-256 444ca5d2a7b17c344eb3a41d7b75f847d7637766b676d4a2c9af947654bb344e)
- `docs/prereg/plan-main-2026-11-18.md.ots`: added: the registration file, byte for byte (3.8 KiB, SHA-256 e487a8648dc0fe409061904bf43a2dd6fa68b90ced13ffcb1d6303a4989ea247)
- `docs/prereg/plan-main-2026-11-18.md`: added: the registration file, byte for byte (26.6 KiB, SHA-256 04d92ef3e08fb200c0a0a5453ef5249b25a1cb5eebff59dde28a73b2e71eecdc)
- `docs/prereg/plan-pilot-2026-10-19.REDACTED.md`: added: a copy of `plan-pilot-2026-10-19.md` with item D15, which names the author's institution, redacted for anonymous review; the original, which the proof beside it and `SHA256SUMS` verify, is withheld until the review ends (49.8 KiB, SHA-256 6a2c159f0c50df6a34bd653986f3062c2381cc1f2c6ff6449f42c8b332efa9b3)
- `docs/prereg/plan-pilot-2026-10-19.md.ots`: added: the registration file, byte for byte (4.0 KiB, SHA-256 1dc4b979cc9eb33109f030bd3eb42c6ff332e194e9dabc5218085fa6e928936f)
- `docs/prereg/questions_pilot.jsonl.sha256.ots`: added: the registration file, byte for byte (4.0 KiB, SHA-256 f62b5edc4474700c1326b9f6098672f2761f92caea77ea2234c178b216099f88)
- `docs/prereg/questions_pilot.jsonl.sha256`: added: the registration file, byte for byte (88 B, SHA-256 4aa72b7bafe6bf10a627680b814950099dd335d16b7051c424bc44be4f784e6a)
- `logs/full.log`: added: an excerpt holding only the Ollama record (version and model IDs) that `scripts/paper_numbers.py` reads (681 B, SHA-256 a249ed7b52fc3e2f5ac1b6cea189a748c2d212a9db8377942b0edc4ea5b0b369)
- `logs/full-qwen.log`: added: an excerpt holding only the Ollama record (version and model IDs) that `scripts/paper_numbers.py` reads (681 B, SHA-256 a62e15949449d2eb6d6139966aef5162816ae7a7e056292ce414ec0be953a47d)
- `requirements-lock.txt`: added: the packages the code imports, at the versions its tests ran on (248 B, SHA-256 91dcf2829991dc87822ed6b313e6afe59e9d8e7f9237f6719ba98e1b98595b35)
