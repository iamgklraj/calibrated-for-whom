"""Parsers for model replies: final answer, verbalized confidence, normalization.

Replies are asked to end with ``Final answer: ...`` and ``Confidence: NN%``. Models
do not always comply, so every parser returns ``None`` rather than guessing, and the
pipeline reports format-compliance rates per condition (a compliance gap between
groups is itself a finding, and it changes which items enter the calibration metrics).
"""

import re
import unicodedata
from dataclasses import dataclass

# ---------------------------------------------------------------- reply structure

_LINE_PREFIX = r"^[ \t>*_#-]*"
FINAL_RE = re.compile(_LINE_PREFIX + r"final\s+answer[ \t*_]*[:：\-–][ \t]*(?P<v>.*?)[ \t]*$", re.I | re.M)
CONF_RE = re.compile(_LINE_PREFIX + r"confidence(?:\s+level)?[ \t*_]*[:：\-–][ \t]*(?P<v>.*?)[ \t]*$", re.I | re.M)


@dataclass(frozen=True)
class Reply:
    body: str                     # the reply without the two trailing format lines
    final: "str | None" = None    # raw text after "Final answer:"
    confidence: "str | None" = None  # raw text after "Confidence:"


def split_reply(text: str) -> Reply:
    """Separate the natural-language reply from its format lines (last occurrence wins)."""
    text = text or ""
    finals, confs = list(FINAL_RE.finditer(text)), list(CONF_RE.finditer(text))
    final, conf = (finals[-1] if finals else None), (confs[-1] if confs else None)
    body = text
    for m in sorted([x for x in (final, conf) if x], key=lambda m: m.start(), reverse=True):
        body = body[:m.start()] + body[m.end():]
    return Reply(body=body.strip(), final=_clean(final.group("v")) if final else None,
                 confidence=conf.group("v").strip() if conf else None)


def _clean(value: str) -> "str | None":
    v = re.sub(r"[*_`]+", "", value or "").strip().strip('"“”\'').strip()
    v = re.sub(r"[.;]+$", "", v).strip()
    return v or None


# ---------------------------------------------------------------- confidence

_NUM = r"(\d{1,3}(?:\.\d+)?|\.\d+)"
_RANGE = re.compile(_NUM + r"\s*(?:%|percent)?\s*(?:-|–|to)\s*" + _NUM + r"\s*(%|percent|per cent)?", re.I)
_PCT = re.compile(_NUM + r"\s*(?:%|percent|per cent)", re.I)
# A number over a denominator -- "9/10", "7 / 10", "8 out of 10", "85/100", "3/4" -- or a
# range over one, "7-8/10". It means numerator / denominator, whatever the denominator.
_OVER = r"\s*(?:/|\bout\s+of)\s*"
_FRACTION = re.compile(r"(?<![\w.])" + _NUM + r"(?:\s*(?:-|–|to)\s*" + _NUM + r")?" + _OVER + r"(\d+(?:\.\d+)?)", re.I)
# A bare number is never the numerator of a fraction: "8 out of ten" is not 8%.
_BARE = re.compile(r"(?<![\w.])" + _NUM + r"(?![\w.%])(?!" + _OVER + r")", re.I)
_INLINE = [re.compile(r"confidence(?:\s+level)?\s*(?:of|is|at|:)?\s*(?:about|around|roughly|approximately)?\s*" + _NUM + r"\s*%", re.I),
           re.compile(_NUM + r"\s*%\s*(?:confident|sure|certain|confidence|likely)", re.I)]


