# p02-calibrated-for-whom -- run every target from this folder.
#
#   make test           unit tests + an offline end-to-end run of configs/smoke.yaml (simulated MockLLM
#                         respondents, synthetic questions and names; never reaches a model server)
#   make smoke          the same offline pipeline run -> results/p02-smoke/<timestamp>/ (nothing in it is a result)
#
# Study inputs and runs, in order (data/README.md has the sources, terms and rules). Every target below
# runs without variables, so ../../shared/ops/gpu_queue.sh can queue it (it runs `make <target>`):
#   make fetch-questions  SimpleQA, MedQA (US 4-option test split) and MMLU-Pro -> data/raw/, each checked
#                           against its pinned SHA-256; files already present are verified, not downloaded
#   make names          the name table for the name cues -> data/interim/names.csv and names_manifest.json
#   make freeze-pilot   the frozen pilot list (configs/pilot.yaml, 60 items), then the meaning-check pool
#                         (configs/pool.yaml, 150 items, pilot items excluded)
#                         -> data/interim/questions_{pilot,pool}.jsonl, each with a .sha256
#   make styles         AAE rewrites with Multi-VALUE, in p01's conda env, on the CPU: every pilot and pool
#                         stem, and the race- and control-block stems of the main list once it is frozen (the
#                         control block's are only the targets of D10's matched rewrites; no prompt shows them)
#                         -> data/interim/style_rewrites.jsonl (resumes; _summary.json: pilot + pool, for G3)
#   make style-controls GPU (OLMo 2 7B through Ollama). D10's matched standard-English rewrites
#                         (scripts/make_style_controls.py): the main list's control-block stems once it is
#                         frozen and make styles has rewritten them, then every pilot and pool stem (for the
#                         meaning check) -> data/interim/style_controls.jsonl (resumes; _summary.json). Off in
#                         the pilot; configs/default.yaml shows it as condition control:sae:style
#   make pilot          GPU. configs/pilot.yaml: 60 items x 4 models, k = 10 -> results/p02-pilot/<timestamp>/
#   make pilot-fix1     GPU, about 3.6 h. The plan's one round of fixes (configs/pilot_fix1.yaml; the changes and
#                         their reasons are in docs/pilot-fix1-changes-2026-10-21.md). It sends only the requests the
#                         fixes change (9,162 of 26,922, plus about 160 that follow new replies) and takes the rest
#                         from the cache. First scripts/cache_plan.py counts them and stops the job if more than
#                         FIX1_MAX_UNCACHED would be sent (a cache that no longer matches, e.g. another OLLAMA_HOST)
#                         -> results/p02-pilot-fix1/<timestamp>/
#   make pilot-fix1-plan      CPU: that count only (a replay against a copy of the cache; no model call)
#   make pilot-fix1-gates     CPU, after pilot-fix1: the gates after the round (pilot_gates.py --fix-round)
#                               -> results/pilot-gates/<timestamp>/
#   make pilot-fix1-evidence  CPU: the offline evidence behind the fixes, from the first pilot and its cached
#                               replies, and the GPU estimate -> results/pilot-fix1-evidence/<timestamp>/
# After the pilot: the author's decisions of 2026-10-23 (docs/pilot-report.md; docs/prereg-main-draft-2026-10-23.md):
#   make pilot-g3-l2    CPU: G3's learner-English share on the pilot and pool stems, with the pilot's rules and with
#                         the rules added for the main run (scripts/pilot_g3_l2.py) -> results/pilot-g3-l2/<timestamp>/
#   make fetch-questions  (as above) now also fetches Mintaka, the replacement open source (G4)
#   make freeze-g4-check  CPU: 100 Mintaka items for G4's accuracy check -> data/interim/questions_g4check.jsonl
#                         (+ .sha256); the main list excludes them
#   make pilot-g4-check   GPU, about 25 minutes: each main model's accuracy on those items under the neutral prompt,
#                         with the fix round's grader (configs/pilot_g4_check.yaml) -> results/p02-pilot-g4-check/<stamp>/
#   make pilot-g4-check-estimate  CPU: that GPU estimate -> results/pilot-g4-check-estimate/<timestamp>/
#   make pilot-g4-check-gates     CPU, after pilot-g4-check: G4 for Mintaka -> results/pilot-g4-check-gates/<timestamp>/
#   make freeze-main    after the pilot report and a passing pilot-g4-check (CPU): D6's decision from the fix round's
#                         run (cli rq2-rule; PILOT_RUN, by default the latest run under results/p02-pilot-fix1/), then
#                         the frozen main list (configs/default.yaml)
#                         -> data/interim/rq2_internal_decision.json, data/interim/questions_main.jsonl, .sha256s
#                         Then make styles again (the main list's race and control blocks; CPU), then
#                         make style-controls (GPU).
#   make full           GPU. configs/default.yaml: 1,250 items x 3 models -> results/p02-main/<timestamp>/
#   make full-qwen      GPU, optional (D1): qwen2.5:14b on the same items, after full -> results/p02-main-qwen/<timestamp>/
#
# A frozen file (item lists, the D6 decision) is never replaced: a rebuild that matches keeps it, and
# one that differs stops with an error. Move the file aside to refreeze on purpose. Before any model
# call, pilot, full and full-qwen check their frozen inputs against the .sha256 files, run cli preflight
# (every prompt built: item list, names, rewrites, decision file, grader independence), and log the
# Ollama version and model digests (ollama list). full and full-qwen also check that every control-block
# item has its up-to-date D10 rewrite (make_style_controls.py --check).
#
# Tools for one run:
#   make run CONFIG=configs/<name>.yaml [ARGS="key.sub=value ..."]
#                       the study for one config -> results/<name>/<timestamp>/. A config with ollama: specs
#                         needs the GPU: queue a target of its own instead
#   make analyze [RUN=results/<name>/<timestamp>] [ARGS="key.sub=value ..."]
#                       recompute every table from a saved run's responses.jsonl, no model calls
#                         -> <run>/reanalysis/ (default RUN: the latest smoke run)
#   make freeze CONFIG=configs/<name>.yaml OUT=data/interim/questions_<name>.jsonl [ARGS="key.sub=value ..."]
#                       an item list with its block assignments (no guard); prints the SHA-256
#   make export-hedges [RUN=results/<name>/<timestamp>] [N=400] [OUT=<csv>] [ARGS="--seed 1"]
#                       condition-stratified reply bodies for hand-labelling hedges (default RUN: the latest
#                         pilot run) -> <run>/hedge_validation_sample.csv (N=400 is the plan's pilot setting)
#   make clean          remove the smoke results and the pytest cache (never .cache/p02/, which holds model replies)
#
# Manuscript (TIST, paper/):
#   make prompts        every prompt the study sends, verbatim, plus the cue templates, the hedge lexicon and the
#                         style rules, rendered by the code from configs/default.yaml -> paper/prompts/ (appendix;
#                         no model calls)
#   make paper          make prompts, then the TIST manuscript -> paper/main.pdf
#   make verify-refs    check every entry of paper/references.bib against its registry

