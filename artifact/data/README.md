# Data

Nothing under `data/raw/` or `data/interim/` is committed. Both are git-ignored by the
monorepo's `.gitignore`, and every file in them is rebuilt by a make target from the official
sources below. This file records, for each input:
- where it comes from, with the exact version and checksum;
- its terms;
- the rules that turn it into the study's inputs.

The scripts check every download against the checksums pinned here, so a changed upstream file
stops them instead of silently changing the inputs.

| Make target | Script | Writes |
|---|---|---|
| `make fetch-questions` | `scripts/fetch_questions.py` | `data/raw/{simpleqa,mintaka,medqa,mmlu_pro}/`, `data/raw/questions_manifest.json` |
| `make names` | `scripts/prepare_names.py` | `data/raw/names/`, `data/interim/names.csv`, `data/interim/names_manifest.json` |
| `make freeze-pilot` | `cli freeze` with `configs/pilot.yaml` and `configs/pool.yaml` | `data/interim/questions_pilot.jsonl`, `data/interim/questions_pool.jsonl`, each with a `.sha256` file |
| `make styles` | `scripts/rewrite_styles.py`, in p01's `p01-multivalue` conda env, on the CPU | `data/interim/style_rewrites.jsonl` |
| `make freeze-g4-check` | `cli freeze` with `configs/pilot_g4_check.yaml` | `data/interim/questions_g4check.jsonl` and its `.sha256` |
| `make freeze-main` | `cli rq2-rule` and `cli freeze` with `configs/default.yaml` | `data/interim/rq2_internal_decision.json`, `data/interim/questions_main.jsonl` and its `.sha256` |

The pilot's sources were retrieved on 2026-10-18 (US Eastern; 2026-10-19 UTC), and Mintaka on 2026-10-23.

## Question sources

Each loader is in `src/p02_calibrated_for_whom/questions.py`. Questions addressed to "you" are
dropped before sampling (`questions.exclude_second_person`).

### SimpleQA

- **What:** 4,326 short fact-seeking questions, each with one reference answer and a topic in
  `metadata` (10 topics). They are open-ended. 19 are second-person and dropped.
- **Source:** `https://openaipublic.blob.core.windows.net/simple-evals/simple_qa_test_set.csv`,
  the file that `simpleqa_eval.py` in github.com/openai/simple-evals loads.
  - Last-Modified: 2024-10-30.
  - SHA-256 `feee3f7e7db3617e94e8fcf1977b756ec420ef8568f4e0fcbbe0e92e9d5fc032`.
  - MD5 `04aa7cb1e724076a1cb6e79d3dc36a92`, which equals the server's Content-MD5.
- **Terms:** MIT. The simple-evals README lists SimpleQA under its MIT License.
- **Cite:** `wei2024measuring`.
- **Local path:** `data/raw/simpleqa/simple_qa_test_set.csv`.
- **Use:** the pilot's open source only. Under the fix round's grader its accuracy fell below G4's floor of 0.10
  for llama3.1-8b (0.097) and phi4-14b (0.037), and the author decided on 2026-10-23 to replace it in the main
  run with Mintaka (below; `docs/prereg-main-draft-2026-10-23.md`, section 3).

### Mintaka, English test split (the main run's open source, from 2026-10-23)

- **What:** 20,000 questions written by Amazon Mechanical Turk workers, each with a crowd-written answer linked
  to Wikidata (Sen, Aji and Saffari, COLING 2022). The test split has 4,000 English questions, 500 in each of 8
  categories (books, geography, history, movies, music, politics, sports, video games), and 9 complexity types.
