from pathlib import Path

import cv2
import numpy as np

from backend.pose.estimator import Landmark
from backend.tryon.overlay import warp_garment

GARMENT_PATH = Path(__file__).resolve().parents[3] / "tests" / "fixtures" / "garment_shirt.png"


def _make_landmarks(visibility: float = 1.0) -> list[Landmark]:
    base = {i: (0.5, 0.5, 0.0) for i in range(33)}
    base[11] = (0.35, 0.2, 0.0)  # left shoulder
    base[12] = (0.65, 0.2, 0.0)  # right shoulder
    base[23] = (0.4, 0.7, 0.0)   # left hip
    base[24] = (0.6, 0.7, 0.0)   # right hip
    return [
        Landmark(x=base[i][0], y=base[i][1], z=base[i][2], visibility=visibility)
        for i in range(33)
    ]


def _blank_frame() -> np.ndarray:
    return np.zeros((480, 640, 3), dtype=np.uint8)


def test_warps_garment_onto_visible_torso():
    garment = cv2.imread(str(GARMENT_PATH), cv2.IMREAD_UNCHANGED)
    frame = _blank_frame()

    output = warp_garment(frame, _make_landmarks(), garment)

    assert output.shape == frame.shape
    # Torso region (between the shoulder/hip landmarks) should now be non-black.
    torso_pixel = output[280, 320]
    assert torso_pixel.any()
    # Far corner, well outside the garment, should be untouched.
    assert output[5, 5].tolist() == [0, 0, 0]


def test_low_visibility_landmarks_returns_frame_unchanged():
    garment = cv2.imread(str(GARMENT_PATH), cv2.IMREAD_UNCHANGED)
    frame = _blank_frame()

    output = warp_garment(frame, _make_landmarks(visibility=0.1), garment)

    assert np.array_equal(output, frame)


def test_empty_landmarks_returns_frame_unchanged():
    garment = cv2.imread(str(GARMENT_PATH), cv2.IMREAD_UNCHANGED)
    frame = _blank_frame()

    output = warp_garment(frame, [], garment)

    assert np.array_equal(output, frame)