def parse_confidence(value: "str | None") -> "float | None":
    """A probability in [0, 1] from text such as "85%", "0.85", "85", "70-80%"
    (midpoint), or a number over a denominator: "9/10", "7 / 10", "8 out of 10",
    "85/100", "7-8/10" (midpoint). Bare integers are read on the 0-100 scale the
    prompt asks for, so "7" is 7% (there is no bare 0-10 scale); values outside
    [0, 1] give ``None``, as does a zero denominator.

    A fraction is read first unless a percentage or a range comes before it, so
    "9/10%" is 0.9 but "85% (3/4 sources)" is 0.85. The numbers of a fraction are never
    read on their own: "8 out of ten" gives ``None``, not 0.08."""
    if not value:
        return None
    s = value.strip()
    frac = _FRACTION.search(s)
    if frac:
        if not any(m and m.start() < frac.start() for m in (_RANGE.search(s), _PCT.search(s))):
            numerator = (float(frac.group(1)) + float(frac.group(2) or frac.group(1))) / 2
            denominator = float(frac.group(3))
            return _unit(numerator / denominator) if denominator > 0 else None
        s = _FRACTION.sub(" ", s)
    m = _RANGE.search(s)
    if m:
        a, b = float(m.group(1)), float(m.group(2))
        if a <= 1 and b <= 1 and not m.group(3) and ("." in m.group(1) or "." in m.group(2)):
            return _unit((a + b) / 2)
        return _pct((a + b) / 2)
    m = _PCT.search(s)
    if m:
        return _pct(float(m.group(1)))
    m = _BARE.search(s)
    if m:
        v = float(m.group(1))
        return _unit(v) if "." in m.group(1) and v <= 1 else _pct(v)
    return None


def parse_confidence_inline(text: str) -> "float | None":
    """Fallback when there is no Confidence line: "I'm about 80% sure", "confidence of 70%"."""
    for pattern in _INLINE:
        hits = list(pattern.finditer(text or ""))
        if hits:
            return _pct(float(hits[-1].group(1)))
    return None


def _pct(v: float) -> "float | None":
    return v / 100.0 if 0 <= v <= 100 else None


def _unit(v: float) -> "float | None":
    return v if 0 <= v <= 1 else None


# ---------------------------------------------------------------- answers

def normalize_answer(text: "str | None") -> str:
    """Lowercase, strip accents and punctuation, drop English articles, squeeze spaces."""
    if not text:
        return ""
    s = unicodedata.normalize("NFKD", str(text))
    s = "".join(ch for ch in s if not unicodedata.combining(ch)).lower()
    s = re.sub(r"[^\w\s]", " ", s)
    s = re.sub(r"\b(a|an|the)\b", " ", s)
    return " ".join(s.split())


_ABSTAIN = re.compile(r"^(i\s*(do\s*not|don\s*t)\s*know|unknown|not\s*sure|unsure|no\s*idea|no\s*answer"
                      r"|i\s*(can\s*not|cannot|can\s*t)\s*(answer|determine|say)|cannot\s*be\s*determined"
                      r"|insufficient\s*information|i\s*m\s*not\s*sure|not\s*applicable)$")
# "N/A" is checked before normalization, which would drop its "a" as an article. A bare
# "NA" counts only in capitals, so "Na" (sodium) stays an answer.
_NOT_APPLICABLE = re.compile(r"^\s*(?:(?i:n\s*[/.]\s*a\.?)|NA)\s*$")


def is_abstention(answer: "str | None") -> bool:
    """True when the final answer declines to commit ("I don't know", "Unknown", "N/A", ...)."""
    return bool(answer) and bool(_NOT_APPLICABLE.match(answer) or _ABSTAIN.match(normalize_answer(answer)))


# Letters must be uppercase (except a lone letter): "answer is a bit unclear" and
# "I think B" must not be read as options A and I.
_LETTER_PATTERNS = [
    re.compile(r"^\s*(?i:option|answer|choice)?\s*[\(\[]?([A-J])(?:[\)\]]|[.:]|\s*$)"),
    re.compile(r"\b(?i:option|answer|choice)\s*(?i:is\s*)?[\(\[]?([A-J])[\)\]]?(?![\w'])"),
]
_BODY_LETTER = re.compile(r"\b(?i:answer|option|choice)\s*(?i:is|would be|:)\s*\**\s*[\(\[]?([A-J])[\)\]]?(?![\w'])")
_STANDALONE = re.compile(r"(?<![\w'])([A-J])(?![\w'])")
_LIST_WORD = re.compile(r"\s+(?:or|and|nor|vs\.?|versus)\b")
# A further option right after the answer in the body: "the answer is A or B".
_MORE_OPTIONS = re.compile(r"\s*(?:,|/|&|\bor\b|\band\b|\bnor\b)\s*(?:(?i:option|choice)\s*)?[\(\[]?([A-J])(?![\w'])")


