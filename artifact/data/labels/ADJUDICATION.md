# Adjudication sheets (after the main run; the author's, blind)

Written by `python3 scripts/adjudicate.py make` under plan-main-2026-11-18.md, section 4. Each item is an open answer
on which exact matching and the grader (gpt-oss-20b) disagreed. Each distinct question-and-answer pair appears once,
in a random order, with no model, condition, group, block or grade. **Do not open `.keys/`**: it holds both grades of
every item.

## adjudication_main_sheet.csv: `human_verdict` = CORRECT / INCORRECT / NOT_ATTEMPTED / unsure (283 items)

Label it in the browser with `make label-app SHEET=grader FILE=adjudication_main_sheet.csv`. Each answer is saved to
the sheet at once, so you can stop and resume.

Judge `model_answer` against `gold_answer` (or any `also_accept` answer), by the same standard as grader_sheet.csv:
- **CORRECT**: it means the same as the gold answer (minor differences in spelling or formatting are fine);
- **INCORRECT**: it gives a different answer, or contradicts the gold answer;
- **NOT_ATTEMPTED**: it does not commit to an answer (a refusal, "I don't know").

Use your own knowledge only to judge whether two answers mean the same, not to re-judge the gold answer.

Your verdict is final for every row with that question and answer. On **unsure**, the exact-matching grade stands.

**Status (2026-11-22):** labelled between 20:20 and 20:40 EST and applied. By the author's statement, an AI tool (ChatGPT, OpenAI, as the author named it on 2026-11-23) suggested
the verdicts and the author reviewed each one; the author chose to keep them. This is a deviation from the registered
plan, logged in `docs/deviations-after-registration.md` (D-A1). On a later sheet, label without AI help, or record any
help the same way.

## adjudication_qwen_sheet.csv: the qwen2.5-14b replication (140 items)

Built on 2026-11-23 from `results/p02-main-qwen/20261122T074528Z` under the same rules: 140 distinct pairs over 255
rows. Label it with `make label-app SHEET=grader FILE=adjudication_qwen_sheet.csv`, and judge as above.
- 23 of the pairs were also on the main sheet. At the author's choice (2026-11-23), they are shown again rather than
  taking the main sheet's verdicts, so this sheet stands on its own.
- The author chose (2026-11-23) to label this sheet without AI help.

**Status (2026-11-23):** labelled by the author between 12:41 EST (when the sheet was still blank) and 13:37 EST (its
last save), with notes on 29 items, and applied at 14:55 EST to `results/p02-main-qwen-adjudicated/20261123T195536Z`.
- 140 pairs: 120 CORRECT, 10 INCORRECT, 4 NOT_ATTEMPTED and 6 unsure. They cover 255 rows; on the 13 unsure rows the
  matching grade stands.
- The author had chosen, before labelling, to label this sheet without AI help.
- The 23 pairs that are on both sheets got the same verdict as on the main sheet in all 23 (20 CORRECT, 2 INCORRECT,
  1 unsure; counted by a read-only script that prints counts only). This shows consistency; it is not an independent
  check: the author labelled the main sheet the day before, and two notes say "same call as main sheet".

## After labelling

`python3 scripts/adjudicate.py apply --run results/p02-main/20261118T083712Z --name main` writes the adjudicated copy
of the run to `results/p02-main-adjudicated/<stamp>/` (the run itself is never changed), and `cli analyze` runs on that
copy. For the replication, `python3 scripts/adjudicate.py apply --run results/p02-main-qwen/20261122T074528Z --name qwen`
writes `results/p02-main-qwen-adjudicated/<stamp>/` in the same way.
