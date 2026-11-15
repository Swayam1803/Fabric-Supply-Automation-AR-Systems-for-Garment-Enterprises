from pathlib import Path

import cv2
import numpy as np

from backend.pose.estimator import get_landmarks

FIXTURE_PATH = Path(__file__).resolve().parents[2] / "fixtures" / "sample_person.jpg"


def test_get_landmarks_returns_33_landmarks_for_known_image():
    frame = cv2.imread(str(FIXTURE_PATH))

    landmarks = get_landmarks(frame)

    assert len(landmarks) == 33
    for lm in landmarks:
        assert -1.0 <= lm.x <= 2.0
        assert -1.0 <= lm.y <= 2.0
        assert 0.0 <= lm.visibility <= 1.0


def test_get_landmarks_returns_empty_list_when_no_person_present():
    blank_frame = np.zeros((480, 640, 3), dtype=np.uint8)

    landmarks = get_landmarks(blank_frame)

    assert landmarks == []


from backend.pose.estimator import get_body_mask_heavy, get_landmarks_heavy


def test_get_landmarks_heavy_returns_33_landmarks_for_known_image():
    frame = cv2.imread(str(FIXTURE_PATH))

    landmarks = get_landmarks_heavy(frame)

    assert len(landmarks) == 33
    for lm in landmarks:
        assert 0.0 <= lm.visibility <= 1.0


def test_get_landmarks_heavy_returns_empty_list_when_no_person_present():
    blank_frame = np.zeros((480, 640, 3), dtype=np.uint8)

    assert get_landmarks_heavy(blank_frame) == []


def test_get_body_mask_heavy_returns_a_frame_sized_mask_for_known_image():
    frame = cv2.imread(str(FIXTURE_PATH))

    mask = get_body_mask_heavy(frame)

    assert mask is not None
    assert mask.shape[:2] == frame.shape[:2]


def test_existing_lite_path_is_unaffected():
    """Regression guard: the lite-model path this task must not touch."""
    frame = cv2.imread(str(FIXTURE_PATH))

    landmarks = get_landmarks(frame)

    assert len(landmarks) == 33
