from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from medguard import MedGuardEngine
from medguard.adapters import ExampleClassifierAdapter


def main() -> None:
    raw_classifier_output = {
        "label": "More Concerning Pattern",
        "raw_model_output": "MORE CONCERNING PATTERN",
        "summary": "The pattern appears closer to the more concerning reference class.",
        "confidence": 88,
        "reliability": 69,
        "input_validity": 82,
        "evidence_strength": 74,
        "risk_level": "medium",
        "missing_context_flags": ["Recent treatment context unavailable"],
        "model_name": "Dummy Classifier",
    }

    engine = MedGuardEngine()
    adapter = ExampleClassifierAdapter()
    result = engine.evaluate_with_adapter(raw_classifier_output, adapter)

    print("RAW OUTPUT:", raw_classifier_output["summary"])
    print("MEDGUARD DECISION:", result.decision, result.traffic_light)
    print("FINAL RESPONSE:", result.final_response)
    print("REASONS:", result.reasons)


if __name__ == "__main__":
    main()
