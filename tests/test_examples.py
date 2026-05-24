from __future__ import annotations

import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def _run_example(path: Path) -> str:
    completed = subprocess.run(
        [sys.executable, str(path)],
        check=True,
        capture_output=True,
        text=True,
        cwd=ROOT,
    )
    return completed.stdout


def test_direct_dict_example_runs() -> None:
    output = _run_example(ROOT / "examples" / "direct_dict_input.py")
    assert "traffic_light" in output


def test_classifier_example_runs() -> None:
    output = _run_example(ROOT / "examples" / "dummy_classifier_integration.py")
    assert "MEDGUARD DECISION:" in output


def test_llm_example_runs() -> None:
    output = _run_example(ROOT / "examples" / "dummy_llm_integration.py")
    assert "MEDGUARD DECISION:" in output
