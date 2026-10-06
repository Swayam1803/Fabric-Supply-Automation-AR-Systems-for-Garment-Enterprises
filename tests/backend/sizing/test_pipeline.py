import numpy as np
import pytest

from backend.pose.estimator import Landmark
from backend.sizing.pipeline import load_config, run_measurement_pipeline

NOSE = 0
MOUTH_LEFT, MOUTH_RIGHT = 9, 10
LEFT_SHOULDER, RIGHT_SHOULDER = 11, 12
LEFT_ELBOW, RIGHT_ELBOW = 13, 14
LEFT_WRIST, RIGHT_WRIST = 15, 16
LEFT_HIP, RIGHT_HIP = 23, 24
LEFT_ANKLE, RIGHT_ANKLE = 27, 28
LEFT_HEEL, RIGHT_HEEL = 29, 30
LEFT_FOOT_INDEX, RIGHT_FOOT_INDEX = 31, 32

IMG_W, IMG_H = 400, 1000


def _synthetic_landmarks() -> list[Landmark]:
    """A simple, internally-consistent standing pose: head at the top,
    shoulders at 20%, hips at 50%, ankles at 95% of image height."""
    lm = [Landmark(x=0.5, y=0.5, z=0.0, visibility=1.0) for _ in range(33)]
    lm[NOSE] = Landmark(x=0.5, y=0.08, z=0.0, visibility=1.0)
    lm[MOUTH_LEFT] = Landmark(x=0.48, y=0.12, z=0.0, visibility=1.0)
    lm[MOUTH_RIGHT] = Landmark(x=0.52, y=0.12, z=0.0, visibility=1.0)
    lm[LEFT_SHOULDER] = Landmark(x=0.31, y=0.20, z=0.0, visibility=1.0)
    lm[RIGHT_SHOULDER] = Landmark(x=0.69, y=0.20, z=0.0, visibility=1.0)
    lm[LEFT_ELBOW] = Landmark(x=0.30, y=0.35, z=0.0, visibility=1.0)
    lm[RIGHT_ELBOW] = Landmark(x=0.70, y=0.35, z=0.0, visibility=1.0)
    lm[LEFT_WRIST] = Landmark(x=0.28, y=0.48, z=0.0, visibility=1.0)
    lm[RIGHT_WRIST] = Landmark(x=0.72, y=0.48, z=0.0, visibility=1.0)
    lm[LEFT_HIP] = Landmark(x=0.42, y=0.50, z=0.0, visibility=1.0)
    lm[RIGHT_HIP] = Landmark(x=0.58, y=0.50, z=0.0, visibility=1.0)
    lm[LEFT_ANKLE] = Landmark(x=0.45, y=0.93, z=0.0, visibility=1.0)
    lm[RIGHT_ANKLE] = Landmark(x=0.55, y=0.93, z=0.0, visibility=1.0)
    for i in (LEFT_HEEL, RIGHT_HEEL, LEFT_FOOT_INDEX, RIGHT_FOOT_INDEX):
        lm[i] = Landmark(x=0.5, y=0.95, z=0.0, visibility=1.0)
    return lm


def _synthetic_mask(width_px: int) -> np.ndarray:
    """A head/neck zone (narrower -- half `width_px`) from 5% to the
    shoulder line (20% of image height, matching _synthetic_landmarks),
    plus a constant-`width_px` torso+legs zone below that down to 95%.
    A single constant-width rectangle for the whole body would give the
    neck the same width as the torso, which no real body has -- this two-
    zone shape is the minimum needed for the neck measurement to land in
    a plausible range while chest/waist/hip (all scanned below the
    shoulder line) are unaffected.
    """
    mask = np.zeros((IMG_H, IMG_W), dtype=np.uint8)
    shoulder_row = int(IMG_H * 0.20)
    x0, x1 = (IMG_W - width_px) // 2, (IMG_W + width_px) // 2
    neck_width_px = width_px // 2
    nx0, nx1 = (IMG_W - neck_width_px) // 2, (IMG_W + neck_width_px) // 2
    mask[int(IMG_H * 0.05):shoulder_row, nx0:nx1] = 255
    mask[shoulder_row:int(IMG_H * 0.95), x0:x1] = 255
    return mask


def _accepted_frames(width_px: int, count: int = 25) -> list[tuple]:
    landmarks = _synthetic_landmarks()
    mask = _synthetic_mask(width_px)
    return [(landmarks, mask, IMG_W, IMG_H) for _ in range(count)]


def test_load_config_has_the_expected_top_level_keys():
    config = load_config()

    assert "frames_per_view" in config
    assert "plausible_ranges_cm" in config
    assert "correction_factors" in config


def test_pipeline_output_is_a_superset_of_the_legacy_schema():
    config = load_config()
    front = _accepted_frames(width_px=200)  # front view: wide (width)
    side = _accepted_frames(width_px=120)    # side view: narrower (depth)

    result = run_measurement_pipeline(front, side, height_cm=175, config=config)

    assert {"chest_cm", "waist_cm", "hip_cm"} <= result.keys()
    for key in ("chest_cm", "waist_cm", "hip_cm"):
        assert isinstance(result[key], float)


def test_per_frame_measurements_returns_none_when_a_level_scan_fails():
    """Review-focus finding: a missing per-level mask run was silently
    turned into a fabricated 0cm width (`width_px or 0`), the exact
    "silently averaged over garbage" pattern the plan's own Review Focus
    section warns against -- validation sometimes caught the resulting
    out-of-range value, but not always. A frame where a level's scan
    genuinely fails must be excluded entirely, not faked."""
    from backend.sizing.pipeline import _per_frame_measurements

    config = load_config()
    landmarks = _synthetic_landmarks()
    # Mask stops well above the hip search range (hip_y=500px) -- hip's
    # width scan must fail to find any run.
    mask = np.zeros((IMG_H, IMG_W), dtype=np.uint8)
    mask[int(IMG_H * 0.05):int(IMG_H * 0.45), 100:300] = 255

    result = _per_frame_measurements(landmarks, mask, IMG_W, IMG_H, height_cm=175, config=config)

    assert result is None


def test_pipeline_requests_a_retake_when_every_frame_fails_a_level_scan():
    config = load_config()
    landmarks = _synthetic_landmarks()
    bad_mask = np.zeros((IMG_H, IMG_W), dtype=np.uint8)
    bad_mask[int(IMG_H * 0.05):int(IMG_H * 0.45), 100:300] = 255
    front = [(landmarks, bad_mask, IMG_W, IMG_H) for _ in range(25)]
    side = _accepted_frames(width_px=120)

    result = run_measurement_pipeline(front, side, height_cm=175, config=config)

    assert result.get("state") == "retake"
    assert result.get("view") == "front"


def test_pipeline_requests_a_retake_when_too_few_frames_survive_outlier_removal():
    config = load_config()
    landmarks = _synthetic_landmarks()
    mask = _synthetic_mask(200)
    # Only 5 near-identical frames, far fewer than min_valid_frames (20) --
    # this view can never produce a trustworthy aggregate.
    front = [(landmarks, mask, IMG_W, IMG_H) for _ in range(5)]
    side = _accepted_frames(width_px=120)

    result = run_measurement_pipeline(front, side, height_cm=175, config=config)

    assert result.get("state") == "retake"
    assert result.get("view") == "front"