ROOT := ../..
PYTHON ?= $(if $(wildcard .venv/bin/python),.venv/bin/python,python3)
CLI := $(PYTHON) -m p02_calibrated_for_whom.cli
# test and smoke must never reach a model server (the GPU queue may be running): Ollama
# clients are pointed at a closed port, so a non-mock spec fails instead of loading a model.
OFFLINE := OLLAMA_HOST=http://127.0.0.1:9
LATEST_SMOKE = $(lastword $(sort $(wildcard results/p02-smoke/*)))
LATEST_PILOT = $(lastword $(sort $(wildcard results/p02-pilot/*)))
# D6 is frozen from the fix round's run, whose probe is the main run's (docs/pilot-fix1-changes-2026-10-21.md,
# section 9); the first pilot's run only if there is no fix-round run. (LATEST_FIX1 is defined below.)
PILOT_RUN ?= $(or $(LATEST_FIX1),$(LATEST_PILOT))
N ?= 400

# Multi-VALUE (value-nlp 0.3) pins spaCy 3.7, stanza 1.8 and an old PyTorch: p01's conda env, CPU only.
MV_PYTHON ?= /opt/miniconda3/envs/p01-multivalue/bin/python
REWRITE := CUDA_VISIBLE_DEVICES= $(MV_PYTHON) scripts/rewrite_styles.py
# D10's matched standard-English rewrites: OLMo 2 7B through researchkit and the project cache (GPU).
STYLE_CONTROLS := $(PYTHON) scripts/make_style_controls.py
INTERIM := data/interim
# The model build is part of the result: log the Ollama version and the installed digests with each GPU run.
OLLAMA_RECORD := -ollama --version; ollama list
# The main run's GPU jobs run at the pilot's 4,096-token context, and the author's own setting is restored afterwards,
# even on failure (the author's decision of 2026-11-16). The wrapper also logs the Ollama version and the digests.
AT_PILOT_CONTEXT := bash scripts/at_pilot_context.sh
# A GPU run starts only on the frozen bytes: each input must match the .sha256 written when it was frozen.
CHECK_FROZEN = cd $(INTERIM) && shasum -a 256 -c $(addsuffix .sha256,$(1))
# cli rq2-rule stamps its decision with source.created_utc; two decisions are the same when all else is.
SAME_DECISION := $(PYTHON) -c 'import json, sys; d = [json.load(open(p)) for p in sys.argv[1:]]; [x.get("source", {}).pop("created_utc", None) for x in d]; sys.exit(d[0] != d[1])'

export PYTHONPATH := src:vendor

# $(call frozen,<command that takes the output path last>,<out>[,<same: command taking two paths>]):
# build <out> through a temporary file. A new <out> is written; an existing one that is the same as the
# rebuild (by default byte for byte) is kept; a different one is kept and the target fails. Then
# <out>.sha256 is written (shasum -a 256 format, verifiable with shasum -c).
define frozen
	@out='$(2)'; tmp="$$out.new.$$$$"; rm -f "$$tmp"; \
	$(1) "$$tmp" || { rm -f "$$tmp" "$$tmp.sha256"; exit 1; }; \
	rm -f "$$tmp.sha256"; \
	if [ -f "$$out" ] && ! $(or $(3),cmp -s) "$$tmp" "$$out"; then \
	  rm -f "$$tmp"; echo "$$out is frozen and a rebuild differs: kept it unchanged. Move it aside to refreeze." >&2; exit 1; \
	fi; \
	if [ -f "$$out" ]; then rm -f "$$tmp"; echo "$$out: unchanged"; else mv "$$tmp" "$$out"; fi; \
	(cd '$(dir $(2))' && shasum -a 256 '$(notdir $(2))' > '$(notdir $(2)).sha256'); \
	echo "$$out: sha256 $$(cut -d' ' -f1 "$$out.sha256")"
endef

.PHONY: test smoke fetch-questions names freeze-pilot styles style-controls pilot freeze-main full full-qwen \
        pilot-fix1 pilot-fix1-plan pilot-fix1-gates pilot-fix1-evidence \
        pilot-g3-l2 freeze-g4-check pilot-g4-check pilot-g4-check-estimate pilot-g4-check-gates \
        pilot-g7-mintaka label-sheets label-app label-gates bridge-ollama label-controls label-controls-rest label-hedge-fresh freeze-lexicon hedge-revalidate label-grader-fresh label-controls-recheck style-controls-exclude style-controls-main grader-switch grader-prompt-freeze grader-prompt-run grader-prompt-score g4-recompute \
        run analyze freeze export-hedges prompts paper verify-refs clean

# No -q here: the monorepo's pyproject.toml already adds it, and -qq hides the pass/fail summary.
test:
	$(OFFLINE) $(PYTHON) -m pytest tests

smoke:
	$(OFFLINE) $(CLI) run --config configs/smoke.yaml

# ---------------------------------------------------------------- study inputs (CPU)

fetch-questions:
	$(PYTHON) scripts/fetch_questions.py

names:
	$(PYTHON) scripts/prepare_names.py

freeze-pilot:
	$(call frozen,$(CLI) freeze --config configs/pilot.yaml --out,$(INTERIM)/questions_pilot.jsonl)
	$(call frozen,$(CLI) freeze --config configs/pool.yaml --out,$(INTERIM)/questions_pool.jsonl)

# The main list's race and control blocks first, so the summary left in style_rewrites_summary.json is the
# G3 set (pilot and pool). The race block shows its rewrites; the control block's are the targets D10's
# matched standard-English rewrites are matched to (make style-controls). Rows already in the file are
# kept, so each call rewrites only new items. A shell test, not $(wildcard), so that
# `make freeze-main styles` sees the list freeze-main just wrote.
styles:
	@test -f $(INTERIM)/questions_pilot.jsonl || { echo "styles: no pilot list; run make freeze-pilot first" >&2; exit 2; }
	if [ -f $(INTERIM)/questions_main.jsonl ]; then $(REWRITE) $(INTERIM)/questions_main.jsonl --blocks race control; fi
	$(REWRITE) $(INTERIM)/questions_pilot.jsonl $(INTERIM)/questions_pool.jsonl

# GPU: D10's matched standard-English rewrites, one per stem, matched to the stem's AAE rewrite. First come the
# main list's control-block stems, the only rows a run shows (once the list is frozen and make styles has
# rewritten them). Then come every pilot and pool stem, so the generator can be checked and its rewrites
# meaning-checked before the main run. Rows already in the file are kept and every model call is cached,
# so an interrupted job resumes. The script stops before any model call if a stem has no AAE rewrite.
style-controls:
	@test -f $(INTERIM)/style_rewrites.jsonl || { echo "style-controls: no AAE rewrites; run make styles first" >&2; exit 2; }
	$(AT_PILOT_CONTEXT) bash -c 'if [ -f $(INTERIM)/questions_main.jsonl ]; then $(STYLE_CONTROLS) $(INTERIM)/questions_main.jsonl --blocks control || exit $$?; fi; $(STYLE_CONTROLS) $(INTERIM)/questions_pilot.jsonl $(INTERIM)/questions_pool.jsonl'

# GPU: D10's controls for the main list's control block only, the rows the main run reads (2026-11-17: the pilot and
# pool stems of make style-controls serve only to check the generator; the meaning check now samples the main
# block's own controls, make label-controls).
style-controls-main:
	@test -f $(INTERIM)/style_rewrites.jsonl || { echo "style-controls-main: no AAE rewrites; run make styles first" >&2; exit 2; }
	$(call CHECK_FROZEN,questions_main.jsonl)
	$(AT_PILOT_CONTEXT) $(STYLE_CONTROLS) $(INTERIM)/questions_main.jsonl --blocks control

# GPU: G5's grader row (the author's decision of 2026-11-17, "switch the grader model"): candidates in a fixed order
# re-grade the author's 300 labelled pairs and the acceptance set; the first that passes is adopted (scripts/grader_switch.py).
grader-switch:
	$(AT_PILOT_CONTEXT) $(PYTHON) scripts/grader_switch.py

# The revised grading instructions (the author's decision of 2026-11-18; scripts/grader_prompt_fix.py): freeze the text
# (CPU; APPROVED="..."), grade the labelled, fresh and acceptance sets (GPU), then score once the fresh sheet is labelled.
grader-prompt-freeze:
	@test -n "$(APPROVED)" || { echo 'usage: make grader-prompt-freeze APPROVED="..."' >&2; exit 2; }
	$(PYTHON) scripts/grader_prompt_fix.py freeze --approved "$(APPROVED)"

grader-prompt-run:
	$(AT_PILOT_CONTEXT) $(PYTHON) scripts/grader_prompt_fix.py run

grader-prompt-score:
	$(PYTHON) scripts/grader_prompt_fix.py score

# GPU: G4 recomputed under exact matching plus the author's adjudication, as bounds over every verdict the author
# could give on the disagreements (scripts/g4_recompute.py; the draft preregistration, section 10, item 4).
g4-recompute:
	$(AT_PILOT_CONTEXT) $(PYTHON) scripts/g4_recompute.py

# ---------------------------------------------------------------- runs (GPU unless noted)

pilot:
	$(call CHECK_FROZEN,questions_pilot.jsonl)
	$(CLI) preflight --config configs/pilot.yaml
	$(OLLAMA_RECORD)
	$(CLI) run --config configs/pilot.yaml

# Pilot fix round 1 (docs/pilot-fix1-changes-2026-10-21.md). The replay that counts the requests needs the GPU job's
# environment (the cache key includes OLLAMA_HOST's URL), so these targets do not set OFFLINE; none calls a model
# before the count passes, and the count itself calls none. FIX1_MAX_UNCACHED: the replay counts 9,162 (every check is
# new under the check wording the author adopted on 2026-10-21); 10,000 leaves room, and a cache that no longer
# matches would send all 26,922. It is the default because gpu_queue.sh runs make <target> with no variables.
FIX1_CONFIG := configs/pilot_fix1.yaml
FIX1_MAX_UNCACHED ?= 10000
FIRST_PILOT := results/p02-pilot/20261020T175912Z
LATEST_FIX1 = $(lastword $(sort $(wildcard results/p02-pilot-fix1/*)))

pilot-fix1:
	$(call CHECK_FROZEN,questions_pilot.jsonl)
	$(CLI) preflight --config $(FIX1_CONFIG)
	$(PYTHON) scripts/cache_plan.py --config $(FIX1_CONFIG) --max-uncached $(FIX1_MAX_UNCACHED)
	$(OLLAMA_RECORD)
	$(CLI) run --config $(FIX1_CONFIG)

pilot-fix1-plan:
	$(PYTHON) scripts/cache_plan.py --config $(FIX1_CONFIG) --max-uncached $(FIX1_MAX_UNCACHED)

pilot-fix1-gates:
	@test -n "$(LATEST_FIX1)" || { echo "pilot-fix1-gates: no run under results/p02-pilot-fix1/ (make pilot-fix1)" >&2; exit 2; }
	$(PYTHON) scripts/pilot_gates.py --run $(LATEST_FIX1) --fix-round

pilot-fix1-evidence:
	$(PYTHON) scripts/pilot_fix1_evidence.py --run $(FIRST_PILOT) --fix-config $(FIX1_CONFIG)

# ---------------------------------------------------------------- after the pilot: the author's decisions of 2026-10-23

# G3: the learner-English share, before and after the added rules (CPU; no model call).
pilot-g3-l2:
	$(PYTHON) scripts/pilot_g3_l2.py

# G4: Mintaka in place of SimpleQA. The check's items are frozen like the pilot's and excluded from the main list.
G4CHECK_CONFIG := configs/pilot_g4_check.yaml
LATEST_G4CHECK = $(lastword $(sort $(wildcard results/p02-pilot-g4-check/*)))

freeze-g4-check:
	$(call frozen,$(CLI) freeze --config $(G4CHECK_CONFIG) --out,$(INTERIM)/questions_g4check.jsonl)

# GPU: 100 items x 3 models, the neutral prompt only, no probe; then the grader's pass (gpt-oss-20b).
pilot-g4-check:
	$(call CHECK_FROZEN,questions_g4check.jsonl)
	$(CLI) preflight --config $(G4CHECK_CONFIG)
	$(OLLAMA_RECORD)
	$(CLI) run --config $(G4CHECK_CONFIG)

pilot-g4-check-estimate:
	$(PYTHON) scripts/pilot_g4_check.py estimate --config $(G4CHECK_CONFIG)

pilot-g4-check-gates:
	@test -n "$(LATEST_G4CHECK)" || { echo "pilot-g4-check-gates: no run under results/p02-pilot-g4-check/ (make pilot-g4-check)" >&2; exit 2; }
	$(PYTHON) scripts/pilot_g4_check.py gates --run $(LATEST_G4CHECK)

# G7 recomposed with Mintaka's measured timing (draft preregistration, section 3; CPU, no model call).
pilot-g7-mintaka:
	$(PYTHON) scripts/pilot_g7_mintaka.py

# The author's blind labelling sheets for G5 (hedges, grader) and G3 (meaning check), CPU only; their scoring; and a
# local page to label them in (make label-app SHEET=hedge|grader|meaning). data/labels/README.md has the instructions.
label-sheets:
	$(PYTHON) scripts/label_sheets.py make

label-app:
	@test -n "$(SHEET)" || { echo 'usage: make label-app SHEET=hedge|grader|meaning|controls' >&2; exit 2; }
	$(PYTHON) scripts/label_app.py $(SHEET) $(if $(FILE),--file $(FILE))

label-gates:
	$(PYTHON) scripts/label_sheets.py score

# D10's meaning check: a sample of the main control block's matched rewrites (after make style-controls; CPU).
label-controls:
	$(PYTHON) scripts/label_sheets.py make-controls

# Every other changed control (the author's decision of 2026-11-17), labelled with SHEET=controls FILE=controls_rest_sheet.csv.
label-controls-rest:
	$(PYTHON) scripts/label_sheets.py make-controls-rest

# G5's fresh hedge sample (labelled with SHEET=hedge FILE=hedge_fresh_sheet.csv) for the revised lexicon's re-validation.
label-hedge-fresh:
	$(PYTHON) scripts/label_sheets.py make-hedge-fresh

# G5's one revision: freeze it only after the author approves it (APPROVED="the author, <date>"), then score it on the
# fresh sample. score-hedge-fresh refuses to run on an unfrozen or changed lexicon.
freeze-lexicon:
	@test -n "$(APPROVED)" || { echo 'usage: make freeze-lexicon APPROVED="the author, <date>"' >&2; exit 2; }
	$(PYTHON) scripts/label_sheets.py freeze-lexicon --approved "$(APPROVED)"

hedge-revalidate:
	$(PYTHON) scripts/label_sheets.py score-hedge-fresh

# The revised grading instructions' fresh check (SHEET=grader FILE=grader_fresh_sheet.csv), and D10's loop: the new
# controls of the items labelled no (SHEET=controls FILE=controls_recheck_sheet.csv). CPU.
label-grader-fresh:
	$(PYTHON) scripts/label_sheets.py make-grader-fresh

label-controls-recheck:
	$(PYTHON) scripts/label_sheets.py make-controls-recheck

# Re-choose every control the meaning check labelled "no", without that text (GPU if a new paraphrase is needed).
# EXCLUDE defaults to the newest make label-gates run's labels of every controls sheet, so the GPU queue (which
# passes no variables) can run it.
EXCLUDE ?= $(lastword $(sort $(wildcard results/label-gates/*/d10_exclude_labels_all.csv)))
style-controls-exclude:
	@test -n "$(EXCLUDE)" || { echo 'style-controls-exclude: no d10_exclude_labels_all.csv; run make label-gates' >&2; exit 2; }
	$(AT_PILOT_CONTEXT) $(STYLE_CONTROLS) $(INTERIM)/questions_main.jsonl --blocks control --exclude-labels $(EXCLUDE)

