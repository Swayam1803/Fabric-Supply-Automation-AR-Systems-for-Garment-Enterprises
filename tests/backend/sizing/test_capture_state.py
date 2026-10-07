import numpy as np

from backend.pose.estimator import Landmark
from backend.sizing.capture_state import CaptureState, ViewCapture
from backend.sizing.pipeline import load_config

LEFT_SHOULDER, RIGHT_SHOULDER = 11, 12
LEFT_HIP, RIGHT_HIP = 23, 24

CONFIG = load_config()
IMG_W, IMG_H = 400, 1000


def _good_landmarks() -> list[Landmark]:
    """A centered, correctly-proportioned, arms-away front pose that should
    pass every gate."""
    lm = [Landmark(x=0.5, y=0.5, z=0.0, visibility=1.0) for _ in range(33)]
    lm[0] = Landmark(x=0.5, y=0.08, z=0.0, visibility=1.0)  # nose
    lm[LEFT_SHOULDER] = Landmark(x=0.40, y=0.20, z=0.0, visibility=1.0)
    lm[RIGHT_SHOULDER] = Landmark(x=0.60, y=0.20, z=0.0, visibility=1.0)
    lm[LEFT_HIP] = Landmark(x=0.45, y=0.50, z=0.0, visibility=1.0)
    lm[RIGHT_HIP] = Landmark(x=0.55, y=0.50, z=0.0, visibility=1.0)
    for i in (27, 28, 29, 30, 31, 32):  # ankles/heels/foot-index
        lm[i] = Landmark(x=0.5, y=0.90, z=0.0, visibility=1.0)
    return lm


def _good_mask() -> np.ndarray:
    """Body spans 10%-90% of frame height (80% -- inside the 70-92% gate),
    and is comfortably narrower than 1.6x the synthetic shoulder width at
    chest height, so the arms-away-from-torso check passes."""
    mask = np.zeros((IMG_H, IMG_W), dtype=np.uint8)
    mask[int(IMG_H * 0.10):int(IMG_H * 0.90), 150:250] = 255
    return mask


def test_waiting_for_body_when_no_landmarks_detected():
    view = ViewCapture("front", CONFIG)

    status = view.submit_frame([], None, IMG_W, IMG_H)

    assert status["state"] == CaptureState.WAITING_FOR_BODY.value
    assert status["accepted_count"] == 0


def test_adjust_distance_when_body_too_small_in_frame():
    view = ViewCapture("front", CONFIG)
    mask = np.zeros((IMG_H, IMG_W), dtype=np.uint8)
    mask[400:600, 150:250] = 255  # only 20% of frame height

    status = view.submit_frame(_good_landmarks(), mask, IMG_W, IMG_H)

    assert status["state"] == CaptureState.ADJUST_DISTANCE.value


def test_accepts_a_good_frame_and_increments_count():
    view = ViewCapture("front", CONFIG)

    status = view.submit_frame(_good_landmarks(), _good_mask(), IMG_W, IMG_H)

    assert status["accepted_count"] == 1
    assert status["state"] == CaptureState.CAPTURING.value


def test_reaches_done_after_frames_per_view_good_frames():
    view = ViewCapture("front", CONFIG)
    landmarks, mask = _good_landmarks(), _good_mask()

    status = None
    for _ in range(CONFIG["frames_per_view"]):
        status = view.submit_frame(landmarks, mask, IMG_W, IMG_H)

    assert status["done"] is True
    assert status["state"] == CaptureState.DONE.value
    assert len(view.accepted) == CONFIG["frames_per_view"]


