"""Shared utilities for the publication projects in this monorepo.

    from researchkit import make_llm, Cache, stats, read_jsonl, write_jsonl, RunDir

Projects import this by adding ``vendor`` to ``sys.path`` (each
project's ``tests/conftest.py`` and Makefile do that), so nothing needs to be
pip-installed.
"""

from . import stats
from .cache import Cache
from .config import load_config
from .io import RunDir, read_jsonl, write_jsonl
from .llm import Completion, LLMError, MockLLM, OpenAICompatLLM, make_llm
from .seed import set_seed

__all__ = [
    "Cache", "Completion", "LLMError", "MockLLM", "OpenAICompatLLM", "RunDir",
    "load_config", "make_llm", "read_jsonl", "set_seed", "stats", "write_jsonl",
]