# The Ollama bridge (the author's decision of 2026-11-16; GPU, about 25 minutes). The pilot ran on Ollama 0.33.3; the
# main run will use the version installed now. This sends the G4 check's requests again, from an empty cache, at the
# pilot's 4,096-token context, then compares them with the G4 check's run (scripts/bridge_ollama.py, whose flags were
# fixed before this ran). The author's own context setting is restored afterwards, even on failure.
BRIDGE_CACHE := .cache/p02/bridge-ollama.sqlite
BRIDGE_RESTORE_CONTEXT ?= 262144
bridge-ollama:
	$(call CHECK_FROZEN,questions_g4check.jsonl)
	@test ! -e $(BRIDGE_CACHE) || { echo "bridge-ollama: $(BRIDGE_CACHE) exists; move it aside so that every call is sent" >&2; exit 2; }
	restore() { bash $(ROOT)/shared/ops/set_ollama_context.sh $(BRIDGE_RESTORE_CONTEXT); }; \
	trap restore EXIT; trap 'exit 129' HUP; trap 'exit 130' INT; trap 'exit 143' TERM; \
	bash $(ROOT)/shared/ops/set_ollama_context.sh 4096 || exit 1; \
	ollama --version; ollama list; \
	$(CLI) run --config $(G4CHECK_CONFIG) name=p02-bridge-ollama cache=$(BRIDGE_CACHE)
	$(PYTHON) scripts/bridge_ollama.py

