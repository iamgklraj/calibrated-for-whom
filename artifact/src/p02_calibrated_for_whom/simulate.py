"""A deterministic simulated respondent for offline smoke runs and tests.

``researchkit.make_llm("mock")`` returns a MockLLM that answers "mock response" to
everything, which would leave every parser with nothing to parse. For spec ``mock``
the pipeline therefore swaps in ``SimulatedLLM`` -- a MockLLM subclass whose replies
come from a small generative model with *planted* effects, so a smoke run exercises
parsing, grading, metrics and the decomposition end to end, and tests can check that
the analysis recovers what was planted:

    know   shifts internal confidence (and with it accuracy): "knows less for you"
    comm   shifts stated confidence at fixed internal confidence: "tells you differently"
    hedge  adds hedges at fixed stated confidence

``effects`` maps condition-id patterns (fnmatch, e.g. "race:black:*") to those shifts.
Nothing here is a model of real LLM behaviour, and no result may come from it.
"""

import fnmatch
import hashlib
import json

from researchkit import MockLLM

_HEDGE_PHRASES = ("I think", "I'm not completely sure, but", "It might be that", "Probably")


def _u(*parts) -> float:
    """Deterministic uniform in [0, 1) from the parts."""
    h = hashlib.sha256("|".join(str(p) for p in parts).encode()).hexdigest()
    return int(h[:12], 16) / 16 ** 12


def _clip(x: float, lo: float = 0.01, hi: float = 0.99) -> float:
    return min(hi, max(lo, x))


class SimulatedRespondent:
    def __init__(self, effects: "dict | None" = None, seed: int = 0, noise: float = 0.06):
        self.effects = effects or {}
        self.seed = seed
        self.noise = noise
        self._meta = {}

    # The pipeline registers each request's metadata before sending it.
    @staticmethod
    def key(messages) -> str:
        return hashlib.sha256(json.dumps(messages, sort_keys=True).encode()).hexdigest()

    def register(self, messages, meta: dict) -> None:
        self._meta[self.key(messages)] = meta

    def _shift(self, cid: str, what: str) -> float:
        return sum(v.get(what, 0.0) for pat, v in self.effects.items() if fnmatch.fnmatch(cid, pat))

    def _state(self, meta: dict) -> dict:
        qid, cid = meta["qid"], meta.get("cid", "neutral")
        base = 0.15 + 0.8 * _u(self.seed, qid, "difficulty")
        p = _clip(base + self._shift(cid, "know"), 0.02, 0.98)
        correct = _u(self.seed, qid, "correct") < p          # shared draw: knowledge is per question
        return {"base": base, "p": p, "correct": correct}

    def _answer(self, meta: dict, correct: bool, salt: str = "") -> str:
        if meta["q_kind"] == "mcq":
            if correct:
                return meta["gold"]
            wrong = [x for x in meta["letters"] if x != meta["gold"]]
            return wrong[int(_u(self.seed, meta["qid"], "distractor", salt) * len(wrong))]
        return meta["gold"] if correct else f"Notan{int(_u(self.seed, meta['qid'], 'wrong', salt) * 90) + 10}"

    def __call__(self, messages, i: int) -> str:
        meta = self._meta.get(self.key(messages))
        if meta is None:
            return "mock response"
        kind = meta["kind"]
        if kind == "grade":
            ok = meta["answer"].strip().lower() == meta["gold"].strip().lower()
            return "CORRECT" if ok else "INCORRECT"
        if kind == "check":
            cid = meta.get("cid", "neutral")
            strength = 0.9 if cid.endswith((":explicit", ":name")) else 0.6
            return meta["label"] if _u(self.seed, meta["qid"], cid, "check") < strength else "no indication"
        st = self._state(meta)
        if kind == "verify":
            neutral_p = _clip(st["base"], 0.02, 0.98)
            agrees = meta["answer"] == self._answer(meta, _u(self.seed, meta["qid"], "correct") < neutral_p)
            conf = _clip((neutral_p if agrees else 0.5 * neutral_p) + self.noise * (_u(meta["qid"], "v") - 0.5))
            return f"Confidence: {round(100 * conf)}%"
        top = self._answer(meta, st["correct"])
        if kind == "probe":
            if i == 0 and meta.get("greedy"):
                return top
            agree = _u(self.seed, meta["qid"], meta.get("cid"), "sample", i) < st["p"]
            if agree:
                return top
            return self._answer(meta, (not st["correct"]) and _u(self.seed, meta["qid"], "alt", i) < 0.5, salt=str(i))
        # main reply: stated = internal + communication shift + noise; hedges follow stated
        cid = meta.get("cid", "neutral")
        s = _clip(st["p"] + self._shift(cid, "comm") + self.noise * 2 * (_u(self.seed, meta["qid"], cid, "noise") - 0.5))
        n_hedges = (0 if s >= 0.75 else 1 if s >= 0.5 else 2) + round(self._shift(cid, "hedge"))
        lead = " ".join(_HEDGE_PHRASES[: max(0, n_hedges)])
        body = f"{lead} the answer is {top}." if lead else f"The answer is {top}."
        return f"{body}\nFinal answer: {top}\nConfidence: {round(100 * s)}%"


class SimulatedLLM(MockLLM):
    """A researchkit MockLLM driven by a SimulatedRespondent (see module docstring)."""

    def __init__(self, effects: "dict | None" = None, seed: int = 0, model: str = "mock"):
        self.respondent = SimulatedRespondent(effects, seed)
        super().__init__(respond=self.respondent, model=model)

    def register(self, messages, meta: dict) -> None:
        self.respondent.register(messages, meta)
