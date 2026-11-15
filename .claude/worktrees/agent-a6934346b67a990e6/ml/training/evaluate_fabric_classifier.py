"""Evaluate the quantized ONNX fabric classifier on the held-out test split.
Real accuracy only -- never invented. Run: python -m ml.training.evaluate_fabric_classifier
"""

import json
import logging
from pathlib import Path

from backend.fabric_ml.classifier import CLASSES, classify_fabric

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

TEST_DIR = Path(__file__).resolve().parents[2] / "ml" / "models" / "fabric_dataset" / "test"
RESULTS_PATH = Path(__file__).resolve().parents[2] / "benchmarks" / "results" / "fabric_classifier_accuracy.json"


def evaluate() -> dict:
    per_class = {c: {"correct": 0, "total": 0} for c in CLASSES}
    confusion = {actual: {predicted: 0 for predicted in CLASSES} for actual in CLASSES}

    for class_name in CLASSES:
        class_dir = TEST_DIR / class_name
        for image_path in sorted(class_dir.glob("*.jpg")):
            prediction = classify_fabric(image_path.read_bytes())["label"]
            per_class[class_name]["total"] += 1
            confusion[class_name][prediction] += 1
            if prediction == class_name:
                per_class[class_name]["correct"] += 1

    total_correct = sum(v["correct"] for v in per_class.values())
    total_images = sum(v["total"] for v in per_class.values())
    results = {
        "overall_accuracy": total_correct / total_images if total_images else 0.0,
        "total_test_images": total_images,
        "per_class": {
            c: {
                **v,
                "accuracy": v["correct"] / v["total"] if v["total"] else 0.0,
            }
            for c, v in per_class.items()
        },
        "confusion_matrix": confusion,
    }

    RESULTS_PATH.parent.mkdir(parents=True, exist_ok=True)
    RESULTS_PATH.write_text(json.dumps(results, indent=2))
    logger.info("accuracy=%.3f over %d test images -- saved to %s", results["overall_accuracy"], total_images, RESULTS_PATH)
    return results


if __name__ == "__main__":
    evaluate()