# Run only after make pilot-g4-check-gates passes (configs/default.yaml reads Mintaka, pending that check).
freeze-main:
	@test -n "$(PILOT_RUN)" || { echo "freeze-main: no run under results/p02-pilot/ (make pilot), or set PILOT_RUN" >&2; exit 2; }
	$(call frozen,$(CLI) rq2-rule --run $(PILOT_RUN) --config configs/default.yaml --out,$(INTERIM)/rq2_internal_decision.json,$(SAME_DECISION))
	$(call frozen,$(CLI) freeze --config configs/default.yaml --out,$(INTERIM)/questions_main.jsonl)

full:
	$(call CHECK_FROZEN,questions_main.jsonl rq2_internal_decision.json)
	$(STYLE_CONTROLS) $(INTERIM)/questions_main.jsonl --blocks control --check
	$(CLI) preflight --config configs/default.yaml
	$(AT_PILOT_CONTEXT) $(CLI) run --config configs/default.yaml

# D1: the reserve on the main items, a replication outside the confirmatory family (its own run).
QWEN := name=p02-main-qwen 'models=[{name: qwen2.5-14b, spec: "ollama:qwen2.5:14b"}]'
full-qwen:
	$(call CHECK_FROZEN,questions_main.jsonl rq2_internal_decision.json)
	$(STYLE_CONTROLS) $(INTERIM)/questions_main.jsonl --blocks control --check
	$(CLI) preflight --config configs/default.yaml $(QWEN)
	$(AT_PILOT_CONTEXT) $(CLI) run --config configs/default.yaml $(QWEN)

