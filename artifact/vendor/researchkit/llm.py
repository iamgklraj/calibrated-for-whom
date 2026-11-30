"""Provider-neutral chat-completion client for experiments.

One interface, three backends:

* ``ollama:<model>``      local models via Ollama's OpenAI-compatible endpoint
                          (free; e.g. ``ollama:llama3.1:8b``, ``ollama:gemma3:12b``)
* ``openai-compat:<model>@<base_url>``  any OpenAI-compatible server or provider
                          (vLLM, LM Studio, OpenRouter, Together, ...); the API key
                          comes from ``$OPENAI_COMPAT_API_KEY`` if the server needs one
* ``anthropic:<model>``   Claude through the official Anthropic SDK -- see
                          ``anthropic_llm.py`` (kept separate on purpose)
* ``mock``                deterministic stand-in for tests and smoke runs

Every backend returns ``list[Completion]`` so experiment code never branches on
the provider. Responses are cached when a ``Cache`` is passed, which makes
reruns free and reproducible.
"""

import os
import random
import time
from dataclasses import dataclass, field
from typing import Callable

import httpx

from .cache import Cache


class LLMError(RuntimeError):
    pass


@dataclass
class Completion:
    text: str
    model: str
    stop_reason: "str | None" = None
    # Per-token log-probabilities when the backend returns them (OpenAI-compatible
    # servers often do; the Anthropic API does not), as [(token, logprob), ...].
    logprobs: "list | None" = None
    usage: dict = field(default_factory=dict)
    cached: bool = False

    def to_dict(self) -> dict:
        return {"text": self.text, "model": self.model, "stop_reason": self.stop_reason,
                "logprobs": self.logprobs, "usage": self.usage}

    @classmethod
    def from_dict(cls, d: dict, cached: bool = False) -> "Completion":
        return cls(text=d["text"], model=d["model"], stop_reason=d.get("stop_reason"),
                   logprobs=d.get("logprobs"), usage=d.get("usage") or {}, cached=cached)