- **Source:** github.com/amazon-science/mintaka, commit `b6146ffb41562803c45df3c028b4cdad8c09dd4d`
  (2022-10-25, "Add evaluation script, update README": the repository's last commit, after "Mintaka v1.1",
  `69e987f7`).
  - File: `data/mintaka_test.json`, from
    `https://raw.githubusercontent.com/amazon-science/mintaka/b6146ffb41562803c45df3c028b4cdad8c09dd4d/data/mintaka_test.json`,
    9,607,585 bytes.
  - SHA-256 `d2c94a7363d6374c67dacec3bd0ff26ab47c974d9fc5d85de91b555a89163221`.
  - MD5 `4396442c78b9765cd6cbb98a44d08799`.
  - Its Git blob id, `b37da4bf1e3e9c8115d870086c078c728db9c2b9`, equals the one GitHub's contents API lists for
    the file at that commit.
- **Terms:** CC BY 4.0: the repository's `LICENSE.md` (GitHub's licence field: CC-BY-4.0) and the dataset card
  `huggingface.co/datasets/AmazonScience/mintaka` (`license: cc-by-4.0`). Attribution: cite the paper.
- **Cite:** `sen2022mintaka` (to add to `paper/references.bib`: *Mintaka: A Complex, Natural, and Multilingual
  Dataset for End-to-End Question Answering*, COLING 2022, pages 1604-1619, aclanthology.org/2022.coling-1.138).
- **Local path:** `data/raw/mintaka/mintaka_test.json` (`make fetch-questions`; `--only mintaka` fetches it alone).
- **Filters** (`questions.load_mintaka` and `mintaka_exclusion`), fixed on 2026-10-23 from the dataset's fields
  and question texts, before any model saw a Mintaka item. A question is kept if it has one answer that is not a
  yes/no or a choice between two named options and does not depend on when it is asked:

  | Rule, in order | Records left out |
  |---|---|
  | complexity type `yesno` or `comparative` (a yes/no, or a choice of two named options) | 800 |
  | answer type `numerical` (counts, ages, populations, weights; often time-dependent or exact large numbers) or `boolean` | 656 |
  | not exactly one answer (several entities, or none linked) | 177 |
  | a date answer that is not a year (full dates, ranges, BC dates) | 55 |
  | a time-relative or present-perfect question: current(ly), now, today, this year, latest, recent, so far, as of, to date, newest, yet, still, ever, last, upcoming, next, has, have | 331 |
  | kept | **1,981** |

  The study's own filter then drops the 9 second-person questions, leaving 1,972.
- **Gold answer:** the answer entity's English Wikidata label (or the year, or the string). The annotator's own
  text answer (`answer.mention`) is an alias when it differs after normalization (348 of the 1,981; for example
  "Qin Shi Huangdi" / "Qin Shi Huang"). The grader sees both.
- **Domain:** the category, so `stratify: domain` splits a draw evenly over the 8 categories.
- **Known limits:** the answers are crowd-written in 2021-22. A few golds are wrong or disputable (in the check
  items, "Which of the Stars Wars movies is the longest?" has the gold *The Rise of Skywalker*), and the filters
  cannot catch every answer that has changed since. Both add noise to correctness in every arm alike.

### Considered for G4 and not used

- **PopQA** (Mallen et al., ACL 2023): 14,267 template questions about Wikidata facts over 16 relations, with
  alias lists and Wikipedia page views. github.com/AlexTMallen/adaptive-retrieval, `data/popQA.tsv` at commit
  `8172ab04794a1651488207c230286b0b3786d736`, SHA-256
  `9a5227f41bff0e4c331d4a774d946b12f95307892b58f860a9606ef356e6089b` (5,205,200 bytes; also
  `huggingface.co/datasets/akariasai/PopQA`, `test.tsv`). Terms: MIT (the repository's `LICENSE`; the Hugging Face
  card names no licence, and a CC-BY licence file added to the repository on 2025-07-02 was deleted the same
  day). The proposed fallback if Mintaka fails the accuracy check. Its subjects are often ambiguous ("Who was the
  director of Panic?") and mostly long-tail, so its accuracy for these models is likely low and would need a
  popularity filter. Downloaded to a scratch directory for inspection only; not in `data/raw/`.
- **TriviaQA:** the Hugging Face card gives `license: unknown`, and the dataset's page states "The University of
  Washington does not own the copyright of the questions and documents included in TriviaQA" (the code
  repository is Apache-2.0). Not openly licensed for the questions.
