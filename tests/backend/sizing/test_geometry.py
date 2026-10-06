import math

import numpy as np
import pytest

from backend.pose.estimator import Landmark
from backend.sizing.geometry import (
    level_search_rows_px,
    ramanujan_circumference,
    scan_width_px,
    torso_center_x_px,
)

MOUTH_LEFT, MOUTH_RIGHT = 9, 10
LEFT_SHOULDER, RIGHT_SHOULDER = 11, 12
LEFT_HIP, RIGHT_HIP = 23, 24

LEVEL_RATIOS = {
    "neck_mouth_fraction": 0.35,
    "chest_fraction": 0.25,
    "chest_search_band": 0.05,
    "waist_min_fraction": 0.45,
    "waist_max_fraction": 0.85,
    "hip_min_fraction": -0.05,
    "hip_max_fraction": 0.20,
}


def _standing_landmarks() -> list[Landmark]:
    landmarks = [Landmark(x=0.5, y=0.5, z=0.0, visibility=1.0) for _ in range(33)]
    landmarks[MOUTH_LEFT] = Landmark(x=0.48, y=0.20, z=0.0, visibility=1.0)
    landmarks[MOUTH_RIGHT] = Landmark(x=0.52, y=0.20, z=0.0, visibility=1.0)
    landmarks[LEFT_SHOULDER] = Landmark(x=0.35, y=0.25, z=0.0, visibility=1.0)
    landmarks[RIGHT_SHOULDER] = Landmark(x=0.65, y=0.25, z=0.0, visibility=1.0)
    landmarks[LEFT_HIP] = Landmark(x=0.40, y=0.55, z=0.0, visibility=1.0)
    landmarks[RIGHT_HIP] = Landmark(x=0.60, y=0.55, z=0.0, visibility=1.0)
    return landmarks


def test_level_search_rows_px_orders_neck_above_chest_above_waist_above_hip():
    rows = level_search_rows_px(_standing_landmarks(), image_height_px=1000, level_ratios=LEVEL_RATIOS)

    assert set(rows) == {"neck_search", "chest_search", "waist_search", "hip_search"}
    neck_row = sum(rows["neck_search"]) / 2
    chest_row = sum(rows["chest_search"]) / 2
    waist_row = sum(rows["waist_search"]) / 2
    hip_row = sum(rows["hip_search"]) / 2
    assert neck_row < chest_row < waist_row < hip_row


def test_torso_center_x_px_is_the_hip_midpoint():
    center = torso_center_x_px(_standing_landmarks(), image_width_px=1000)

    assert center == 500  # (0.40 + 0.60) / 2 * 1000


def test_scan_width_px_finds_the_widest_row_in_range():
    # Three well-separated, 9-row-thick zones -- thick enough that each
    # zone's center row's +/-2 smoothing band (see row_run_through_x) stays
    # entirely inside that zone, instead of blending across zone boundaries.
    mask = np.zeros((200, 200), dtype=np.uint8)
    mask[46:55, 60:90] = 255    # rows ~46-54, width 30
    mask[66:75, 40:160] = 255   # rows ~66-74, width 120 (widest)
    mask[86:95, 70:100] = 255   # rows ~86-94, width 30

    width = scan_width_px(mask, row_range=(50, 90), center_x=80, widest=True)

    assert width == 120


def test_scan_width_px_finds_the_narrowest_row_in_range():
    mask = np.zeros((200, 200), dtype=np.uint8)
    mask[46:55, 40:160] = 255   # rows ~46-54, width 120
    mask[66:75, 70:100] = 255   # rows ~66-74, width 30 (narrowest)
    mask[86:95, 60:140] = 255   # rows ~86-94, width 80

    width = scan_width_px(mask, row_range=(50, 90), center_x=85, widest=False)

    assert width == 30


def test_scan_width_px_returns_none_when_no_row_has_a_valid_run():
    mask = np.zeros((200, 200), dtype=np.uint8)

    assert scan_width_px(mask, row_range=(50, 52), center_x=90, widest=True) is None


