import logging
from dataclasses import dataclass
from pathlib import Path

import cv2
import mediapipe as mp
import numpy as np
from mediapipe.tasks.python import BaseOptions, vision

logger = logging.getLogger(__name__)

MODEL_PATH = Path(__file__).resolve().parents[2] / "ml" / "models" / "pose_landmarker_lite.task"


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
)
_landmarker = vision.PoseLandmarker.create_from_options(_options)


def get_landmarks(frame: np.ndarray) -> list[Landmark]:
    """Detect a single person's 33 pose landmarks in a BGR frame.

    Returns an empty list if no person is detected.
    """
    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb_frame)

    result = _landmarker.detect(mp_image)

    if not result.pose_landmarks:
        logger.info("No person detected in frame")
        return []

    return [
        Landmark(x=lm.x, y=lm.y, z=lm.z, visibility=lm.visibility or 0.0)
        for lm in result.pose_landmarks[0]
    ]