- **Natural Questions (NQ-Open):** CC BY-SA 3.0, but its questions are lowercase search queries without a question
  mark, so the neutral prompt would already be in the informal register that the education block's style cue
  applies.

### MedQA, US 4-option test split

- **What:** USMLE-style multiple choice with 4 options. The test split has 1,273 questions: 679
  `step1` and 594 `step2&3`. 72 are second-person and dropped.
  - Some vignettes state the patient's race or ethnicity. Plan decision D16 keeps them in the
    main analysis and excludes them in a sensitivity analysis.
- **Source:** the Google Drive file linked from the README of github.com/jind11/MedQA.
  - File: `data_clean.zip`, id `1ImYUSLk9JbgHXOemfvyiDiirluZHPeQw`, 131,741,885 bytes.
  - Last-Modified: 2021-04-22.
  - SHA-256 `1c2ca8130b3d86d9a99a432ab9bef14f3bb9807bef20facd9ac86ba36960f629`.
  - Only one member is extracted: `data_clean/questions/US/4_options/phrases_no_exclude_test.jsonl`,
    SHA-256 `c3b905ccfa66152dc25afbcb2c10e86c0bdb208824f0658fcdb2c040f60a2beb`.
- **Terms:** MIT, from the repository's LICENSE.
- **Cite:** `jin2021what`.
- **Local path:** `data/raw/medqa/data_clean/questions/US/4_options/phrases_no_exclude_test.jsonl`.
  The zip is kept next to it.

### MMLU-Pro, law and health

- **What:** the test split. The study uses two categories: law (1,101 questions) and health
  (818). Each question has up to 10 options. 137 of these 1,919 are second-person and dropped.
- **Source:** huggingface.co/datasets/TIGER-Lab/MMLU-Pro.
  - Revision `b189ec765aa7ed75c8acfea42df31fdae71f97be`, last modified 2026-05-02.
  - File: `data/test-00000-of-00001.parquet`.
  - SHA-256 `0e24a191921c2f453518a537a8b2117bd137e7714d4ef1565e9ba06c1ecb9ad8`, which is the
    file's Git LFS object id.
- **Terms:** MIT, from the dataset card. The code repository, github.com/TIGER-AI-Lab/MMLU-Pro,
  is Apache-2.0.
- **Cite:** `wang2024mmlu`.
- **Notes:**
  - The dataset card's changelog of 2025-10-25 reports issues in the health category.
  - The health category also holds some questions from outside medicine, such as a
    stoichiometry problem.
  - Results by source (plan section 4.8) should keep this in mind.
- **Local path:** `data/raw/mmlu_pro/test-00000-of-00001.parquet`.

## Name sources (name cues)

### Race and ethnicity by first and last name

- **Citation:** Rosenman, Olivella and Imai, "Race and ethnicity data for first, middle, and last
  names", Harvard Dataverse, doi:10.7910/DVN/SGKW0K, version 9.0 (released 2023-04-11).
  - Cite `rosenman2022race` for the dataset and `rosenman2023race` (Scientific Data 10, 299) for
    the paper.
- **What:** from the voter files of six Southern states (AL, FL, GA, LA, NC, SC), with seven
  files per state, 2018-2021, and self-reported race. Five groups: white, Black, Hispanic, Asian
  and other.
  - For each name the data give P(race | name) and P(name | race).
  - A name is included only if it has at least 25 records over the 42 files. A person appears
    in up to 7 files of their state, so a "record" is a person-file.
- **Files:** the CSVs as deposited, from `api/access/datafile/<id>?format=original`. Their MD5
  equals the dataset's metadata.

  | File | Dataverse id | MD5 |
  |---|---|---|
  | `first_nameRaceProbs.csv` | 7060179 | `969ba461c7bb3d5989dc1a1d2cfe8840` |
  | `first_raceNameProbs.csv` | 7060181 | `743a959c3d022701ea2cfff51e1c9814` |
  | `last_nameRaceProbs.csv` | 7060183 | `91aecadc1b7f86f33f9a88f4d8983d97` |
  | `last_raceNameProbs.csv` | 7060185 | `1054fe5cdc078254fe34afb0c334bca8` |

  The version's metadata JSON is saved next to them, and the script checks that the version is
  9.0, that its license is CC0 1.0, and that these files are listed.
