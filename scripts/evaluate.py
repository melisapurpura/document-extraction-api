import asyncio
import json
import sys
from pathlib import Path
from typing import Any

# Allow `python scripts/evaluate.py` to import the application package
# when the command is executed from the repository root.
REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
if str(REPOSITORY_ROOT) not in sys.path:
    sys.path.insert(0, str(REPOSITORY_ROOT))

from app.models import ExtractionRequest
from app.services.extractor import ExtractionService

DATASET_PATH = REPOSITORY_ROOT / "evaluation" / "golden_dataset.json"


def exact_match(expected: Any, actual: Any) -> int:
    return int(expected == actual)


async def main() -> None:
    cases = json.loads(DATASET_PATH.read_text(encoding="utf-8"))
    service = ExtractionService()

    total_fields = 0
    correct_fields = 0
    failures: list[dict[str, Any]] = []

    for case in cases:
        request = ExtractionRequest(**case["input"])
        actual = await service.extract(request)

        for field, expected_value in case["expected"].items():
            total_fields += 1
            actual_value = actual.get(field)
            is_correct = exact_match(expected_value, actual_value)
            correct_fields += is_correct

            if not is_correct:
                failures.append(
                    {
                        "case_id": case["id"],
                        "field": field,
                        "expected": expected_value,
                        "actual": actual_value,
                    }
                )

    accuracy = correct_fields / total_fields if total_fields else 0
    report = {
        "prompt_version": service.prompt_version,
        "cases": len(cases),
        "evaluated_fields": total_fields,
        "correct_fields": correct_fields,
        "field_exact_match_accuracy": round(accuracy, 4),
        "failures": failures,
    }

    print(json.dumps(report, indent=2, ensure_ascii=False))

    # CI can reject regressions below the agreed threshold.
    if accuracy < 0.95:
        raise SystemExit("Evaluation threshold not met: accuracy must be >= 0.95")


if __name__ == "__main__":
    asyncio.run(main())