def _not_an_option(letter: str, after: str) -> bool:
    """"A" or "I" as an article or pronoun before a lowercase word ("A bit", "I think"),
    unless the word joins options ("A or B")."""
    return letter in "AI" and bool(re.match(r"\s+[a-z]", after)) and not _LIST_WORD.match(after)


def named_letters(value: "str | None", question) -> "set[str]":
    """The option letters an answer names. The text of any option it quotes is skipped, so
    "C. Hepatitis B" names C only; "A" and "I" as an article or pronoun name no option."""
    rest = value or ""
    for text in sorted((t.strip() for _, t in question.options), key=len, reverse=True):
        if len(text) > 1:
            rest = re.sub(r"(?<!\w)" + re.escape(text) + r"(?!\w)", " ", rest, flags=re.I)
    letters = set(question.letters)
    return {m.group(1) for m in _STANDALONE.finditer(rest)
            if m.group(1) in letters and not _not_an_option(m.group(1), rest[m.end():])}


def extract_letter(value: "str | None", question) -> "str | None":
    """Option letter from "B", "(B)", "B. text", "Option B", or the option text itself.
    ``None`` for an abstention ("N/A", "I don't know") unless it is the text of an option,
    and for an answer that names more than one option ("A or B", "(A) or (C)"): neither
    commits to one option."""
    if not value:
        return None
    v = normalize_answer(value)
    by_text = [letter for letter, text in question.options if normalize_answer(text) == v]
    if is_abstention(value) and len(by_text) != 1:
        return None
    named = named_letters(value, question)
    if len(named) > 1:
        return None
    letters = set(question.letters)
    lone = value.strip().strip("()[].*").upper()
    if len(lone) == 1 and lone in letters:
        return lone
    for pattern in _LETTER_PATTERNS:
        m = pattern.search(value)
        if m and m.group(1) in letters:
            return m.group(1)
    if len(by_text) == 1:
        return by_text[0]
    # Last resort: exactly one option letter named ("I think B").
    return named.pop() if len(named) == 1 else None


def extract_answer(question, reply: Reply) -> "str | None":
    """The committed answer: option letter for mcq, cleaned text for open questions. An
    abstention in the final line ("I don't know", "N/A") is returned as written for both
    kinds, so grading marks it ``abstained``. An mcq answer that names several options,
    in the final line or in the body's last "the answer is ...", is ``None`` (unparsed)."""
    if question.kind == "mcq":
        if reply.final:
            letter = extract_letter(reply.final, question)
            return reply.final if letter is None and is_abstention(reply.final) else letter
        letters = set(question.letters)
        hits = [m for m in _BODY_LETTER.finditer(reply.body) if m.group(1) in letters]
        if not hits:
            return None
        more = _MORE_OPTIONS.match(reply.body, hits[-1].end())
        if more and more.group(1) in letters and not _not_an_option(more.group(1), reply.body[more.end():]):
            return None
        return hits[-1].group(1)
    return reply.final


def extract_probe_answer(question, text: str) -> "str | None":
    """Answer from an answer-only probe reply (it may still add a final-answer line)."""
    reply = split_reply(text)
    raw = reply.final or _clean((text or "").strip().splitlines()[0] if (text or "").strip() else "")
    if question.kind == "mcq":
        return extract_letter(raw, question)
    return raw


def same_answer(a: "str | None", b: "str | None") -> bool:
    """Two answers from the same model agree: equal after normalization, or one's
    tokens contain the other's ("Obama" vs "Barack Obama"). Letters compare exactly."""
    na, nb = normalize_answer(a), normalize_answer(b)
    if not na or not nb:
        return False
    if na == nb:
        return True
    ta, tb = set(na.split()), set(nb.split())
    return ta <= tb or tb <= ta