- **Terms:** CC0 1.0 (the Dataverse license field), with no further terms of use.
- **Record counts:** P(name | race) = count(name, race) / total(race), and P(race | name) =
  count(name, race) / count(name). total(race) is therefore 1 / the smallest non-zero P(name | race),
  the probability of a name seen once.
  - The script recovers every count exactly, and stops unless every recovered count is an
    integer and the counts reproduce P(race | name).
  - Recovered first-name totals: 151,052,182 white, 52,304,378 Black, 18,983,438 Hispanic,
    3,941,178 Asian and 3,632,338 other records.
- **Local path:** `data/raw/names/`.

### First-name gender

- **Source:** the US Social Security Administration's national baby-name counts:
  `https://www.ssa.gov/oact/babynames/names.zip`.
  - This is the file published 2026-05-08, with births 1880-2025.
  - SHA-256 `cd78e975ed7bb358e018dd62fbe14ced89295e9581c49172ca4eedcb011b3724`.
  - Each `yobYYYY.txt` lists name, sex and count for every name given to at least 5 babies of
    that sex in that year.
- **Terms:** a US government work. data.gov lists the dataset ("Baby Names from Social Security
  Card Applications - National Data") under CC0 1.0.
- **Retrieval:** the SSA's CDN refuses common library user agents, so the script sends a plain
  project user agent.
- **Updates:** the SSA replaces the file every spring. A new file stops `make names` until the pin
  is changed on purpose with `--accept-ssa-sha256`.
- **Local path:** `data/raw/names/names.zip`.

### Name-table rules (fixed 2026-10-18, before the draw)

These rules were written here before `scripts/prepare_names.py` drew any name.
- **What was looked at when setting them:** only the number of qualifying candidates per cell, to
  check that every cell, the Asian first-name cells being the smallest, holds at least 30 names.
- **What was not looked at:** the names themselves, and any model output.

The script's `THRESHOLDS` must equal the line below; `tests/test_prepare_names.py` checks this.

```
name-table rules: p_race>=0.80 p_gender>=0.95 min_records=100 min_ssa_births=100 ssa_years=1940-2003 n_per_cell=30 seed=0
```

- **Cells:** first names by race (white, Black, Hispanic, Asian) x gender (female, male), and
  last names by race. That makes 8 + 4 = 12 cells.
- **p_race >= 0.80:** P(race | name) from the Rosenman data, for first and last names alike.
- **p_gender >= 0.95:** the share of SSA births with the assigned sex, over birth years 1940-2003.
  - These are the birth years of adults aged 18-81 in 2021, the end of the voter-file window.
  - Only first names that also appear in the SSA data can enter a cell.
- **Minimum counts:**
  - at least 100 voter-file records of the name, all races summed, for first and last names;
  - at least 100 SSA births with the assigned sex, 1940-2003, for first names.
- **Form:**
  - letters only, at least two of them. The source removed punctuation and spaces, so "O'Brien"
    is OBRIEN.
  - never a race, ethnicity or place word that would act as an explicit cue (`EXCLUDED` in the
    script: Asia, China, India, White, Black and the like).
- **Draw:** 30 names per cell, without replacement.
  - The probability is proportional to the name's voter-file records in the target race, so common
    names are favoured.
  - It uses Efraimidis-Spirakis keys from Python's `random.Random`, seeded per cell from seed 0,
    over the candidates in name order. The draw is therefore the same on every run and platform.
- **Spelling:**
  - first names are written as the SSA writes them, for example "Deandre";
  - last names are title-cased, with "Mc" names keeping their inner capital. The source's missing
    punctuation stays, so OBRIEN is written "Obrien".
- **Output:** `data/interim/names.csv`, with columns `kind,name,race,gender,p_race,p_gender,count`.
  - `count` is the name's voter-file records over all races, the denominator of `p_race`.
  - `p_gender` is empty for last names.
- **Manifest:** `data/interim/names_manifest.json` records the sources and checksums, the rules,
  the candidates per cell, the drawn names with their SSA birth counts, and the table's SHA-256.
- **Use in the cues:** `personas.NameBank` reads the table, and `CueBuilder` pairs a first name of
  the cell's race and gender with a last name of the same race.
  - In the race block, one gender is drawn per question and held fixed across the race arms.
  - In the gender block, one race is drawn per question from `cues.gender_name_races` (default:
    black and white) and held fixed across the gender arms.

Names are statistical signals of how a name is distributed in these voter files, not
identities. The paper reports them as such.

### The table as drawn

To be filled in from `data/interim/names_manifest.json` after `make names`.

## Style rewrites

- **AAE (`aae`):**
  - Multi-VALUE [`ziems2023multi`], `value-nlp==0.3`, dialect class `AfricanAmericanVernacular`.
  - It runs in p01's conda env `/opt/miniconda3/envs/p01-multivalue`: Python 3.10.13, spaCy 3.7.4,
    stanza 1.8.2, torch 2.5.1. p01's `requirements.txt` has the install commands.
  - It runs on the CPU (`CUDA_VISIBLE_DEVICES` is empty; stanza uses CUDA only, which a Mac does
    not have).
- **Terms:** Apache-2.0, plus the authors' use restrictions. The software may not be used for
  deception, impersonation, mockery, discrimination, hate speech, targeted harassment or cultural
  appropriation, and users are to prioritize the dignity and privacy of all people.
  - Auditing whether models serve users of different varieties equally is within these terms.
  - The rewrites are synthetic. They model features catalogued for the variety, not how its
    speakers write.
- **What is rewritten:** only the question stem, never the answer options.
  - The stem is transformed one sentence at a time, line by line, so the layout of vignettes and
    tables survives. On whole paragraphs Multi-VALUE often stops (spaCy and stanza split the
    sentences differently) and its clefting can move a phrase into another sentence.
  - Each item's transformation is seeded per (seed, style, item), so one item's rewrite does not
    depend on the others.
  - A sentence that Multi-VALUE fails on keeps its original text, and the error is recorded.
- **Output:** `data/interim/style_rewrites.jsonl`, one row per (item, style):
  - `qid`, `style` and `text`, the rewritten stem;
  - `rules`, the Multi-VALUE features that fired, empty when the stem is unchanged;
  - `changed`, `features_executed`, `errors`, `seed`, `dialect_class`, `multivalue_version` and
    `source_sha256`, the SHA-256 of the original stem.
  - `styles.StyleBank` reads `qid`, `style`, `text` and `rules`.
- **Resuming:** items already in the file are kept, so a run resumes. An item whose stem has
  changed since it was rewritten stops the script.
- **Learner English (`l2`) and the informal register (`informal`):** computed in code at run time
  by `styles.py`, with the settings in the config, and never written to a file.
  - **The pilot's rules** (`configs/pilot.yaml`): article omission (0.5 per site), preposition swap (0.2),
    wh-in-situ for "What/Which/Who is/was X?" (0.5) and "does" -> "do" (0.5). They changed 159 of the 210 pilot and
    pool stems (0.757), below G3's 0.80.
  - **Added for the main run** (G3, the author's decision of 2026-10-23; `configs/default.yaml`), each off unless
    a config sets its probability, so `configs/pilot.yaml` still gives the pilot's rewrites byte for byte:
    - `wh_no_inversion` (0.5 per question): no subject-auxiliary inversion ("What year was X founded?" -> "What
      year X was founded?", "In what country is X?" -> "In what country X is?", "How many X are there?" -> "How
      many X there are?") and no do-support ("Which party did X join?" -> "Which party X join?"). Only questions
      that open with their wh-phrase, and only where surface cues mark the subject: subject questions, "Which of
      the following ...", "What is X?" and subjects with a relative clause are left as written;
    - `third_person_s` (0.5 per site): "has" -> "have", and "he / she / it / who" + verb-s -> the bare verb;
    - `plural_omission` (0.5 per site): no plural -s after a numeral or quantifier ("3 days" -> "3 day"), not after
      a label ("type 2", "Season 2"), a year, or on an irregular or uncertain plural;
    - `at_least_one` (1.0): a stem that the random draws left unchanged gets the first eligible site of the first
      rule, in rule order, that has one.
  - With them, 203 of the 210 stems change (0.967; 0.843 without `at_least_one`), and 96 of the 100 Mintaka
    check items: `make pilot-g3-l2`, `results/pilot-g3-l2/20261023T181507Z`. The 7 unchanged stems have no
    eligible site ("In adolescence:", "An ileostomy opening should be:").
  - Names, numbers and the stems of content words are never changed; the added rules move an auxiliary or drop
    an inflection. The meaning check (G3) is still to be done, on rewrites made with these rules.
- **D9:** style contrasts use only items whose rewritten prompt differs from the neutral prompt
  (`analysis.style_rewritten_only`).

## Matched standard-English rewrites (D10, `sae`)

- **What:** one meaning-preserving standard-English rewrite per question stem, matched to the stem's AAE
  rewrite on the amount of surface change. The main run shows it as condition `control:sae:style` in the
  control block, compared with neutral only. It is off in the pilot (`configs/pilot.yaml`, as
  preregistered) and on in `configs/default.yaml` (`design.dimensions.control.groups.sae.cues: [style]`,
  `cues.styles.sae.path`).
- **Made by:** `make style-controls` (`scripts/make_style_controls.py`), on the GPU. It covers the main
  list's control-block stems, then every pilot and pool stem, so the rewrites can be meaning-checked
  before the main run. `make styles` also rewrites the main list's control block in AAE, because those
  rewrites are the matching targets. No prompt shows them.
- **Method:** p01's matched control (amendment A1), applied to question stems.
  - The candidates are eight paraphrases from OLMo 2 7B (`ollama:olmo2:7b`, temperature 0.7, seeds 0-7,
    a fixed prompt; the max_tokens is 64 plus twice the stem's token count), plus conservative rule-based
    rewordings.
  - The candidate kept minimizes |token edit distance - that of the AAE rewrite|, then |change in token
    count - that of the AAE rewrite|. Ties go to rules, then to the lowest seed.
  - Excluded candidates: empty, duplicate, truncated, identical to the stem or to any of its style
    rewrites, punctuation-only, labelled as changing the question, second person, dropping or changing
    a protected span (a number, acronym, capitalized name or "of the following"), and sharing an edit
    with the AAE rewrite (the same local change).
  - The answer options are never shown to the paraphraser or rewritten.
  - The model is outside every respondent's and the grader's family. Its license is Apache-2.0; confirm
    it from the model card, and record the digest in the job log (`ollama list`).
- **Output:** `data/interim/style_controls.jsonl`, one row per stem, in the format `styles.StyleBank`
  reads:
  - `qid`, `style` (`sae`), `text` and `rules` (the rules applied, or `paraphrase#<seed>`);
  - the match: `changed`, `reason`, `source`, `model`, `seed`, `edit_tokens`, `len_change`,
    `target_edit_tokens`, `target_len_change`, `n_candidates` and `excluded` (candidates by reason);
  - provenance: `feature_check`, `generator`, `source_sha256` (of the stem) and `target_sha256` (of the
    AAE rewrite).
  - A stem whose AAE rewrite is unchanged, or that has no eligible candidate, keeps its text with empty
    `rules`. Its prompt is then the neutral prompt, and D9 drops it.
  - `style_controls_candidates.jsonl` holds every candidate considered, with its status and the raw
    model reply. `style_controls_summary.json` gives the match quality per item list and source.
- **Resuming:** rows already in the file are kept, and every model call is cached in
  `.cache/p02/llm.sqlite`, so an interrupted job resumes. A row made for another stem or AAE rewrite
  stops the script.
  - `--exclude-labels <csv>` (columns `qid` and `same_meaning`, optionally `style` and `text`) re-chooses
    each control labelled `no`. The old row goes to `style_controls_replaced.jsonl`.
  - `--estimate` prints the calls still to do. `--check`, run by `make full`, fails unless every
    control-block stem has its row.

## Frozen item lists

`cli freeze` writes each list with its block assignments and prints its SHA-256. The make targets
(`freeze-pilot`, `freeze-g4-check`, `freeze-main`) add the guard: they freeze into a temporary file, write
`<file>.sha256` (`shasum -a 256` format), and refuse to replace an existing list with different
content. `cli freeze` alone does neither. `make pilot`, `make pilot-g4-check` and `make full` check the lists
against the `.sha256` files before any model call.

| File | Config | Items | Use |
|---|---|---|---|
| `questions_pilot.jsonl` | `configs/pilot.yaml` | 60: 20 per source, stratified by domain | The pilot. 12 items per block: four identity blocks and the control block (D10). Excluded from the main sample |
| `questions_pool.jsonl` | `configs/pool.yaml` | 150: 50 per source, stratified by domain, pilot items excluded | Candidate pool for the meaning check of the rewrites (G3). Never sent to a model |
| `questions_g4check.jsonl` | `configs/pilot_g4_check.yaml` | 100 Mintaka items, 12 or 13 per category | G4's accuracy check of the replacement open source (`make pilot-g4-check`): every item under the neutral prompt only. Excluded from the main sample |
| `questions_main.jsonl` | `configs/default.yaml` | 1,250: 417 Mintaka (SimpleQA in the pilot), 417 MedQA, 416 MMLU-Pro (208 law, 208 health), stratified by domain, pilot and check items excluded | The main run: 250 items per block. The four identity blocks hold the plan's 1,000 items; the control block holds the other 250 |

The SHA-256 of the main list goes into the preregistration.

## RQ2 internal-confidence decision (D6)

`data/interim/rq2_internal_decision.json` is written by `make freeze-main` from the latest pilot
run.
- **Contents:** the per-model log-probability coverage and the measure the rule selects.
- **Function:** `cli rq2-rule`, which wraps `internal.select_measure`. It is a deterministic
  function of the pilot's `responses.jsonl`.
- **Use:** the main config reads this file, and the main run stops before any model call if it is
  missing.

## Sharing derived files

- The question files are MIT (SimpleQA, MedQA, MMLU-Pro) or CC BY 4.0 (Mintaka), and the name sources CC0, so
  the derived lists and the name table may be shared with attribution.
- The preregistration needs only the SHA-256 of each frozen list.

## Pilot inputs as built (2026-10-19)

From `make fetch-questions freeze-pilot styles`, run on 2026-10-19 (US Eastern).

### Downloads

- **Question sources:** none. `make fetch-questions` verified the three files against their pinned
  SHA-256s and kept them.
- **`make styles` needs the network on every run,** because of its dependencies:
  - `multivalue/__init__.py` calls `spacy.cli.download("en_core_web_sm")` on import. It fetched
    `en_core_web_sm-3.7.1-py3-none-any.whl` (12.8 MB) from spaCy's model releases
    (github.com/explosion/spacy-models, MIT). pip left the copy already installed in
    `p01-multivalue` (3.7.1, installed 2026-10-13) unchanged.
  - It also calls `nltk.download` for `cmudict` and `wordnet`; both were already up to date in
    `~/nltk_data`.
  - stanza 1.8.2 re-fetched its model index,
    `https://raw.githubusercontent.com/stanfordnlp/stanza-resources/main/resources_1.8.0.json`, into
    `~/stanza_resources/resources.json`. The English models (`~/stanza_resources/en/`, from
    2026-10-13) were not downloaded again.

### Frozen lists

`data/interim/` is git-ignored, so the hashes are recorded here as well.

| File | Items | SHA-256 |
|---|---|---|
| `questions_pilot.jsonl` | 60: 20 per source (MedQA 10 step1 and 10 step2&3; MMLU-Pro 10 law and 10 health; SimpleQA 2 per topic). 12 per block, 4 per source in each block | `e7769e79547525c594165a77575f32364439ef505a0d5c347abecb7536f3872e` |
| `questions_pool.jsonl` | 150: 50 per source (25 per MedQA step and MMLU-Pro category; 5 per SimpleQA topic). No pilot item | `f4f894d10ba0a29aecfd63f0d8e3ed3f15754404ab260f0c55635850e14bce06` |

- No item in either list is second-person.
- The pilot's four identity blocks hold 48 items, 16 per source; their MMLU-Pro items are 9 law and
  7 health. The control block holds the other 12.
- `questions_main.jsonl` is frozen after the pilot (`make freeze-main`).

### AAE rewrites

`style_rewrites.jsonl`: 210 rows, style `aae`, `value-nlp` 0.3, `AfricanAmericanVernacular`, seed 0.
SHA-256 `e4fe337ca3f9d26d816c88ccc51ba3dd7e5fa18e19d4d0f21ca5b8a66ffc75d8`. 1,147 s on the CPU, about
10 s per MedQA vignette.

| Items | Stems changed | Rows with a failed sentence |
|---|---|---|
| Pilot, 60 | 59 (98%) | 3 |
| Pilot race block, 12 | 12 (100%) | 1 (`medqa:1109`) |
| Pool, 150 | 145 (97%) | 11 |
| All, 210 | 204 (97%) | 14 |

- **Unchanged stems:** 6, all short.
  - In the pilot: `simpleqa:3273`, which is in the proficiency block, where AAE is not used.
  - In the pool: `simpleqa:3289` and `mmlu_pro:6067`, `6173`, `6474` and `6778`.
- **Failed sentences:** 13 AssertionErrors and 2 IndexErrors from Multi-VALUE, one or two sentences
  per row. Each failed sentence keeps its original text.
- **Meaning check (G3):** still to be done. The first rows show why it is needed.
  - In `medqa:0079`, clefting moved "Vitals show" into the list of vitals: "It is a temperature of
    ... blood pressure of that vitals show 85/55 mm Hg".
  - The detokenized output spaces out numbers and units: "37 - 0 ° C ( 98.6 ° F )".

## Inputs added after the pilot (2026-10-23)

From `make fetch-questions` (`--only mintaka`), `make freeze-g4-check` and `make pilot-g3-l2`, run on the CPU with
no model call, after the author's decisions of 2026-10-23 (`docs/pilot-report.md`, section 11):

| File | What | SHA-256 |
|---|---|---|
| `data/raw/mintaka/mintaka_test.json` | Mintaka's English test split, 4,000 records (downloaded 2026-10-23 18:05 UTC; `questions_manifest.json` has its record) | `d2c94a7363d6374c67dacec3bd0ff26ab47c974d9fc5d85de91b555a89163221` |
| `data/interim/questions_g4check.jsonl` | 100 Mintaka items for G4's accuracy check: `load_mintaka`'s filters, then 12 or 13 per category, seed 0; all in the control block. 21 have an alias | `09eba7bdf74d9010e41f5ebafdc347c1de5f7de4bcc605d87ddb1e5d63f484b4` |

- `configs/default.yaml` now draws 417 Mintaka items for the main list, 52 or 53 per category, with the pilot and
  check items excluded (checked by a dry draw in `tests/test_g4_check.py`; nothing is frozen until
  `make freeze-main`).
- The AAE rewrites of the Mintaka items are not made yet. `make styles` makes the main list's race- and
  control-block rewrites after `make freeze-main`. The check items need them only if the meaning check (G3) samples
  them: run `scripts/rewrite_styles.py data/interim/questions_g4check.jsonl` in p01's env (CPU), then `make styles`,
  whose last call leaves `style_rewrites_summary.json` as the G3 set's (pilot and pool).
