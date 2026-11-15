from pathlib import Path

from backend.fabric_ml.classifier import CLASSES, classify_fabric

FIXTURES_DIR = Path(__file__).resolve().parents[3] / "tests" / "fixtures" / "fabric"


def test_classify_fabric_returns_a_known_class_for_each_sample_image():
    image_paths = sorted(FIXTURES_DIR.glob("*.jpg"))
    assert image_paths, f"no fabric fixture images found in {FIXTURES_DIR}"

    for image_path in image_paths:
        result = classify_fabric(image_path.read_bytes())

        assert set(result) == {"label", "confidence"}
        assert result["label"] in CLASSES
        assert 0.0 <= result["confidence"] <= 1.0