def _profile_landmarks(low_visibility_side: str) -> list[Landmark]:
    """A realistic side-profile pose: both shoulders/hips project to nearly
    the same x (true profile), but only the near side's landmarks have
    real visibility -- the far side is occluded by the body, exactly like
    a real side-view capture. The previous both-sides-required visibility
    gate made this impossible to ever pass."""
    lm = [Landmark(x=0.5, y=0.5, z=0.0, visibility=1.0) for _ in range(33)]
    lm[0] = Landmark(x=0.5, y=0.08, z=0.0, visibility=1.0)  # nose
    lm[LEFT_SHOULDER] = Landmark(x=0.50, y=0.20, z=0.0, visibility=1.0)
    lm[RIGHT_SHOULDER] = Landmark(x=0.50, y=0.20, z=0.0, visibility=1.0)
    lm[LEFT_HIP] = Landmark(x=0.50, y=0.50, z=0.0, visibility=1.0)
    lm[RIGHT_HIP] = Landmark(x=0.50, y=0.50, z=0.0, visibility=1.0)
    for i in (27, 28, 29, 30, 31, 32):  # ankles/heels/foot-index
        lm[i] = Landmark(x=0.5, y=0.90, z=0.0, visibility=1.0)

    occluded = {"left": (LEFT_SHOULDER, LEFT_HIP, 27, 29, 31), "right": (RIGHT_SHOULDER, RIGHT_HIP, 28, 30, 32)}[low_visibility_side]
    for i in occluded:
        lm[i] = Landmark(x=lm[i].x, y=lm[i].y, z=0.0, visibility=0.2)  # occluded by the near side of the body
    return lm


def test_side_view_accepts_a_frame_where_only_the_near_side_landmarks_are_visible():
    """Real-world bug report: front view captures fine, but side view
    never captures a single frame even standing correctly in frame. Root
    cause: every far-side landmark is occluded in a genuine profile pose,
    so MediaPipe correctly reports low visibility for them -- requiring
    BOTH sides visible (as front correctly does) made a true side pose
    impossible to ever pass."""
    front_shoulder_width_px = abs(0.60 - 0.40) * IMG_W
    landmarks = _profile_landmarks(low_visibility_side="right")
    view = ViewCapture("side", CONFIG, reference_shoulder_width_px=front_shoulder_width_px)

    status = view.submit_frame(landmarks, _good_mask(), IMG_W, IMG_H)

    assert status["accepted_count"] == 1


def test_side_view_accepts_a_frame_with_low_visibility_feet_on_both_sides():
    """Real-world bug report (with backend logs from the actual user):
    nose/shoulder/hip were consistently ~0.93-1.0 visible on BOTH sides,
    but ankle/heel/foot-index were consistently low (0.02-0.36) on BOTH
    sides simultaneously -- not a left-vs-right occlusion pattern at all,
    just MediaPipe genuinely struggling to confidently place small,
    distant foot landmarks in a side pose. None of chest/waist/hip/neck/
    shoulder/sleeve need foot landmarks, and the mask-based distance gate
    already verifies the whole body is framed -- requiring confident
    ankle/heel/foot-index visibility was an unnecessary, too-strict bar."""
    front_shoulder_width_px = abs(0.60 - 0.40) * IMG_W
    landmarks = _profile_landmarks(low_visibility_side="right")
    for i in (27, 28, 29, 30, 31, 32):  # ankles/heels/foot-index, both sides
        landmarks[i] = Landmark(x=landmarks[i].x, y=landmarks[i].y, z=0.0, visibility=0.1)
    view = ViewCapture("side", CONFIG, reference_shoulder_width_px=front_shoulder_width_px)

    status = view.submit_frame(landmarks, _good_mask(), IMG_W, IMG_H)

    assert status["accepted_count"] == 1


def test_side_view_rejects_a_frontal_pose_as_not_in_profile():
    front_shoulder_width_px = abs(0.60 - 0.40) * IMG_W  # matches _good_landmarks()
    view = ViewCapture("side", CONFIG, reference_shoulder_width_px=front_shoulder_width_px)

    status = view.submit_frame(_good_landmarks(), _good_mask(), IMG_W, IMG_H)

    assert status["state"] == CaptureState.HOLD_POSE.value
    assert status["accepted_count"] == 0


def test_times_out_after_too_many_failed_attempts():
    """A connection that never produces a gate-passing frame must not be
    allowed to keep triggering heavy-model inference forever -- caps total
    attempts (accepted or not) at a config-bounded limit."""
    config = {**CONFIG, "max_attempts_per_view": 5}
    view = ViewCapture("front", config)

    status = None
    for _ in range(5):
        status = view.submit_frame([], None, IMG_W, IMG_H)  # never passes the gate

    assert status["state"] == CaptureState.TIMEOUT.value
