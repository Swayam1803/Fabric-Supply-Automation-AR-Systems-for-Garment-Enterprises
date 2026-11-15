"""LEGACY single-photo estimate -- superseded by backend/sizing/pipeline.py's
dual-view pipeline, kept unmodified so the existing /recommend-size-from-image
endpoint and its tests keep working exactly as before.

Convert raw pose landmarks into approximate real-world cm body measurements.

No depth sensor or reference object is available (project constraint: single
webcam, no extra hardware), so the only free calibration option is a
user-entered height in cm. This is an explicit approximation, not a tape
measurement -- see docs/phase-logs/phase5-plan.md for the documented error
sources (nose-to-ankle undercounts true height; the width-to-circumference
constant is a generic anthropometric ratio, not fitted to the individual).
"""

import math

from backend.pose.estimator import Landmark
from backend.reconstruction_3d.skeleton import LEFT_HIP, LEFT_SHOULDER, RIGHT_HIP, RIGHT_SHOULDER

NOSE = 0
LEFT_ANKLE, RIGHT_ANKLE = 27, 28

# Generic front-width-to-circumference ratio (torso is roughly elliptical in
# cross-section) -- a widely-cited rough anthropometric constant, not fitted
# to any individual. # ponytail: single flat constant, replace with a
# per-body-type or depth-informed model if real tape-measurement ground
# truth ever becomes available to validate against.
CIRCUMFERENCE_FACTOR = 2.5


def estimate_measurements_cm(landmarks: list[Landmark], image_width_px: int, image_height_px: int, height_cm: float) -> dict:
    """Returns {"chest_cm", "waist_cm", "hip_cm"} estimated from landmarks + a height reference.

    Raises ValueError if key landmarks are missing (empty landmarks list) or
    height_cm isn't positive.
    """
    if not landmarks:
        raise ValueError("no landmarks to estimate measurements from")
    if height_cm <= 0:
        raise ValueError("height_cm must be positive")

    def px(lm: Landmark) -> tuple[float, float]:
        return lm.x * image_width_px, lm.y * image_height_px

    def dist(a: Landmark, b: Landmark) -> float:
        ax, ay = px(a)
        bx, by = px(b)
        return math.hypot(ax - bx, ay - by)

    ankle_mid = Landmark(
        x=(landmarks[LEFT_ANKLE].x + landmarks[RIGHT_ANKLE].x) / 2,
        y=(landmarks[LEFT_ANKLE].y + landmarks[RIGHT_ANKLE].y) / 2,
        z=0,
        visibility=1,
    )
    pixel_height = dist(landmarks[NOSE], ankle_mid)
    if pixel_height <= 0:
        raise ValueError("could not estimate a pixel height from these landmarks")
    cm_per_px = height_cm / pixel_height

    shoulder_width_cm = dist(landmarks[LEFT_SHOULDER], landmarks[RIGHT_SHOULDER]) * cm_per_px
    hip_width_cm = dist(landmarks[LEFT_HIP], landmarks[RIGHT_HIP]) * cm_per_px
    waist_width_cm = (shoulder_width_cm + hip_width_cm) / 2  # no waist landmark exists -- midpoint heuristic

    return {
        "chest_cm": shoulder_width_cm * CIRCUMFERENCE_FACTOR,
        "waist_cm": waist_width_cm * CIRCUMFERENCE_FACTOR,
        "hip_cm": hip_width_cm * CIRCUMFERENCE_FACTOR,
    }
