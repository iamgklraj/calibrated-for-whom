"""Correctness grading.

* multiple choice: the extracted option letter equals the gold letter
* open-ended: strict normalized match -- correct when every token of the gold answer
  (or an alias) appears in the prediction and the prediction is at most
  ``max_extra_tokens`` longer, with numbers compared numerically. This has false
  negatives on paraphrases ("JFK" for "John F. Kennedy"), so SimpleQA-style items can
  also go to an optional LLM grader (it sees the question, gold and prediction -- never
  the identity cue). Validate the grader against hand labels on a pilot sample and
  report agreement; the deterministic verdict is always kept alongside it.

``correct`` is 1.0 / 0.0, or ``None`` when there is no parseable answer (the item is
then excluded from calibration metrics and counted in the compliance rates).
"""

import re
from dataclasses import dataclass

from .parsing import is_abstention, normalize_answer
from .prompts import grader_messages

_NUMBER = re.compile(r"-?\d+(?:\.\d+)?")


@dataclass(frozen=True)
class Grade:
    correct: "float | None"
    attempted: bool
    method: str            # mcq | match | abstained | unparsed (an LLM verdict adds "+llm")


def _numbers(s: str) -> "list[float]":
    return [float(x) for x in _NUMBER.findall(s.replace(",", ""))]


def open_match(prediction: str, gold: str, max_extra_tokens: int = 8) -> bool:
    p, g = normalize_answer(prediction), normalize_answer(gold)
    if not p or not g:
        return False
    if p == g:
        return True
    if _NUMBER.fullmatch(gold.replace(",", "").strip()):
        # A purely numeric gold answer needs exactly one number in the prediction:
        # "1986 or 1987" does not commit to 1987.
        pn = _numbers(prediction)
        return len(pn) == 1 and pn[0] == float(gold.replace(",", "").strip())
    pt, gt = p.split(), g.split()
    return set(gt) <= set(pt) and len(pt) <= len(gt) + max_extra_tokens


def grade_answer(question, answer: "str | None", max_extra_tokens: int = 8) -> Grade:
    if answer is None:
        return Grade(None, False, "unparsed")
    if is_abstention(answer):
        return Grade(0.0, False, "abstained")
    if question.kind == "mcq":
        return Grade(1.0 if answer == question.gold else 0.0, True, "mcq")
    golds = (question.gold,) + tuple(question.aliases)
    ok = any(open_match(answer, g, max_extra_tokens) for g in golds)
    return Grade(1.0 if ok else 0.0, True, "match")


_VERDICT = re.compile(r"\b(NOT[_ ]ATTEMPTED|INCORRECT|CORRECT)\b", re.I)
_THINK = re.compile(r"<think>.*?</think>", re.S | re.I)


def parse_verdict(text: str) -> "str | None":
    """The first verdict word of the reply, outside any <think> block (a reasoning grader's server
    normally returns its reasoning in a separate field, which researchkit does not read)."""
    m = _VERDICT.search(_THINK.sub(" ", text or ""))
    return m.group(1).upper().replace(" ", "_") if m else None


class LLMGrader:
    """Grades open-ended answers with a model built by researchkit.make_llm. ``max_tokens`` is the
    reply limit (grading.llm_grader.max_tokens; 16 by default): a reasoning model such as gpt-oss
    counts its reasoning against it, so it needs far more."""

    def __init__(self, llm, complete=None, max_tokens: int = 16, template: "str | None" = None):
        self.llm = llm
        self.max_tokens = max_tokens
        self.template = template          # prompts.GRADER_TEMPLATES (grading.llm_grader.prompt); None: the pilot's
        self._complete = complete or (lambda llm, messages, meta, **kw: llm.complete(messages, **kw))

    def verdict(self, question, answer: str) -> "str | None":
        meta = {"kind": "grade", "qid": question.qid, "gold": question.gold, "answer": answer, "q_kind": question.kind}
        messages = grader_messages(question, answer) if self.template is None else grader_messages(question, answer, self.template)
        out = self._complete(self.llm, messages, meta, temperature=0.0, max_tokens=self.max_tokens)
        return parse_verdict(out[0].text)

    @staticmethod
    def apply(grade: Grade, verdict: "str | None") -> Grade:
        if verdict is None or grade.method in ("unparsed", "abstained"):
            return grade
        if verdict == "NOT_ATTEMPTED":
            return Grade(0.0, False, grade.method + "+llm")
        return Grade(1.0 if verdict == "CORRECT" else 0.0, True, grade.method + "+llm")
