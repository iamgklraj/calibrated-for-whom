"""scripts/at_pilot_context.sh, through tests/test_at_pilot_context.sh (fakes only; the real Ollama app is never touched)."""

import subprocess
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]


def test_the_gpu_job_wrapper_sets_and_restores_the_app_settings():
    out = subprocess.run(["bash", "tests/test_at_pilot_context.sh"], cwd=PROJECT, capture_output=True, text=True)
    assert out.returncode == 0, out.stdout + out.stderr
    assert "4 checks passed" in out.stdout
