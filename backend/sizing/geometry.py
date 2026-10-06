"""Body-measurement geometry: torso-length-ratio "levels" (neck/chest/
waist/hip rows), mask row-scanning for width/depth at each level, and
Ramanujan's ellipse-circumference approximation for converting a
width+depth pair into a circumference.
"""
import math

from backend.pose.estimator import Landmark
from backend.reconstruction_3d.skeleton import LEFT_HIP, LEFT_SHOULDER, RIGHT_HIP, RIGHT_SHOULDER
from backend.sizing.mask_utils import row_run_through_x

MOUTH_LEFT, MOUTH_RIGHT = 9, 10


def level_search_rows_px(landmarks: list[Landmark], image_height_px: int, level_ratios: dict) -> dict[str, tuple[float, float]]:
    """Returns a (start_row, end_row) pixel-row search range for each of
    neck/chest/waist/hip, as fractions of torso length (mid-shoulder-y to
    mid-hip-y) per `level_ratios`. The caller scans within each range for
    the widest (chest/hip) or narrowest (waist) row; neck's range is a
    single row repeated as both ends.
    """
    shoulder_y = (landmarks[LEFT_SHOULDER].y + landmarks[RIGHT_SHOULDER].y) / 2 * image_height_px
    hip_y = (landmarks[LEFT_HIP].y + landmarks[RIGHT_HIP].y) / 2 * image_height_px
    mouth_y = (landmarks[MOUTH_LEFT].y + landmarks[MOUTH_RIGHT].y) / 2 * image_height_px
    torso = hip_y - shoulder_y

    neck_row = shoulder_y - (shoulder_y - mouth_y) * level_ratios["neck_mouth_fraction"]
    chest_row = shoulder_y + torso * level_ratios["chest_fraction"]
    chest_band = torso * level_ratios["chest_search_band"]

    return {
        "neck_search": (neck_row, neck_row),
        "chest_search": (chest_row - chest_band, chest_row + chest_band),
        "waist_search": (
            shoulder_y + torso * level_ratios["waist_min_fraction"],
            shoulder_y + torso * level_ratios["waist_max_fraction"],
        ),
        "hip_search": (
            hip_y + torso * level_ratios["hip_min_fraction"],
            hip_y + torso * level_ratios["hip_max_fraction"],
        ),
    }


def torso_center_x_px(landmarks: list[Landmark], image_width_px: int) -> int:
    return int((landmarks[LEFT_HIP].x + landmarks[RIGHT_HIP].x) / 2 * image_width_px)


def scan_width_px(mask, row_range: tuple[float, float], center_x: int, widest: bool) -> int | None:
    """Scans every integer row in `row_range` (inclusive), and returns the
    widest (widest=True) or narrowest (widest=False) contiguous run through
    `center_x` found across those rows. Returns None if no row in range has
    a valid run through `center_x`.
    """
    best = None
    for row in range(int(row_range[0]), int(row_range[1]) + 1):
        run = row_run_through_x(mask, row, center_x)
        if run is None:
            continue
        width = run[1] - run[0] + 1  # inclusive pixel range -- run=(40,159) spans 120px, not 119
        if best is None or (widest and width > best) or (not widest and width < best):
            best = width
    return best


def ramanujan_circumference(a: float, b: float) -> float:
    """Ramanujan's approximation for an ellipse's circumference, given
    semi-major/minor axes `a`, `b` (same units as the result).
    """
    return math.pi * (3 * (a + b) - math.sqrt((3 * a + b) * (a + 3 * b)))