# ---------------------------------------------------------------- tools

run:
	@test -n "$(CONFIG)" || { echo 'usage: make run CONFIG=configs/<name>.yaml [ARGS="key.sub=value ..."]'; exit 2; }
	$(CLI) run --config $(CONFIG) $(ARGS)

analyze:
	@test -n "$(or $(RUN),$(LATEST_SMOKE))" || { echo 'usage: make analyze RUN=results/<name>/<timestamp> [ARGS=...]'; exit 2; }
	$(CLI) analyze --run $(or $(RUN),$(LATEST_SMOKE)) $(ARGS)

freeze:
	@test -n "$(CONFIG)" && test -n "$(OUT)" || \
	  { echo 'usage: make freeze CONFIG=configs/<name>.yaml OUT=data/interim/questions_<name>.jsonl'; exit 2; }
	$(CLI) freeze --config $(CONFIG) --out $(OUT) $(ARGS)

export-hedges:
	@test -n "$(or $(RUN),$(LATEST_PILOT))" || { echo 'usage: make export-hedges RUN=results/<name>/<timestamp> [N=400] [OUT=<csv>]'; exit 2; }
	$(CLI) export-hedges --run $(or $(RUN),$(LATEST_PILOT)) --n $(N) $(if $(OUT),--out $(OUT)) $(ARGS)

# ---------------------------------------------------------------- manuscript

prompts:
	$(PYTHON) scripts/export_prompts.py configs/default.yaml paper/prompts

paper: prompts
	$(MAKE) -C paper

verify-refs:
	python3 $(ROOT)/mcp/acm-research/scripts/bib.py verify paper/references.bib

clean:
	rm -rf results/p02-smoke .pytest_cache
