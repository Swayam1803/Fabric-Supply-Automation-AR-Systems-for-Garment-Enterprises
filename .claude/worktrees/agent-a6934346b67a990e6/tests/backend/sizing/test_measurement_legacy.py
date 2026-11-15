import cv2
import pytest

from backend.pose.estimator import Landmark, get_landmarks
from backend.sizing.measurement_legacy import estimate_measurements_cm

FIXTURE_PATH = "tests/fixtures/sample_person.jpg"


def _fixture_landmarks_and_size():
    frame = cv2.imread(FIXTURE_PATH)
    landmarks = get_landmarks(frame)
    height, width = frame.shape[:2]
    return landmarks, width, height


def test_estimate_measurements_cm_returns_sane_values_for_a_real_person():
    landmarks, width, height = _fixture_landmarks_and_size()
    assert landmarks, "fixture image should have a detectable person"

    result = estimate_measurements_cm(landmarks, width, height, height_cm=175)

    assert set(result) == {"chest_cm", "waist_cm", "hip_cm"}
    for key, value in result.items():
        assert 40 <= value <= 200, f"{key}={value} is outside a plausible human range"


def test_estimate_measurements_cm_rejects_empty_landmarks():
    with pytest.raises(ValueError):
        estimate_measurements_cm([], 100, 100, height_cm=175)


def test_estimate_measurements_cm_rejects_non_positive_height():
    landmarks, width, height = _fixture_landmarks_and_size()
    with pytest.raises(ValueError):
        estimate_measurements_cm(landmarks, width, height, height_cm=0)
