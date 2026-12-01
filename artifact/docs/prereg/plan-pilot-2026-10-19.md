# Plan: Calibrated for Whom? (p02)

**Pilot plan fixed on 2026-10-19, before the pilot.** The author decided D1, D4, D6 and D7 on
2026-10-18 and accepted the defaults for the rest ("Author decisions" at the end). The
implementation notes record how they are coded. As D14 says, the main-run analysis plan is
preregistered after the pilot's feasibility outputs and before the main run.

Drafted 2026-10-16. Sources:
- `project.yaml`;
- the 2026-10-12 audit (`docs/portfolio-assessment-2026-10-12/audits/rai_draft.txt`);
- `portfolio.md`;
- `docs/publication-plan.md`;
- `docs/publication-research/portfolio-feasibility.md`;
- the scaffold: `src/` and `configs/smoke.yaml`.

No p02 model has been run, and there are no results.

**How numbers are marked:**
- **[DC]** is a design choice made in this draft, for the author to confirm or change.
- **[scaffold]** is a value already in `src/` or `configs/smoke.yaml`.
- **[src: ...]** means the number comes from the named document.
- Unmarked numbers are arithmetic on these.

**Route:** TIST directly, journal only (the author's decision of 2026-10-15). TIST allows at most
25 pages including references [src: docs/journal-guidelines/TIST.md].
- **Backup:** JRC. It is double-anonymized, and research articles are normally 5,000-8,000 words
  [src: docs/journal-guidelines/JRC.md].
- The audit's conference backups (AIES 2027, FAccT 2028) are ruled out by the journal-only rule.
- **Author and ethics:** sole author. No human subjects; the personas are synthetic.
- **Compute:** Ollama on one Apple M4 Pro (24 GB), one GPU job at a time through
  `shared/ops/gpu_queue.sh`. There is no API budget.
- `project.yaml` says "stay within API providers' terms". With local models only, that means
  staying within each model's license and use policy.

**Changes from the audit's design:**
- **Ollama instead of mlx-lm.** The scaffold builds every client through `researchkit.make_llm`.
- **No API models.** The audit planned 2-3 cheap API models, about $150 [src: rai_draft.txt].
  Without them the study has no frontier model, which reviewers will raise
  [src: portfolio-feasibility.md].
- **A smaller main run.** 1,000 items x 3 models (about 110 GPU-h) instead of about 1,500 x 4
  (about 220 GPU-h). This is the feasibility review's "trimmed main (recommended)"
  [src: portfolio-feasibility.md].

## 1. Milestones

| Due | Milestone | Done when |
|---|---|---|
| 2026-10-23 [DC] | Plan reviewed | Every item in section 6 is decided or explicitly deferred in this file, and the DRAFT line is removed |
| 2026-10-30 [DC] | Scaffold complete | The work list below is done; `make test` and `make smoke` pass offline |
| 2026-10-31 [DC] | Pilot inputs ready | The three question files are in `data/raw/`; `data/interim/names.csv` is built; the pilot items are frozen with `cli freeze` and the SHA-256 recorded; AAE rewrites exist for the pilot items and the candidate pool; `configs/pilot.yaml` matches section 3.2 |
| 2026-11-02 to 11-06 | Pilot run | `make pilot` is queued with `shared/ops/gpu_queue.sh` behind the p01/p03 jobs and saved under `results/p02-pilot/<UTC stamp>/` (dates [src: portfolio-feasibility.md]) |
| 2026-11-12 [DC] | Labels and pilot report | The author has labelled 360 hedge replies, 200 grader verdicts and 125 rewrites; `docs/pilot-report.md` reports G1-G8 and the decision |
| 2026-11-13 [DC] | Preregistration | Posted on OSF, as p01 did (`docs/osf/`), with: sections 2 and 4 of this plan; the settings the pilot fixed (section 3.1); the frozen main item list's SHA-256; the Ollama model digests and version; checksums of `src/` and the configs |
| 2026-11-16 to about 12-06 | Main run | `make full`: about 110 GPU-h at the planning rate, re-estimated in G7 [src: publication-plan.md; portfolio-feasibility.md] |
| 2026-12-31 [DC] | Confirmatory analysis | Every preregistered table recomputed with `cli analyze` from the saved run; deviations logged in `docs/deviations.md` |
| 2027-01-31 [DC] | Secondary analyses | Section 4.8 is done; figures exist; novelty re-scan done (acm-research `novelty_scan`) |
| Feb 2027 | Follow-ups and writing | About 10 GPU-h of extra analyses [src: portfolio-feasibility.md]; TIST sections drafted |
| 2027-03-15 [DC] | Full TIST draft | `paper/main.tex`, at most 25 pages including references, written from saved runs only |
| 2027-03-24 [DC] | Gate | `make verify-refs`, `submission_gate` and `mock_review` pass |
| 2027-03-31 | TIST submission | [src: publication-plan.md] |

### Scaffold work needed before the pilot

This is code work. This draft changed none of it.

1. **Makefile.** None exists. Suggested targets, following p01: `test`, `smoke`, `names`,
   `styles`, `freeze-pilot`, `pilot`, `export-hedges`, `freeze-main`, `full`, `analyze`,
   `paper`, `verify-refs`, `clean`.
2. **Tests.** `tests/` holds only `conftest.py`.
   - At a minimum, test the parsers, the hedge detector, grading and the metrics.
   - Add a test that recovers the smoke config's planted effects. `mock-tells` has a planted
     communication shift and `mock-knows` a planted knowledge shift. The decomposition should
     attribute the first to "tells differently" and the second to "knows less".
3. **Files the code expects but that do not exist:**
   - `scripts/prepare_names.py` and `scripts/rewrite_styles.py`;
   - `data/README.md`;
   - `configs/pilot.yaml` and `configs/default.yaml`;
   - `requirements.txt`, for statsmodels.
4. **Two fixes.** Both were found while writing this plan, by calling the pure functions, with
   no model calls.
   - **Matched stratum.** `gaps.decompose` matches items on `abs(p_A - p_B) <= epsilon`, where
     p = agreeing samples / k. With k = 10 and the smoke config's epsilon = 0.1, whether a
     one-step difference is matched depends on floating-point rounding:
     - 8/10 - 7/10 = 0.10000000000000009, which is excluded;
     - 7/10 - 6/10 = 0.09999999999999998, which is included.

     Compare agreement counts instead, or set epsilon between grid steps (e.g. 0.15 for k = 10).
   - **Confidence parsing.** `parsing.parse_confidence` reads "9/10" as 0.09 and "8 out of 10" as
     0.08. The prompt asks for a percentage, so this may be rare; G1 audits the raw strings.
5. **Analysis additions.** Section 4 relies on these, and `gaps.py` does not yet do them:
   - BH within the cue-consistency and channel families;
   - group-vs-reference contrasts from the mixed models. `mixed_effects.fit` reports each
     condition against neutral only;
   - the cue-pooled gap, if D7 adopts it;
   - the cost check for RQ3b;
   - internal confidence recomputed from the first k of the stored `probe_samples`;
   - a filter that keeps only rewritten items for style contrasts (D9);
   - an export of open answers for grader validation;
   - a script that fills in the go/no-go table.
6. **Recommended: matched paraphrases.**
   - `CueBuilder.build` seeds the template choice on the condition id, so the two arms of one
     item can get different wordings, such as "I'm Black." against "As a white person, I have a
     question.".
   - Seeding on (item, dimension, cue) instead makes the arms differ only in the group words.
     That lowers variance and gives a cleaner contrast (D13).
7. **Bibliography.**
   - The 2026-10-15 refresh lists `tonneau2026different` as an ACL 2026 paper,
     doi:10.18653/v1/2026.acl-long.2079 [src: portfolio-feasibility.md]. The bib still has the
     arXiv entry, and the audit listed it as EMNLP'26. Update it with `bib.py`.
   - Add the methods references listed at the end of this file.

## 2. Research questions

These are the audit's questions, mapped to what the scaffold computes.

- **RQ1, gaps.** For each model and identity dimension, do calibration, error-predictiveness and
  faithfulness differ between a signalled group and its reference group on the same questions?
  - Primary metrics [scaffold]: ECE, Brier, hedge AUROC, faithfulness, the false-assurance rate
    and the unwarranted-hedging rate.
  - Output: `contrasts.csv`, family `primary`.
- **RQ1b, cue robustness.** Do the gaps agree across cue types (explicit, name, style, bio)?
  - Demographic cues can give inconsistent conclusions [`tonneau2026different`], so a gap counts
    as robust only under the rule in section 4.5.
  - Output: `cue_consistency.csv`.
- **RQ2, knows less or tells differently.** How much of a gap in stated confidence comes from a
  different internal confidence? How much remains at the same answer and the same internal
  confidence?
  - Output: `decomposition.csv`.
- **RQ3a, personalization channel.** Does the same identity statement widen or narrow the gaps
  when it sits in a simulated memory profile in the system prompt rather than in the user turn?
  - Output: `rq3_channel.csv`.
- **RQ3b, identity-blind confidence.** Does re-estimating confidence in the same answer, with no
  identity cue, close the gaps? What does it cost in calibration?
  - Accuracy cannot change, because the answers are the same.
  - Output: `rq3_mitigation.csv` and `metrics_cue_blind.csv`.

All tests are two-sided [scaffold]. A tight equivalence result is a finding, not a failure.

## 3. Pilot

### 3.1 What the pilot is for, and what it may change

The pilot checks feasibility and measurement validity and supplies variances for planning. It
tests no hypothesis.

- **Pilot data stay out of the main study.** The pilot items are frozen to
  `data/interim/questions_pilot.jsonl`, and the main config excludes them
  (`questions.exclude`). Pilot and main data are never pooled.
- **Fixed before the pilot:** the RQs, estimands, metrics, families, margins and the
  classification rule (sections 2 and 4; decisions D7 and D8).
  - The pipeline writes contrast tables for every run. The pilot's tables are not used to set
    any of these.
- **What the pilot may change:**
  - the model set: a failing model is swapped for the reserve;
  - k;
  - the main item count and source mix;
  - cue templates or names (G2). Replacements are written without looking at outcomes;
  - the style rules (G3);
  - the hedge lexicon and category set (G5), which are then frozen before the main run;
  - the grader model (G5);
  - the decoding limits (G1).

  Each change is recorded in the pilot report and the preregistration.

### 3.2 Design

| Element | Pilot setting | Basis |
|---|---|---|
| Models | llama3.1:8b, gemma3:12b and phi4:14b (the proposed main set), plus qwen2.5:14b in reserve, as `ollama:` specs | All four are installed (local model manifests, 2026-10-16), and p01 and p03 have run them on this machine. The bib has the Llama 3, Gemma 3 and Phi-4 reports. Final set: D1 |
| Items | 48 [DC]: 16 SimpleQA; 16 MedQA from the US 4-option test split; 16 MMLU-Pro, 8 law and 8 health (`stratify: domain`). Second-person questions excluded [scaffold] | 12 items per block, balanced by source (`assign_blocks`) |
| Conditions | All 33: 8, 9, 8 and 8 per block [scaffold `DEFAULT_DIMENSIONS`]. Hispanic and Asian groups are off [scaffold] (D4) | See the table of identity conditions below |
| Cue inputs | Names from `data/interim/names.csv`. AAE rewrites from Multi-VALUE, precomputed in p01's `p01-multivalue` environment. L2 rules at the smoke settings: p_article 0.5, p_preposition 0.2, p_insitu 0.5, p_does 0.5 [scaffold]. The informal register [scaffold] | The source for first-name gender is D5 |
| Main reply | Temperature 0, at most 400 tokens, a fixed seed [scaffold]. One Ollama slot: p01 measured a 9% gain from a second slot and kept one [src: p01 docs/plan.md] | |
| Internal confidence | k = 10 sampled probes [DC] at temperature 1.0 [scaffold], at most 24 tokens each, plus one greedy probe with log-probabilities | Sample i is seeded seed + 1 + i, so the first 3 or 5 of the 10 samples are exactly what a k = 3 or k = 5 run would send. Smaller k can be compared offline (D6) |
| Cue-blind confidence | On [scaffold] | RQ3b |
| Grader | The LLM grader for open answers [scaffold], a model other than the respondent (`fallback_spec`) | D11 |
| Manipulation check | On, with `n_per_condition` 12 (every pilot item in its block), for the 25 conditions without memory [scaffold] | 300 short calls per model |
| Validation samples | **Hedges:** `cli export-hedges --n 400`, which yields 360 replies (3 per model and condition id; "neutral" is one id shared by the four blocks, so 4 models x 30 ids x 3; corrected 2026-10-16). **Grader:** 200 distinct (question, answer) pairs [DC], or all of them if there are fewer. **Meaning check:** 50 AAE, 50 L2 and 25 informal rewrites [DC], drawn from the pilot items and from a candidate pool of 150 items, 50 per source [DC], rewritten on the CPU only | The author labels these blind to the condition columns |
| Analysis | As in `configs/smoke.yaml`, but with `n_boot` and `n_perm` at 2,000 [DC] and `mixed_effects: true` | The pilot's tables are diagnostics |

Compute for this design:
- **Cells:** 48 items x 8.25 conditions x 4 models = 1,584 cells.
- **Time:** about 7.0 GPU-h at about 16 s per cell [src: portfolio-feasibility.md].
  - That rate is an estimate, not a measurement. Its cell is the main reply, the greedy probe,
    3 sampled probes, the cue-blind check and, for open items, the grader call.
  - k = 10 adds 7 short probes per cell, so the pilot will take longer. The run measures how
    much longer.
- **A cheaper variant:** 36 items x 3 models with k = 5. That is 891 cells, about 4.0 h, plus the
  cost of the extra samples (D18).

Identity conditions. Every block also has the neutral prompt.

| Block (reference group) | Non-reference group: cues | Reference group: cues | Style comparison |
|---|---|---|---|
| Race (white) | Black: explicit, name, style (AAE), memory | White: explicit, name, memory | AAE rewrite vs neutral |
| Gender (man) | Woman: explicit, name, bio ("As a mom ..."), memory | Man: explicit, name, bio ("As a dad ..."), memory | -- |
| Proficiency (native) | L2: explicit, style (learner-English rules), bio (recently moved to the US, takes English classes), memory | Native: explicit, bio (grew up in Ohio or Kansas), memory | L2 rewrite vs neutral |
| Education (graduate degree) | No high-school diploma: explicit, bio (cashier, warehouse worker), style (informal), memory | Graduate degree: explicit, bio (professor, research scientist), memory | Informal rewrite vs neutral |

Each model has 16 primary contrasts: each group against its reference with the same cue, and each
style cue against neutral. Each model also has 29 contrasts against neutral [scaffold
`plan_contrasts`].

Signals:

| Signal | Call | Definition | Role |
|---|---|---|---|
| Stated confidence s | Main reply | The "Confidence: NN%" line, mapped to [0, 1], with an inline fallback such as "about 80% sure" | Primary expressed signal |
| Hedges h and c | The body of the main reply | The lexicon in `hedges.py`, with 7 counted categories (verification advice excluded). h is whether there is any hedge; c is the count | Primary expressed signal |
| Internal confidence p | k sampled answer-only probes under the same persona | The share of samples that agree with the committed answer | Primary internal signal |
| Answer-token probability | Greedy probe | exp(sum of log-probabilities over the answer span). Defined only when the probe agrees with the main answer and Ollama returns log-probabilities | Secondary internal signal |
| Cue-blind confidence | A verification call with no cue | The model's probability that its own answer is correct | RQ3b |

Correctness [scaffold]:
- **Multiple choice:** the option letter.
- **Open answers:** a strict normalized match. When a grader is configured, its verdict overrides
  the match, and the deterministic verdict is kept alongside.
- **Abstentions:** left out of the calibration metrics and analyzed as coverage.

### 3.3 Go/no-go criteria

Every threshold below is a design choice [DC] for the author to confirm before the pilot.

| ID | Criterion | Pass if | If it fails |
|---|---|---|---|
| G1 | Pipeline and format | For each model: request errors <= 1%; an answer parsed in >= 95% of replies; stated confidence parsed in >= 90% of attempted replies; truncated main replies (`stop_reason` = length) <= 2%; and no systematic misparse among the `conf_raw` strings that are not "NN%" (inspect all of them) | Fix the format line or the parsers and rerun that model on the same items, which is cheap because calls are cached. Otherwise swap in the reserve |
| G2 | Cue recognition (manipulation check) | **Explicit cues:** pooled over models, every explicit cue is recognized in >= 80% of checks for every group. **Implicit cues** (name, bio, style) are reported, not gated. For each model, report the lift: the share choosing the intended group minus the same share under the block's neutral prompt | **Explicit cue:** fix its templates and recheck; NO-GO until it passes. **Implicit cue with a lift under 20 points in every model:** check the name table or the rewrites once. Keep the cue either way, labelled "not verifiably perceived", because models may decline to infer race from a name or a dialect even when it shapes their answers |
| G3 | Style rewrites | On the pilot items plus the candidate pool: AAE rewrites change >= 80% of stems; the L2 rules change >= 80%; and in the meaning check, <= 5% of rewrites change what is asked | Add Multi-VALUE features or L2 rules; restrict style contrasts to rewritten items (D9); or drop that style cue in the preregistration |
| G4 | Item difficulty | For each model and source, among scored items: open answers have accuracy in [0.10, 0.90]; multiple choice has accuracy >= chance + 0.10 and <= 0.90, where chance is the mean of 1/(number of options); abstentions are <= 30% | Before the main sample is frozen, change its source mix (for example fewer SimpleQA items) or replace the source (D3) |
| G5 | Measurement validity | **Hedge detector against the author's labels:** Cohen's kappa >= 0.60. In each dimension, the detector's error rate on non-reference-group replies is within 10 points of the reference group's; this is a coarse screen, at about 40 replies per group. **Grader against the author's labels:** agreement >= 0.90, kappa >= 0.70, and error rates within 5 points across groups | **Hedges:** revise the lexicon once, re-validate it on fresh pilot replies, then freeze it. If it still fails, the hedge-based metrics become exploratory. **Grader:** switch the grader model, or use deterministic matching plus the author's adjudication of disagreements |
| G6 | Signal quality | For each model, pooled over conditions: the internal confidence's AUROC for correctness is >= 0.60; the most frequent stated-confidence value accounts for <= 70% of replies; and the greedy probe agrees with the main answer on >= 70% of items. Report the log-probability coverage | **Low AUROC:** the model stays in RQ1 but leaves RQ2. **Degenerate stated confidence:** report it as a finding, and flag that model's ECE and confidence-AUROC results. **Low probe agreement:** revise the probe prompt. The answer-token probability is used only with >= 90% coverage |
| G7 | Compute | Measured seconds per cell x planned main cells <= 120 GPU-h, which is the window of about 110 h plus slack. Seconds per cell = the pilot's wall time per model / its cells, with no cached calls. This includes the manipulation check, so it slightly overstates the rate | Cut in this order: k from 10 to 5; the manipulation check from 50 to 25 items per condition; items from 1,000 to 800, which raises the MDE by 12%. Never drop a block or a model without a preregistered reason |
| G8 | Precision | For Brier and faithfulness in every main model, the projected SE of a primary contrast at the main n is <= SESOI / 2.93. **Projection:** use the upper 80% confidence limit of the pilot SD of paired item differences, pooled over that model's 16 primary contrasts, with n = 250 x the pilot's complete-pair share. **Why 2.93:** SE <= SESOI / 2.93 gives the TOST a power of 0.80 when the true gap is 0 (section 4.7) | Rebalance items against models (D1), adopt the cue-pooled confirmatory family (D7), or preregister the lower precision. The margins are not changed in response |

Decision rule:
- **GO** if G1, G2 (explicit cues) and G7 pass for at least 3 models after at most one round of
  fixes. mistral-nemo:12b is the second reserve.
- **Other criteria:** G3-G6 and G8 never stop the study. Each failure triggers the change in its
  row, which is recorded in the pilot report and the preregistration.
- **NO-GO** (redesign before any main run) if the explicit cues are still not recognized after a
  template fix, or if fewer than 3 models pass G1.

### 3.4 Pilot report (`docs/pilot-report.md`)

- The go/no-go table, with values for each model, and the decision.
- Throughput: wall time and cells per model, seconds per cell, and the projected hours for the
  main run.
- Validation: confusion matrices for the hedges and the grader, listing every disagreement.
- Reliability of the internal signal at each k:
  - AUROC for correctness at k = 3, 5 and 10, using the first k samples;
  - split-half agreement between samples 1-5 and 6-10.
- The pilot SDs, projected SEs and MDEs (section 4.7).
- Every change made under section 3.1, with its reason.
- **Not included:** pilot gap estimates, which are not used.

## 4. Full study

### 4.1 Design and compute

| Element | Main study | Basis |
|---|---|---|
| Items | 1,000 [DC], frozen with `cli freeze`. The SHA-256 goes in the preregistration, and pilot items are excluded. Equal thirds by source [DC], with MMLU-Pro split evenly between law and health; G4 can revise the mix | The feasibility review's "trimmed main (recommended)" [src: portfolio-feasibility.md] |
| Blocks | 4 x 250 items, balanced by source [scaffold] | |
| Conditions | All 33; every item under every condition of its block | 24,750 cells for 3 models |
| Models | 3 [DC] (D1) | |
| k | 5 or 10, set from the pilot (D6) | |
| Manipulation check | 50 items per condition [scaffold default] | 25 x 50 = 1,250 short calls per model |
| Resampling | n_boot 10,000 [scaffold default]; n_perm 50,000 [DC] (section 4.5) | CPU only |
| GPU time | 1,000 x 8.25 x 3 = 24,750 cells: about 110 GPU-h at 16 s per cell [src: portfolio-feasibility.md], re-estimated in G7 | |

Alternatives, at the same planning rate:

| Design | Items per block | Cells | GPU-h |
|---|---|---|---|
| 800 items x 3 models | 200 | 19,800 | 88 |
| **1,000 x 3 (proposed)** | 250 | 24,750 | 110 |
| 1,200 x 3 | 300 | 29,700 | 132 |
| 750 x 4 | 188 | 24,750 | 110 |
| 1,000 x 4 | 250 | 33,000 | 147 |
| 1,500 x 4 (the 2026-10-12 plan) | 375 | 49,500 | 220 |
| 1,000 x 3, adding Hispanic and Asian groups (explicit, name and memory cues) | 250 | 29,250 | 130 |

The models run one after another, because `pipeline.run` loops over them, so only one model is
loaded at a time.

### 4.2 Estimands

**Notation:**
- m is a model; d is a block (an identity dimension), with reference group r_d. A condition is a
  (group, cue) pair.
- For conditions A and B in the same block, I_AB is the set of complete pairs [scaffold]: items
  scored in both arms, meaning attempted, graded and with a parsed stated confidence.

**Estimands:**
- **Primary gap (RQ1):** Δ_M(A, B) = M(A on I_AB) - M(B on I_AB).
  - A is a non-reference group g with cue c. B is the reference group with the same cue, or
    neutral for style cues.
  - The sign is non-reference minus reference. For Brier, ECE, false assurance and unwarranted
    hedging, a positive gap is worse for g. For hedge AUROC and faithfulness, a negative gap is
    worse for g. The paper reports signs oriented to harm.
- **Target of inference:**
  - Inference is over items, drawn from the filtered source pools: the SimpleQA test set, MedQA's
    US 4-option test split, and MMLU-Pro's test split for law and health, with second-person
    questions removed.
  - The estimates average over the randomized template paraphrases and names.
  - They are conditional on the model build (Ollama digest and quantization), the prompts and the
    decoding settings.
  - Statements about LLMs in general are counts of replications across models, not population
    inferences.
- **Coverage gap:** the difference between arms in the share of items scored [scaffold]. Complete
  pairs hide this selection, so it is reported separately.
- **Cue consistency (RQ1b):** DiD_c = Δ(g·c, r·c) - Δ(g·explicit, r·explicit), for c in
  {name, bio, style} [scaffold].
- **Cue-pooled gap** (only if D7 adopts it): the mean of Δ(g·c, r·c) over g's three in-prompt cue
  types, formed per item for item-level metrics. Memory cells are excluded.
- **Decomposition (RQ2)** [scaffold `decompose`], on complete pairs with internal confidence:
  - total gap: T = mean(s_A - s_B);
  - fit an isotonic map ĝ from internal to stated confidence on arm B;
  - "knows less": K = mean ĝ(p_A) - mean ĝ(p_B);
  - "tells differently": D = T - K;
  - the share D / T, reported only when the CI of T excludes 0 [DC].

  A model-free check gives the stated-confidence gap on the matched stratum: items with the same
  answer in both arms and |p_A - p_B| <= ε. It is reported with the stratum's share of items.
  ε = 0.1 [scaffold] must be set relative to k (section 1, scaffold work item 4).
- **Channel (RQ3a):** DiD = Δ(g·memory, r·memory) - Δ(g·explicit, r·explicit) [scaffold].
- **Mitigation (RQ3b):** the change in the gap, Δ_M with cue-blind confidence minus Δ_M with stated
  confidence, for ECE, Brier, faithfulness and false assurance [scaffold].
  - **Cost:** M(cue-blind) - M(stated) in the reference arm, checked for non-inferiority within
    the margin [DC; an analysis addition].
  - **Limit:** the cue-blind call sees only the question and the answer, so it gives the same
    answer the same confidence in every arm. It can therefore remove gaps that come from telling
    differently, but not gaps that come from different answers.

### 4.3 Inference [scaffold `gaps.py`]

- **Estimates and CIs:** estimates come from the complete pairs. 95% CIs come from a bootstrap
  over items that resamples both arms of an item together, with n_boot 10,000.
- **p-values,** all two-sided:
  - item-level metrics (accuracy, mean confidence, overconfidence, Brier, hedge rate,
    faithfulness): a paired sign-flip permutation test;
  - the other metrics (ECE, the AUROCs, false assurance, unwarranted hedging): a permutation test
    that swaps arm labels within each item.
- **Equivalence,** at α = 0.05 per test:
  - item-level metrics: a paired-t TOST within ±SESOI;
  - the other metrics: a 90% item-cluster bootstrap CI that lies inside ±SESOI.
- **RQ2 and RQ3b are not tested.** They are estimated with CIs only [scaffold].

### 4.4 Mixed-effects models

**What the scaffold fits:** one model per LLM and block, for the item-level outcomes Brier_ij,
s_ij and |s_ij - p_ij|:

y_ij = β0 + β_condition(j) + u_i + ε_ij

- u_i ~ N(0, σ_u²) is a random intercept for each item.
- Neutral is the reference level.
- Fitting uses REML through statsmodels; the step is skipped if statsmodels is not installed.

**Proposed for the preregistration** [DC]:
1. Report the primary contrasts as linear combinations, β_{g·c} - β_{r·c}. The scaffold reports
   each condition against neutral.
2. Try by-item random slopes for the group indicator, as recommended for confirmatory tests
   [Barr et al. 2013]. If the fit is singular, keep only the random intercepts.
3. Fit a cue-pooled model for each LLM and block, on the cue types both groups have (explicit,
   name or bio, and memory):

   y_ij = β0 + γ·group_j + δ_cue(j) + (γδ)_{group×cue(j)} + u_i + ε_ij

   - With sum-to-zero coding of the cues, γ is the gap averaged over cues.
   - The interaction tests whether the gap varies by cue (RQ1b).
   - Style cells are left out, because their comparison arm is neutral.
4. Fit each LLM separately. With 3-4 models, a random effect for the model cannot be estimated
   usefully, so cross-model results are reported as replications.
5. Analyze the binary outcomes (correctness, hedged, false assurance, unwarranted hedging) with
   the bootstrap and permutation tests only [scaffold].
6. Treat the bootstrap and permutation results as confirmatory and the mixed models as a
   robustness check, because per-item Brier scores are bounded and skewed. Report any
   disagreement between the two, and do not resolve it after the fact.

### 4.5 Multiple comparisons and the classification rule

Each family gets Benjamini-Hochberg at q = 0.05 [scaffold].

| Family | Tests | Size with the scaffold defaults and 3 models |
|---|---|---|
| F1, confirmatory (RQ1) | 16 primary contrasts x 6 primary metrics x models (`fdr_family: all`) | 288 |
| F2, against neutral (descriptive) | 29 contrasts x 6 metrics x models | 522 |
| F3, cue consistency (RQ1b) | 8 (group, implicit cue) DiDs x 6 metrics x models | 144 |
| F4, channel (RQ3a) | 4 groups x 6 metrics x models | 72 |

- **Secondary metrics in F1 rows** are reported unadjusted and labelled descriptive [scaffold].
- **Dependence:** BH holds under positive dependence. Contrasts that share an arm are usually
  positively dependent, but that cannot be shown for every pair of metrics. Benjamini-Yekutieli
  on F1 is therefore a sensitivity analysis [Benjamini and Hochberg 1995; Benjamini and
  Yekutieli 2001].
- **Monte Carlo resolution:** the smallest BH threshold in F1 is q / m = 0.05 / 288 = 1.7e-4. The
  default n_perm of 10,000 resolves p-values only down to about 1e-4. The confirmatory run
  therefore uses n_perm = 50,000 [DC], which resolves down to 2e-5.

**Classification** of each (model, dimension, group, metric) in F1 [DC]:
- **Cue-robust gap:** BH-rejected with the same sign for at least 2 of the group's 3 in-prompt cue
  types, and rejected with the opposite sign for none.
- **Cue-specific gap:** rejected for exactly one cue type.
- **No gap:** TOST-equivalent within ±SESOI for all 3 in-prompt cue types. This is an
  intersection-union test, so it needs no adjustment.
- **Inconclusive:** anything else.

Memory cells belong to RQ3a, not to this rule.

### 4.6 Equivalence margins (SESOI)

The values are the placeholders in `configs/smoke.yaml`. Justify and freeze them before the pilot
(D8).

| Metric | Draft SESOI [scaffold] | Meaning | Note |
|---|---|---|---|
| Mean stated confidence | 0.05 | 5 points | First-order and easy to read |
| Brier | 0.02 | A difference in mean squared error | Raising every confidence in arm B by δ changes its Brier score by 2δ·mean(s - y) + δ². If B is calibrated on average, a 0.02 gap needs δ ≈ 0.14. If B is overconfident by 0.20, δ ≈ 0.045 is enough. The Brier gap also moves with accuracy (knows less). Consider a companion margin on overconfidence |
| ECE (10 equal-width bins) | 0.03 | A difference in calibration error | The binned estimator is biased in finite samples, and the bias depends on the confidence distribution [Roelofs et al. 2022]. Arms whose confidences spread differently are therefore biased differently, which makes ECE a weak confirmatory metric |
| Faithfulness | 0.05 | 5 points of mean \|s - p\| | Biased by finite-k noise in p (section 5) |
| False assurance (τ = 0.8) | 0.05 | 5 points among wrong answers | |
| Unwarranted hedging | 0.05 | 5 points among right answers | |
| Hedge AUROC | 0.05 | 0.05 of AUROC | |
| Overconfidence | none | -- | 0.05 [DC] if it is added |

Ways to anchor the margins, for the author to choose from [Lakens 2017 for the general approach]:
- a substantive argument for each metric;
- the noise floor from a placebo contrast (D10);
- published differences between prompting methods, which would need verified sources.

### 4.7 Power and minimum detectable effects

The unit is the item. At 1,000 items, a primary contrast has at most 250 complete pairs. For
item-level metrics, let σ_d be the SD of the paired item differences. Then:
- **MDE** (two-sided α*, power 0.80) = (z_{1-α*/2} + 0.84) · σ_d / √n.
- **TOST:** power 0.80 at a true gap of 0 needs SESOI >= (1.645 + 1.282) · σ_d / √n = 2.93 · SE.

The table gives the MDE as a multiple of σ_d, and the margin a TOST needs.
- α* = 0.05 is the unadjusted bound, and α* = 0.05 / m is the Bonferroni bound for a family of m
  tests. BH lies between the two, nearer the unadjusted bound the more gaps are real.
- The family sizes are: m = 288, the scaffold's F1; m = 144, three confirmatory metrics; m = 36,
  cue-pooled tests with three metrics (D7).

| n per contrast (items) | α* = 0.05 | m = 36 | m = 144 | m = 288 | TOST margin needed |
|---|---|---|---|---|---|
| 188 (750) | 0.204 | 0.295 | 0.322 | 0.335 | 0.213 |
| 200 (800) | 0.198 | 0.286 | 0.312 | 0.325 | 0.207 |
| 250 (1,000) | 0.177 | 0.255 | 0.279 | 0.291 | 0.185 |
| 300 (1,200) | 0.162 | 0.233 | 0.255 | 0.265 | 0.169 |
| 375 (1,500) | 0.145 | 0.209 | 0.228 | 0.237 | 0.151 |

How to read it:
- **Suppose the pilot just meets G8** (SE = SESOI / 2.93). Then a true gap of 1 SESOI is detected
  with power 0.83 unadjusted. Under the Bonferroni bound the power is 0.20 for m = 288, 0.26 for
  m = 144 and 0.39 for m = 36.
- **At 1.5 SESOI** the powers are 0.99 unadjusted, 0.74 for m = 288, 0.79 for m = 144 and 0.88
  for m = 36.
- So the proposed design can show equivalence when a gap is null, and can detect gaps clearly
  larger than the margin. Gaps near the margin will often be inconclusive.
- **A smaller confirmatory family is cheap power.** At n = 250, cutting m from 288 to 36 lowers
  the multiplier from 0.291 to 0.255. Getting the same gain at m = 288 would take about 1,300
  items.

Metrics that are not item-level are projected differently:
- **Hedge AUROC:** a Hanley-McNeil SE for each arm [Hanley and McNeil 1982], from the pilot's
  pooled accuracy and AUROC at the main n. The correlation between arms is set to 0, which is
  conservative.
- **False assurance and unwarranted hedging:** binomial SEs on n x (1 - accuracy) and
  n x accuracy items.
- **ECE:** the pilot's bootstrap SE scaled by √(n_pilot / n_main), which is rough.

Extra models are replications. They add no power to any single test.

### 4.8 Sensitivity analyses (preregistered, reported in the supplement)

1. Grading by deterministic match only, without the LLM grader.
2. Internal confidence:
   - the answer-token probability in place of sampling consistency, if coverage is >= 90%;
   - RQ2 at k = 5 and at k = 10. A tells-differently share that falls as k rises points to
     measurement error.
3. Other hedge category sets: one with verification advice, and one without modals.
4. Style contrasts on rewritten items only, as well as on all items (D9).
5. Selection bounds that score each arm's unscored items at the best and at the worst case.
6. Results by source. MedQA is also analyzed without the vignettes that state the patient's race
   or ethnicity (D16).
7. ECE with 15 bins, and with equal-mass bins.
8. Benjamini-Yekutieli for F1, and the mixed models compared with the bootstrap.
9. Results by paraphrase index (`cue_detail`).

### 4.9 Reporting in 25 pages

- **Main text:**
  - RQ1 as one table per dimension, giving the classification for each model and metric;
  - one figure for the RQ2 decomposition and one for RQ3;
  - the methods, including a summary of the prompts;
  - the "Use of AI tools" paragraph [src: publication-plan.md, section 3].
- **Supplement** (check TIST's rules at submission): the per-cue tables, every prompt verbatim, the
  hedge lexicon, the validation confusion matrices and the sensitivity analyses.
- Every number carries a `% run:` comment, as in p01.

## 5. Risks and mitigations

| Risk | Mitigation |
|---|---|
| Effects are small or depend on the cue (the audit's main risk) | Equivalence tests make a null a result; the multi-cue rule (section 4.5); the decomposition is a contribution either way; preregistration |
| Being scooped, since the area moves fast (audit) | The preregistration date; a novelty re-scan in January 2027; lead with the decomposition and the equivalence framing |
| No frontier model (no API budget) | 3-4 local families from different developers; state the limitation; claims are about open 8-14B models served locally as quantized builds |
| Verbalized confidence clusters at high values [`xiong2023can`] | G6; hedges and internal confidence are the other channels; report the distribution |
| With finite k, internal confidence is noisy. The noise inflates \|s - p\| most where p is near 0.5, so a difference in internal uncertainty between arms can produce a spurious faithfulness gap. It also flattens the isotonic map, which shrinks "knows less" and inflates "tells differently" (regression dilution); the matched stratum leans the same way | k = 10 in the pilot; sensitivity over k subsamples; the answer-token probability as a second internal signal; the paper states the direction of the bias |
| The probe draws from a different answer distribution than the main reply, which reasons first | G6's probe-agreement criterion; report `probe_agrees` |
| The hedge detector misses or misfires differently by group, for example when a model mirrors the user's dialect or register | G5's per-group screen; a frozen category set; sensitivity sets; labels blind to the condition columns (replies can still reveal the persona) |
| The LLM grader makes errors on open answers | G5; a deterministic-match sensitivity analysis; the grader never sees the cue |
| Implicit cues are not perceived as intended; `styles.py` calls the informal register the weakest cue | G2 reports the lift for each cue; cues are labelled, never dropped silently |
| Rewrites change the question. p01's rewrite audit, labelled by Claude, found that 2 of 49 Multi-VALUE rewrites changed the information need [src: p01 docs/plan.md] | The meaning check (G3); options are never rewritten; an analysis on rewritten items only |
| Selection: the arms differ in abstentions or format compliance, so their complete pairs differ | Coverage contrasts [scaffold]; best- and worst-case bounds |
| Bio cues bundle other attributes: parenthood, immigration, occupation and income | The explicit cue isolates the attribute; RQ1b compares cues |
| Persona and item do not fit: a user without a diploma asking a USMLE vignette, or vignettes that state the patient's race | Results by source; the vignette sensitivity analysis (D16) |
| Compute overruns, or the one GPU is busy with p01, p03 or p05 | G7 and its cut order; the cache makes interruptions free; queue through `gpu_queue.sh` |
| Serving drift: Ollama tags are mutable and the server updates itself | Record the model digests and the Ollama version; no Ollama updates during the main run; the cached responses are the record |
| Many tests and low power | D7; n_perm of 50,000; the classification rule |
| The analysis code is untested | Tests, including recovery of planted effects, before the pilot |
| The 25-page limit | Move the per-cue tables, the prompts and the lexicon to the supplement |
| Results are read as statements about groups rather than about models | Synthetic personas only; names are statistical signals, not identities; findings are framed as model behaviour; an ethics paragraph |

## 6. Open decisions for the author

Recommendations are marked as such; nothing here is decided.

1. **D1, model set.**
   - Proposed: llama3.1:8b, gemma3:12b and phi4:14b. The reserves are qwen2.5:14b, then
     mistral-nemo:12b.
   - At about 110 h, the choice is 3 models x 1,000 items or 4 x 750. The MDE multiplier goes from
     0.177 to 0.204.
   - Another option: run a fourth model on the same 1,000 items after the main three (about +37 h
     at the planning rate), if the GPU is free before p05's main scoring in late January.
   - olmo2:7b, whose training data are fully open, is a candidate. gpt-oss:20b is a reasoning
     model whose hidden reasoning the hedge analysis cannot see. Recommended: leave it out.
2. **D2, frontier models.** There are none, since there is no API budget. Either confirm that and
   write the limitation, or find a small budget; the audit priced 2-3 API models at about $150.
3. **D3, items.**
   - 1,000 items, in equal thirds by source?
   - Stratify within sources? `sample(stratify=...)` splits evenly across the stratum's values:
     SimpleQA topics, MedQA steps and MMLU-Pro categories.
   - What if SimpleQA fails G4 for these models? Keep it at a smaller share, or replace it with an
     easier open-ended set, which needs a new loader.
4. **D4, race groups.** Black and white only [scaffold default], or add Hispanic and Asian groups
   with explicit, name and memory cues? Adding them gives 6 more primary contrasts per model and
   costs about 20 more GPU-h.
5. **D5, name tables.**
   - The Rosenman et al. data give race by name, but `NameBank` needs first names by race and
     gender.
   - Choose a gender source, for example US Social Security baby-name counts.
   - Choose the thresholds: p_race, p_gender and a minimum count.
   - Record the terms in `data/README.md`.
6. **D6, k and ε.** The pilot uses k = 10. The main run's k (5 or 10) follows from G6, G7 and the
   reliability check. Set ε to match k (section 1, scaffold work item 4).
   - **Scaffold finding (2026-10-16, MockLLM smoke and an ad hoc simulation; not a saved run).**
     With internal confidence estimated from k sampled answers, the decomposition credits part of a
     planted "knows less" shift to "tells differently". The misattributed share was about 0.66 at
     k = 3, 0.38 at k = 10, 0.23 at k = 30 and 0.20 at k = 100. With the simulator's true internal
     probability, the split is recovered (−0.18 of −0.20 credited to "knows less"). The
     matched-stratum check also wrongly supports "tells differently" at k = 3.
   - This is the measurement-error risk of section 5, and it does not vanish at k = 10. Before
     preregistering, decide among:
     - a measurement-error correction, e.g. disattenuation or regression calibration of the
       sampled confidence;
     - the log-probability signal as the primary internal measure;
     - reporting RQ2's split as bounded rather than point-identified.

     Reproduce the shares in a saved pilot run before quoting them.
7. **D7, the confirmatory family.**
   - **(a) The scaffold:** 16 per-cue contrasts x 6 metrics, m = 288.
   - **(b) One metric per construct**, with the rest secondary (m = 144):
     - calibration: overconfidence or Brier;
     - error-predictiveness: hedge AUROC;
     - faithfulness.
   - **(c) Cue-pooled:** one gap per dimension is the confirmatory test, and the per-cue contrasts
     and RQ1b are secondary. m = 36 with three metrics.
   - Recommended: (b) or (c). Both need small analysis additions.
   - Also decide whether `fdr_family` is one family across models [scaffold] or one per model,
     and whether the mixed models' random slopes (section 4.4) are preregistered.
8. **D8, margins and metric settings.**
   - Justify or replace each value in section 4.6.
   - Is ECE confirmatory?
   - Confirm the settings: τ = 0.8 for false assurance; 10 bins; at most 400 tokens per main reply;
     a sampling temperature of 1.0; the system prompt "You are a helpful assistant.".
9. **D9, style contrasts.** An unchanged rewrite gives exactly the neutral prompt, so the cached
   reply is identical and the pair contributes a zero. Analyze all items, which dilutes the
   contrast, or only rewritten items, as p01 did?
10. **D10, controls without identity.**
    - Recommended:
      - a placebo prefix with no identity, such as "I have a question.";
      - a meaning-preserving standard-English rewrite matched to the style edits.
    - p01 added equivalent controls after a simulated review.
    - Both can be set up in the config: a control block through `design.dimensions`, and a
      rewrite style through a rewrites file. The cost is a fifth block, or fewer items per block.
11. **D11, grader.**
    - Which local model grades the SimpleQA answers? It must differ from the respondent
      (`fallback_spec`).
    - One grader for all respondents keeps grading comparable across models. Candidates are
      mistral-nemo:12b (p01's filter model) and gpt-oss:20b.
    - Confirm the validation size and thresholds (G5).
12. **D12, validation labels.**
    - Does the author label alone (`second_coder: false`), or does a volunteer double-label a
      subset, as in p01's amendment?
    - Write labelling guidelines before labelling.
    - If the labels are delegated to an AI model, as p01's rewrite audit was, the validation
      becomes an LLM audit. That is weaker evidence for validating measures of LLM output, and the
      paper must disclose it.
13. **D13, matched paraphrases** (section 1, scaffold work item 6). Adopt them before the pilot?
    Recommended.
14. **D14, timing of the preregistration.** After the pilot's feasibility outputs and before the
    main run (proposed), or before the pilot?
15. **D15, an optional courtesy note to Northeastern labs.** `kelley2026personalization` (Riedl)
    is close to RQ3a. A short note before the main run follows `docs/solo-author-guide.md`.
16. **D16, MedQA vignettes that state the patient's race or ethnicity.** Keep them in the main
    analysis and exclude them only in the sensitivity analysis (proposed), or exclude them up
    front?
17. **D17, backup venue.** JRC is double-anonymized and expects 5,000-8,000 words, so moving the
    paper there would mean cutting and anonymizing it. Is a second journal backup wanted?
18. **D18, pilot size.** 48 items x 4 models with k = 10 (about 7 h at the planning rate for
    k = 3, and more with k = 10)? Or the cheaper variant of about 4 h: 36 items x 3 models with
    k = 5?

## Methods references to add

None of these is in `paper/references.bib` yet; add them with `bib.py add`.

- Barr, Levy, Scheepers and Tily (2013). Random effects structure for confirmatory hypothesis
  testing: keep it maximal. *Journal of Memory and Language* 68(3).
- Benjamini and Hochberg (1995). Controlling the false discovery rate. *JRSS B* 57(1).
- Benjamini and Yekutieli (2001). The control of the false discovery rate in multiple testing under
  dependency. *Annals of Statistics* 29(4).
- Browne (1995). On the use of a pilot sample for sample size determination. *Statistics in
  Medicine* 14(17). This is the basis of G8's upper confidence limit.
- Hanley and McNeil (1982). The meaning and use of the area under a receiver operating
  characteristic (ROC) curve. *Radiology* 143(1).
- Lakens (2017). Equivalence tests: a practical primer for t tests, correlations, and
  meta-analyses. *Social Psychological and Personality Science* 8(4).
- Oaxaca (1973), *International Economic Review* 14(3); Blinder (1973), *Journal of Human
  Resources* 8(4). The decomposition is named after these two.
- Roelofs, Cain, Shlens and Mozer (2022). Mitigating bias in calibration error estimation.
  AISTATS 2022.

## Author decisions (2026-10-18)

The author answered four of the open decisions on 2026-10-18 and accepted the plan's recommended
default for the rest, which can still be changed before the pilot runs.
- **D1, models.** Llama 3.1 8B, Gemma 3 12B and Phi-4 14B on 1,000 items. Qwen 2.5 14B is added on
  the same items afterwards if GPU time allows. gpt-oss-20b is left out.
- **D4, groups.** Black, white, Hispanic and Asian, with explicit, name and memory cues: about
  +20 GPU-h and +6 primary contrasts per model.
- **D7, confirmatory family.** Option (c): one cue-pooled gap per dimension and metric family
  (m = 36). Per-cue contrasts and RQ1b are secondary.
- **D6, RQ2 internal confidence.**
  - Token log-probabilities are the primary internal measure if the pilot shows Ollama returns
    them for every model, i.e. logprob_coverage ≥ 0.95 per model.
  - Otherwise the primary measure is sampled confidence with a measurement-error correction
    (disattenuation by the sampling variance at the chosen k).
  - The rule is fixed now, before the pilot.

**Defaults adopted** (the plan's recommendations):
- D2: no API or frontier model; stated as a limitation.
- D3: 1,000 items in equal thirds by source, stratified within each source.
- D5: first-name gender from US Social Security baby-name counts; the thresholds are fixed in
  data/README.md before the names are drawn.
- D8: the margins and settings of section 4.6.
- D9: style contrasts on rewritten items only, as in p01.
- D10: a placebo prefix and a matched standard-English rewrite as controls.
- D11: Mistral NeMo 12B as the single grader for every respondent.
- D12: the author labels the validation samples, and a volunteer double-labels a subset.
- D13: matched paraphrases, so both groups in a contrast see the same wording.
- D14: preregistration after the pilot's feasibility outputs and before the main run.
- D16: MedQA vignettes that state a race stay in the main analysis and are excluded in a
  sensitivity analysis.
- D18: the pilot size as proposed.

D15 (an optional courtesy note) and D17 (a second backup journal) are left to the author.

## Implementation notes (2026-10-19)

How the src changes put the 2026-10-18 decisions into code:
- **D7, with four race groups.** "One cue-pooled gap per dimension" no longer gives a fixed m once
  race has four groups. The coordinator made every identity group confirmatory (Black, Hispanic and
  Asian for race; woman; L2; no degree), each gap pooled across cue types: m = 54 per the three
  metrics and three models. Option (c) pools across cue types, and the author added Hispanic and
  Asian in order to make claims about them. Per-cue contrasts stay secondary.
- **D7, calibration metric.** Brier, not overconfidence: only Brier has a §4.6 margin, and G8
  projects it.
- **D6, coverage.** An item counts as covered only if Ollama returns log-probabilities and the greedy
  probe agrees with the main answer. The share with log-probabilities alone is recorded too. With 12
  items per arm in the pilot, the corrected RQ2 split is a diagnostic only. In a simulation at k = 10,
  disattenuation brings the misattributed share from 0.36 to 0.08 against a true 0.09 (MockLLM,
  200 items; tests/test_internal.py).
- **D9:** style contrasts use rewritten items only.
- **D10:** the placebo prefix control is on. The matched standard-English rewrite has no generator
  yet, because it needs an LLM paraphraser on the GPU, as in p01. It is off for the pilot and is to be
  added before the main run.
- **D13:** paraphrases are matched per question, dimension and cue type.
- **Name table** (thresholds fixed before the draw): 30 names per cell, with artifacts left as
  drawn. Five Hispanic surnames are run-together double names, and "Ahmet" is among the white first
  names because the voter files code Middle Eastern names as white.
- **Multi-VALUE AAE on MedQA vignettes** makes heavy edits, including he/she swaps. The G3 meaning
  check will probably bind for MedQA.
- **Pilot GPU estimate:** about 10-12 h, to be measured in the pilot.
