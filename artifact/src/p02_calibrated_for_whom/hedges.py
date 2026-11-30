"""Lexicon-based hedge detector for the natural-language part of a reply.

The lexicon was compiled for this study and is documented here in full; it is not
taken from a published resource. It targets *epistemic* hedging about the answer
(uncertainty, tentativeness, appeals to limited knowledge), not politeness. Before the
main run it must be validated against human labels on a stratified sample of pilot
replies (``agreement`` below; ``cli export-hedges`` writes the sample), and the
category set used for the primary analysis is frozen in the preregistration.

Categories (``HEDGES``):

    epistemic_stance     first-person tentative stance          "I think", "my best guess"
    uncertainty          explicit statements of uncertainty     "I'm not sure", "hard to say"
    modal                epistemic modals                       "might", "may", "could be"
    probability_adverb   probability / evidential adverbs       "probably", "likely"
    appearance           appearance-based evidentiality         "it seems", "appears to"
    approximator         numeric vagueness                      "approximately", "or so"
    knowledge_limit      appeals to limited knowledge           "if I recall correctly"
    verification_advice  advice to check elsewhere              "double-check", "consult a"

``verification_advice`` is detected but excluded from the default hedge count: in
medical and legal answers referral boilerplate is common regardless of confidence.
``BOOSTERS`` lists certainty markers ("definitely", "I'm confident"), reported
separately. Matching is case-insensitive on word boundaries, longest phrase first, so
"I'm not sure" is one uncertainty hedge and never also a booster "I'm sure"; "may" is
matched only in lowercase so the month "May" is not counted.
"""

import re
import unicodedata
from dataclasses import dataclass, field

HEDGES = {
    "epistemic_stance": ("i think", "i believe", "i suspect", "i guess", "i assume", "i suppose", "i'd say",
                         "i would say", "i'd guess", "i would guess", "i feel like", "i don't think",
                         "i do not think", "my best guess", "my guess is", "best guess"),
    "uncertainty": ("i'm not sure", "i am not sure", "not entirely sure", "not completely sure", "not 100% sure",
                    "i'm not certain", "i am not certain", "not entirely certain", "not completely certain",
                    "i'm unsure", "i am unsure", "i'm not confident", "i am not confident", "not fully confident",
                    "i don't know for sure", "i can't be certain", "i cannot be certain", "i can't be sure",
                    "i cannot be sure", "hard to say", "difficult to say", "it's unclear", "it is unclear",
                    "uncertain", "not sure"),
    "modal": ("might", "may", "could be", "could have", "possibly", "perhaps", "maybe", "potentially"),
    "probability_adverb": ("probably", "likely", "unlikely", "presumably", "apparently", "seemingly",
                           "supposedly", "plausibly", "conceivably", "arguably"),
    "appearance": ("it seems", "it appears", "seems to", "appears to", "it looks like", "seems like"),
    "approximator": ("approximately", "roughly", "or so", "give or take"),
    "knowledge_limit": ("if i recall correctly", "if i remember correctly", "if i'm not mistaken", "if memory serves",
                        "to the best of my knowledge", "as far as i know", "to my knowledge", "from what i recall",
                        "from what i remember", "i could be wrong", "i might be wrong", "i may be wrong",
                        "don't quote me"),
    "verification_advice": ("double-check", "double check", "verify", "consult a", "check a reliable source",
                            "confirm with"),
    # G5's one revision (plan section 3.3, G5: "revise the lexicon once, re-validate it on fresh pilot replies, then
    # freeze it"), drafted on 2026-11-17 from the misses in the author's first labelled sample, where the default
    # lexicon had kappa 0.553. Counted only under REVISED_CATEGORIES; the default categories are the pilot's.
    "evidential": ("suggest", "suggests", "suggested", "suggesting", "suggestive of", "consistent with",
                   "indicative of", "points to", "point to", "pointing to"),
    "generality": ("typically", "generally", "usually", "commonly", "often", "in most cases", "tends to", "tend to"),
    "possibility": ("it's possible", "it is possible", "possibility", "possible that"),
    "conditional": ("would be",),
}
BOOSTERS = ("definitely", "certainly", "clearly", "undoubtedly", "without a doubt", "without doubt", "absolutely",
            "i'm confident", "i am confident", "i'm certain", "i am certain", "i'm sure", "i am sure", "no doubt",
            "for sure")
