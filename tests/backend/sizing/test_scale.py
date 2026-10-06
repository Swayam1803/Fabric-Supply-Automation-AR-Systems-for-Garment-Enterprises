import numpy as np
import pytest

from backend.pose.estimator import Landmark
from backend.sizing.scale import compute_cm_per_px

LEFT_HEEL, RIGHT_HEEL, LEFT_FOOT_INDEX, RIGHT_FOOT_INDEX = 29, 30, 31, 32


def _landmarks_with_feet_at(y_fraction: float) -> list[Landmark]:
    landmarks = [Landmark(x=0.5, y=0.5, z=0.0, visibility=1.0) for _ in range(33)]
    for i in (LEFT_HEEL, RIGHT_HEEL, LEFT_FOOT_INDEX, RIGHT_FOOT_INDEX):
        landmarks[i] = Landmark(x=0.5, y=y_fraction, z=0.0, visibility=1.0)
    return landmarks


def test_cm_per_px_uses_mask_bottom_when_feet_land_above_it():
    mask = np.zeros((400, 200), dtype=np.uint8)
    mask[20:400, :] = 255  # top_px=20, bottom_px=399
    landmarks = _landmarks_with_feet_at(0.5)  # foot y=200px, well above mask bottom

    cm_per_px = compute_cm_per_px(mask, landmarks, image_height_px=400, height_cm=180)

    assert cm_per_px == pytest.approx(180 / (399 - 20))


def test_cm_per_px_uses_foot_landmarks_when_they_extend_below_the_mask():
    mask = np.zeros((400, 200), dtype=np.uint8)
    mask[20:300, :] = 255  # top_px=20, mask bottom_px=299
    landmarks = _landmarks_with_feet_at(0.95)  # foot y=380px, below the mask

    cm_per_px = compute_cm_per_px(mask, landmarks, image_height_px=400, height_cm=180)

    assert cm_per_px == pytest.approx(180 / (380 - 20))


def test_cm_per_px_raises_for_an_empty_mask():
    mask = np.zeros((400, 200), dtype=np.uint8)
    landmarks = _landmarks_with_feet_at(0.95)

    with pytest.raises(ValueError):
        compute_cm_per_px(mask, landmarks, image_height_px=400, height_cm=180)
