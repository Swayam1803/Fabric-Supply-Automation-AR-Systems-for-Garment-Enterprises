import logging

import cv2
import numpy as np

from backend.pose.estimator import Landmark
from backend.reconstruction_3d.skeleton import LEFT_HIP, LEFT_SHOULDER, RIGHT_HIP, RIGHT_SHOULDER

logger = logging.getLogger(__name__)

VISIBILITY_THRESHOLD = 0.5

# Anchor points (pixels) for `tests/fixtures/garment_shirt.png` — where its
# shoulders/hip-mid fall in the source image. A real garment catalog would
# store these per-asset; out of scope for a single demo garment (Phase 3a).
GARMENT_ANCHORS = np.float32([
    (100, 90),   # left shoulder
    (300, 90),   # right shoulder
    (200, 430),  # hip midpoint
])


def warp_garment(
    frame: np.ndarray, landmarks: list[Landmark], garment_png: np.ndarray, anchors: np.ndarray = GARMENT_ANCHORS
) -> np.ndarray:
    """Warp a BGRA garment image onto the torso landmarks and alpha-composite it onto `frame`.

    `anchors` are the (left shoulder, right shoulder, hip midpoint) pixel
    positions within `garment_png` itself -- defaults to GARMENT_ANCHORS
    (tests/fixtures/garment_shirt.png's layout) for existing callers, but
    each real garment photo needs its own, since photos differ in framing.

    Returns `frame` unmodified if the torso landmarks aren't detected/visible.
    """
    if not torso_visible(landmarks):
        return frame

    h, w = frame.shape[:2]
    dst_points = np.float32([
        (landmarks[LEFT_SHOULDER].x * w, landmarks[LEFT_SHOULDER].y * h),
        (landmarks[RIGHT_SHOULDER].x * w, landmarks[RIGHT_SHOULDER].y * h),
        _hip_mid_px(landmarks, w, h),
    ])

    matrix = cv2.getAffineTransform(anchors, dst_points)
    warped = cv2.warpAffine(garment_png, matrix, (w, h))

    alpha = (warped[:, :, 3:4].astype(np.float32)) / 255.0
    garment_bgr = warped[:, :, :3].astype(np.float32)
    frame_f = frame.astype(np.float32)
    composited = garment_bgr * alpha + frame_f * (1 - alpha)
    return composited.astype(np.uint8)


def torso_visible(landmarks: list[Landmark]) -> bool:
    if not landmarks:
        return False
    indices = (LEFT_SHOULDER, RIGHT_SHOULDER, LEFT_HIP, RIGHT_HIP)
    return all(landmarks[i].visibility >= VISIBILITY_THRESHOLD for i in indices)


def _hip_mid_px(landmarks: list[Landmark], w: int, h: int) -> tuple[float, float]:
    left, right = landmarks[LEFT_HIP], landmarks[RIGHT_HIP]
    return ((left.x + right.x) / 2 * w, (left.y + right.y) / 2 * h)