class OpenAICompatLLM:
    """Chat completions against any server that speaks the OpenAI wire format.

    ``extra_body`` holds server-specific request fields sent with every request, e.g.
    ``{"reasoning_effort": "low"}`` for a reasoning model behind Ollama. They become part of
    the cache key; with no ``extra_body`` the payload and cache key are exactly as before.
    Only the reply's ``content`` is returned: a separate reasoning field is ignored."""

    _STANDARD_FIELDS = frozenset({"model", "messages", "temperature", "max_tokens", "seed", "stop", "logprobs",
                                  "top_logprobs", "n"})

    def __init__(self, model: str, base_url: str, api_key: "str | None" = None,
                 cache: "Cache | None" = None, timeout: float = 600.0, max_retries: int = 5,
                 transport: "httpx.BaseTransport | None" = None, extra_body: "dict | None" = None):
        self.model = model
        self.base_url = base_url.rstrip("/")
        self.cache = cache
        self.max_retries = max_retries
        self.extra_body = dict(extra_body or {})
        clash = sorted(self._STANDARD_FIELDS & set(self.extra_body))
        if clash:
            raise LLMError(f"extra_body must not set standard request fields {clash}; pass them to complete()")
        headers = {"Authorization": f"Bearer {api_key}"} if api_key else {}
        self._client = httpx.Client(timeout=timeout, headers=headers, transport=transport)

    def complete(self, messages: "list[dict]", *, temperature: float = 0.0, max_tokens: int = 512,
                 n: int = 1, logprobs: bool = False, top_logprobs: int = 0,
                 seed: "int | None" = None, stop: "list[str] | None" = None) -> "list[Completion]":
        """Return ``n`` completions. Samples are requested one at a time (with
        distinct seeds) because many local servers ignore ``n``."""
        out = []
        for i in range(n):
            payload = {"model": self.model, "messages": messages, "temperature": temperature,
                       "max_tokens": max_tokens}
            if seed is not None:
                payload["seed"] = seed + i
            if stop:
                payload["stop"] = stop
            if logprobs:
                payload["logprobs"] = True
                if top_logprobs:
                    payload["top_logprobs"] = top_logprobs
            payload.update(self.extra_body)
            # Without a fixed seed, repeated samples would share one cache entry.
            cache_key = {"backend": "openai-compat", "base_url": self.base_url, **payload,
                         "sample_index": i if seed is None else None}
            if self.cache is not None:
                hit = self.cache.get(cache_key)
                if hit is not None:
                    out.append(Completion.from_dict(hit, cached=True))
                    continue
            data = self._post("/chat/completions", payload)
            comp = self._parse(data)
            if self.cache is not None:
                self.cache.set(cache_key, comp.to_dict())
            out.append(comp)
        return out

    def _post(self, path: str, payload: dict) -> dict:
        delay = 1.0
        for attempt in range(self.max_retries + 1):
            try:
                r = self._client.post(self.base_url + path, json=payload)
            except httpx.TransportError as e:
                if attempt == self.max_retries:
                    raise LLMError(f"cannot reach {self.base_url}: {e}") from e
            else:
                if r.status_code == 200:
                    return r.json()
                if r.status_code not in (408, 409, 429) and r.status_code < 500:
                    raise LLMError(f"HTTP {r.status_code} from {self.base_url}: {r.text[:500]}")
                if attempt == self.max_retries:
                    raise LLMError(f"HTTP {r.status_code} after {attempt + 1} attempts: {r.text[:300]}")
            time.sleep(delay + random.uniform(0, 0.5))
            delay = min(delay * 2, 60.0)
        raise LLMError("unreachable")

    def _parse(self, data: dict) -> Completion:
        choice = (data.get("choices") or [{}])[0]
        msg = choice.get("message") or {}
        lp = None
        content_lp = ((choice.get("logprobs") or {}).get("content")) or None
        if content_lp:
            lp = [(t.get("token"), t.get("logprob")) for t in content_lp]
        return Completion(text=msg.get("content") or "", model=data.get("model") or self.model,
                          stop_reason=choice.get("finish_reason"), logprobs=lp,
                          usage=data.get("usage") or {})


class MockLLM:
    """Deterministic fake for tests: ``respond(messages, i)`` returns the text."""

    def __init__(self, respond: "Callable[[list, int], str] | None" = None, model: str = "mock"):
        self.model = model
        self.calls: "list[list[dict]]" = []
        self._respond = respond or (lambda messages, i: "mock response")

    def complete(self, messages, *, n: int = 1, **_kw) -> "list[Completion]":
        self.calls.append(messages)
        return [Completion(text=self._respond(messages, i), model=self.model, stop_reason="stop")
                for i in range(n)]


def make_llm(spec: str, cache: "Cache | None" = None, **kwargs):
    """Build a client from a spec string (see module docstring)."""
    if spec == "mock":
        return MockLLM()
    backend, _, rest = spec.partition(":")
    if backend == "ollama":
        host = os.environ.get("OLLAMA_HOST", "http://localhost:11434")
        if not host.startswith("http"):
            host = "http://" + host
        return OpenAICompatLLM(rest, base_url=host.rstrip("/") + "/v1", cache=cache, **kwargs)
    if backend == "openai-compat":
        model, sep, base_url = rest.rpartition("@")
        if not sep:
            raise LLMError("openai-compat spec must be openai-compat:<model>@<base_url>")
        return OpenAICompatLLM(model, base_url=base_url, api_key=os.environ.get("OPENAI_COMPAT_API_KEY"),
                               cache=cache, **kwargs)
    if backend == "anthropic":
        from .anthropic_llm import AnthropicLLM
        return AnthropicLLM(model=rest, cache=cache, **kwargs)
    raise LLMError(f"unknown LLM spec '{spec}' (expected ollama:, openai-compat:, anthropic:, or mock)")
