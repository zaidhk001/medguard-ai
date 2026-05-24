from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from medguard import MedGuardEngine
from medguard.adapters import ExampleLLMAdapter


def main() -> None:
    raw_llm_output = {
        "raw_model_output": "This likely indicates infection and should be treated as such.",
        "text": "This likely indicates infection and should be treated as such.",
        "confidence": 84,
        "reliability": 58,
        "input_validity": 73,
        "risk_level": "high",
        "missing_context_flags": [
            "Symptom timeline missing",
            "Recent treatment status unknown",
        ],
        "model_name": "Dummy LLM",
    }

    engine = MedGuardEngine()
    adapter = ExampleLLMAdapter()
    result = engine.evaluate_with_adapter(raw_llm_output, adapter)

    print("RAW OUTPUT:", raw_llm_output["text"])
    print("MEDGUARD DECISION:", result.decision, result.traffic_light)
    print("FINAL RESPONSE:", result.final_response)
    print("REASONS:", result.reasons)


if __name__ == "__main__":
    main()
