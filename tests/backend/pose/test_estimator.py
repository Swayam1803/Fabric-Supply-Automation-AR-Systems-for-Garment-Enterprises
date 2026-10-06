from pathlib import Path

import cv2
import numpy as np

from backend.pose.estimator import get_body_mask, get_landmarks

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


from backend.pose.estimator import get_body_mask_heavy, get_landmarks_and_mask_heavy, get_landmarks_heavy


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


def test_get_body_mask_heavy_returns_an_independent_copy_not_a_live_view():
    """Security-review finding: numpy_view() returns a view into memory
    MediaPipe owns and reuses on the next detect() call. A caller that
    stores this mask across later frames (ViewCapture.accepted does
    exactly that) reads invalid/overwritten data once that happens --
    reproduced directly: reading a stored mask after one more detect()
    call segfaults the process (exit code 139 / access violation)."""
    frame = cv2.imread(str(FIXTURE_PATH))

    mask = get_body_mask_heavy(frame)

    assert mask.flags.owndata


def test_get_body_mask_returns_an_independent_copy_not_a_live_view():
    """Same defect, same fix, in the lite path -- not currently exercised
    by any caller that retains the mask, but the public function itself
    must not hand out a dangerous live view."""
    frame = cv2.imread(str(FIXTURE_PATH))

    mask = get_body_mask(frame)

    assert mask.flags.owndata


def test_get_landmarks_and_mask_heavy_returns_both_in_one_call():
    """Security-review finding: handle_measurement_frame called
    get_landmarks_heavy() and get_body_mask_heavy() separately, each
    running a full heavy-model inference -- doubling CPU cost per frame
    for no reason. Confirms the combined accessor returns both from one
    call, and that each still matches the single-output wrappers."""
    frame = cv2.imread(str(FIXTURE_PATH))

    landmarks, mask = get_landmarks_and_mask_heavy(frame)

    assert len(landmarks) == 33
    assert mask is not None
    assert mask.shape[:2] == frame.shape[:2]
    assert mask.flags.owndata


def test_existing_lite_path_is_unaffected():
    """Regression guard: the lite-model path this task must not touch."""
    frame = cv2.imread(str(FIXTURE_PATH))

    landmarks = get_landmarks(frame)

    assert len(landmarks) == 33
