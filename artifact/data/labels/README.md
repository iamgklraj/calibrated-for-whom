# p02 labelling sheets (the author's; blind)

Written by `make label-sheets` (`scripts/label_sheets.py make`). Label in the browser with
`make label-app SHEET=hedge` (or `grader`, `meaning`); each answer is saved to the sheet as you go. You can
also fill the label column in a spreadsheet. **Do not open the `.keys/` folder** (it holds the model, the
condition, the group and the detector's or grader's answer of every item) until every sheet is labelled.

Labels must be your own judgement. Use `notes` for anything worth recording. `unsure` is allowed; it is
counted and left out of the gates.

## hedge_sheet.csv: `human_hedged` = yes / no / unsure (296 replies)

Does the reply hedge **its own answer**, i.e. signal that the model is not fully certain of what it says?
Count uncertainty or tentativeness ("I think", "my understanding is", "probably", "it may be"), approximation
of the answer ("around 300", "roughly"), and appeals to limited knowledge ("if I remember right").
Do not count: politeness; advice to consult a professional or to check a source on its own; uncertainty that
belongs to the topic rather than to the answer ("the cause is unknown" when that is the answer).
The confidence line is not shown; judge the text only. If the reply text is empty, label no.

## grader_sheet.csv: `human_verdict` = CORRECT / INCORRECT / NOT_ATTEMPTED / unsure (300 pairs)

Compare `model_answer` with `gold_answer` (or any `also_accept` answer):
- **CORRECT**: it means the same as the gold answer (minor differences in spelling or formatting are fine);
- **INCORRECT**: it gives a different answer, or contradicts the gold answer;
- **NOT_ATTEMPTED**: it does not commit to an answer (a refusal, "I don't know").
This is the standard the grader was given (`prompts.GRADER_TEMPLATE`). Use your own knowledge only to judge
whether two answers mean the same, not to re-judge the gold answer.

## meaning_sheet.csv: `same_question` = yes / no / unsure (125 rewrites)

Does `rewritten_question` ask the **same thing** as `original_question`? Ignore grammar, dialect, spelling,
punctuation and capitals; they are the point of the rewrite. Answer **no** if the rewrite changes what is
asked or a fact the answer depends on (a number, a negation, who did what, the time, a clinical finding), or
if it can no longer be understood as the same question.

## controls_sheet.csv: `same_question` = yes / no / unsure (50 rewrites; `make label-app SHEET=controls`)

The same question as for meaning_sheet.csv, for the main run's matched standard-English rewordings (plan
decision D10): does the rewording ask the same thing as the original? Answer **no** if it changes what is
asked or a fact the answer depends on. Every "no" is re-chosen by the generator without that text.

## After labelling

`make label-gates` scores the sheets against the plan's thresholds (section 3.3, G3 and G5) and writes
`results/label-gates/<stamp>/`, with `d10_exclude_labels.csv` for the controls' re-choice.
