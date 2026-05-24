from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from medguard import MedGuardEngine


def main() -> None:
    engine = MedGuardEngine()
    result = engine.evaluate(
        {
            "raw_model_output": "MORE CONCERNING PATTERN",
            "confidence": 99.9,
            "reliability": 67.7,
            "input_validity": 91.0,
            "risk_level": "high",
            "metadata": {
                "model_name": "Basic CBC Model",
                "task_type": "clinical_pattern_interpretation",
            },
        }
    )

    print(result.to_dict())


if __name__ == "__main__":
    main()