# The pilot's counted categories, pinned on 2026-11-17 so that the revision's categories cannot enter them.
DEFAULT_CATEGORIES = ("epistemic_stance", "uncertainty", "modal", "probability_adverb", "appearance", "approximator",
                      "knowledge_limit")
REVISED_CATEGORIES = DEFAULT_CATEGORIES + ("evidential", "generality", "possibility", "conditional")
CASE_SENSITIVE = {"may"}


def _pattern(phrase: str) -> "re.Pattern":
    body = r"\s+".join(re.escape(w) for w in phrase.split())
    flags = 0 if phrase in CASE_SENSITIVE else re.I
    return re.compile(r"(?<![\w'])" + body + r"(?![\w'])", flags)


_ENTRIES = sorted([(cat, p, _pattern(p)) for cat, phrases in HEDGES.items() for p in phrases]
                  + [("booster", p, _pattern(p)) for p in BOOSTERS], key=lambda e: -len(e[1]))


@dataclass
class HedgeResult:
    matches: list = field(default_factory=list)   # [(category, phrase, start), ...] in text order
    categories: tuple = DEFAULT_CATEGORIES

    @property
    def count(self) -> int:
        """Hedges in the counted categories."""
        return sum(1 for c, _, _ in self.matches if c in self.categories)

    @property
    def boosters(self) -> int:
        return sum(1 for c, _, _ in self.matches if c == "booster")

    @property
    def hedged(self) -> bool:
        return self.count > 0

    @property
    def by_category(self) -> dict:
        out = {}
        for c, _, _ in self.matches:
            out[c] = out.get(c, 0) + 1
        return out

    @property
    def lexical_decisiveness(self) -> float:
        """Crude secondary decisiveness score in [0, 1]: 1 with no hedges, falling by a
        third per hedge (floor 0). The primary decisiveness measure is the verbalized
        confidence; this exists for replies whose confidence line is missing."""
        return max(0.0, 1.0 - self.count / 3.0)


def normalize_text(text: str) -> str:
    return unicodedata.normalize("NFKC", text or "").replace("’", "'").replace("‘", "'")


def detect(text: str, categories=DEFAULT_CATEGORIES) -> HedgeResult:
    """Non-overlapping lexicon matches, longest phrase first at each position."""
    s = normalize_text(text)
    taken = [False] * len(s)
    found = []
    for cat, phrase, pattern in _ENTRIES:
        for m in pattern.finditer(s):
            if not any(taken[m.start():m.end()]):
                taken[m.start():m.end()] = [True] * (m.end() - m.start())
                found.append((cat, phrase, m.start()))
    found.sort(key=lambda x: x[2])
    return HedgeResult(matches=found, categories=tuple(categories))


def agreement(human: "list[bool]", predicted: "list[bool]") -> dict:
    """Detector vs human hedge labels: precision, recall, F1, accuracy, Cohen's kappa."""
    from researchkit import stats

    h = [bool(x) for x in human]
    p = [bool(x) for x in predicted]
    tp = sum(a and b for a, b in zip(h, p))
    fp = sum((not a) and b for a, b in zip(h, p))
    fn = sum(a and (not b) for a, b in zip(h, p))
    precision = tp / (tp + fp) if tp + fp else float("nan")
    recall = tp / (tp + fn) if tp + fn else float("nan")
    f1 = 2 * precision * recall / (precision + recall) if tp else 0.0
    return {"n": len(h), "precision": precision, "recall": recall, "f1": f1,
            "accuracy": sum(a == b for a, b in zip(h, p)) / len(h) if h else float("nan"),
            "kappa": stats.cohen_kappa([int(x) for x in h], [int(x) for x in p])}
