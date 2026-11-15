import logging
from dataclasses import dataclass
from pathlib import Path

import cv2
import mediapipe as mp
import numpy as np
from mediapipe.tasks.python import BaseOptions, vision

logger = logging.getLogger(__name__)

MODEL_PATH = Path(__file__).resolve().parents[2] / "ml" / "models" / "pose_landmarker_lite.task"
HEAVY_MODEL_PATH = Path(__file__).resolve().parents[2] / "ml" / "models" / "pose_landmarker_heavy.task"


@dataclass
class Landmark:
    x: float
    y: float
    z: float
    visibility: float


_options = vision.PoseLandmarkerOptions(
    base_options=BaseOptions(model_asset_path=str(MODEL_PATH)),
    running_mode=vision.RunningMode.IMAGE,
    num_poses=1,
    output_segmentation_masks=True,
)
_landmarker = vision.PoseLandmarker.create_from_options(_options)


def get_landmarks(frame: np.ndarray) -> list[Landmark]:
    """Detect a single person's 33 pose landmarks in a BGR frame.

    Returns an empty list if no person is detected.
    """
    return _detect(frame)[0]


def get_body_mask(frame: np.ndarray) -> np.ndarray | None:
    """Per-pixel full-body segmentation mask (float32, 0..1, frame-sized).

    Same PoseLandmarker call as get_landmarks (output_segmentation_masks=True
    costs little extra over plain landmark detection) -- used by
    backend/tryon/ai_tryon.py to build a precise torso mask instead of a
    straight-edged polygon. Returns None if no person is detected.
    """
    _, mask = _detect(frame)
    return mask


def _detect(frame: np.ndarray, landmarker=None) -> tuple[list[Landmark], np.ndarray | None]:
    landmarker = landmarker or _landmarker
    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb_frame)

    result = landmarker.detect(mp_image)

    if not result.pose_landmarks:
        logger.info("No person detected in frame")
        return [], None

    landmarks = [
        Landmark(x=lm.x, y=lm.y, z=lm.z, visibility=lm.visibility or 0.0)
        for lm in result.pose_landmarks[0]
    ]
    mask = result.segmentation_masks[0].numpy_view() if result.segmentation_masks else None
    return landmarks, mask


_heavy_landmarker = None


def _get_heavy_landmarker():
    global _heavy_landmarker
    if _heavy_landmarker is None:
        heavy_options = vision.PoseLandmarkerOptions(
            base_options=BaseOptions(model_asset_path=str(HEAVY_MODEL_PATH)),
            running_mode=vision.RunningMode.IMAGE,
            num_poses=1,
            output_segmentation_masks=True,
        )
        _heavy_landmarker = vision.PoseLandmarker.create_from_options(heavy_options)
    return _heavy_landmarker


def get_landmarks_heavy(frame: np.ndarray) -> list[Landmark]:
    """Same as get_landmarks(), but using the heavy model for the higher
    accuracy the measurement pipeline needs -- isolated from the lite model
    AR try-on depends on, so this never slows down or changes that path.
    """
    return _detect(frame, landmarker=_get_heavy_landmarker())[0]


def get_body_mask_heavy(frame: np.ndarray) -> np.ndarray | None:
    """Heavy-model counterpart to get_body_mask() -- see get_landmarks_heavy()."""
    return _detect(frame, landmarker=_get_heavy_landmarker())[1]