def test_ramanujan_circumference_matches_a_circle():
    radius = 10.0

    circumference = ramanujan_circumference(radius, radius)

    assert circumference == pytest.approx(2 * math.pi * radius, rel=1e-9)


def test_ramanujan_circumference_matches_a_known_ellipse_approximation():
    a, b = 12.0, 8.0

    circumference = ramanujan_circumference(a, b)

    expected = math.pi * (3 * (a + b) - math.sqrt((3 * a + b) * (a + 3 * b)))
    assert circumference == pytest.approx(expected, rel=1e-9)


from backend.sizing.geometry import arm_lengths_cm, inseam_cm, shoulder_width_cm, torso_length_cm

LEFT_ELBOW, RIGHT_ELBOW = 13, 14
LEFT_WRIST, RIGHT_WRIST = 15, 16
LEFT_ANKLE, RIGHT_ANKLE = 27, 28


def _landmarks_for_lengths() -> list[Landmark]:
    landmarks = [Landmark(x=0.5, y=0.5, z=0.0, visibility=1.0) for _ in range(33)]
    landmarks[LEFT_SHOULDER] = Landmark(x=0.4, y=0.2, z=0.0, visibility=1.0)
    landmarks[RIGHT_SHOULDER] = Landmark(x=0.6, y=0.2, z=0.0, visibility=1.0)
    landmarks[LEFT_ELBOW] = Landmark(x=0.3, y=0.4, z=0.0, visibility=1.0)
    landmarks[RIGHT_ELBOW] = Landmark(x=0.7, y=0.4, z=0.0, visibility=1.0)
    landmarks[LEFT_WRIST] = Landmark(x=0.3, y=0.6, z=0.0, visibility=1.0)
    landmarks[RIGHT_WRIST] = Landmark(x=0.7, y=0.6, z=0.0, visibility=1.0)
    landmarks[LEFT_HIP] = Landmark(x=0.45, y=0.5, z=0.0, visibility=1.0)
    landmarks[RIGHT_HIP] = Landmark(x=0.55, y=0.5, z=0.0, visibility=1.0)
    landmarks[LEFT_ANKLE] = Landmark(x=0.45, y=0.9, z=0.0, visibility=1.0)
    landmarks[RIGHT_ANKLE] = Landmark(x=0.55, y=0.9, z=0.0, visibility=1.0)
    return landmarks


def test_shoulder_width_cm_applies_the_correction_factor():
    landmarks = _landmarks_for_lengths()
    # shoulder px distance = 0.2 * 1000 = 200px, cm_per_px=0.5 -> 100cm raw

    width = shoulder_width_cm(landmarks, image_width_px=1000, image_height_px=1000, cm_per_px=0.5, shoulder_factor=1.12)

    assert width == pytest.approx(100 * 1.12)


def test_arm_lengths_cm_returns_left_and_right_separately():
    landmarks = _landmarks_for_lengths()

    left_cm, right_cm = arm_lengths_cm(landmarks, image_width_px=1000, image_height_px=1000, cm_per_px=1.0)

    assert left_cm == pytest.approx(right_cm)  # symmetric synthetic pose
    assert left_cm > 0


def test_torso_length_cm_is_shoulder_to_hip_distance():
    landmarks = _landmarks_for_lengths()
    # mid-shoulder y=0.2, mid-hip y=0.5 -> 0.3 * 1000px = 300px

    length = torso_length_cm(landmarks, image_height_px=1000, cm_per_px=0.5)

    assert length == pytest.approx(300 * 0.5)


def test_inseam_cm_applies_the_correction_factor():
    landmarks = _landmarks_for_lengths()
    # mid-hip y=0.5, mid-ankle y=0.9 -> 0.4 * 1000px = 400px

    length = inseam_cm(landmarks, image_height_px=1000, cm_per_px=0.5, inseam_factor=0.95)

    assert length == pytest.approx(400 * 0.5 * 0.95)
