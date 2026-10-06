"""Converts a view's segmentation mask + landmarks into a pixel-to-cm scale,
using the user-entered height as the only available calibration reference
(no depth sensor / reference object under this project's "no extra
hardware" constraint).
"""
from backend.pose.estimator import Landmark
from backend.sizing.mask_utils import vertical_extent

LEFT_HEEL, RIGHT_HEEL = 29, 30
LEFT_FOOT_INDEX, RIGHT_FOOT_INDEX = 31, 32


def compute_cm_per_px(mask, landmarks: list[Landmark], image_height_px: int, height_cm: float) -> float:
    """`top_px` is the topmost mask row (top of head -- not the nose
    landmark, which sits well below the crown). `bottom_px` is the lower of
    the mask's own bottom row and the heel/foot-index landmark rows, since a
    tight segmentation mask sometimes crops just above the feet.

    Raises ValueError if the mask has no foreground or the resulting pixel
    height isn't positive.
    """
    extent = vertical_extent(mask)
    if extent is None:
        raise ValueError("segmentation mask has no foreground pixels")
    top_px, mask_bottom_px = extent

    foot_fractions = [
        landmarks[LEFT_HEEL].y, landmarks[RIGHT_HEEL].y,
        landmarks[LEFT_FOOT_INDEX].y, landmarks[RIGHT_FOOT_INDEX].y,
    ]
    landmark_bottom_px = max(foot_fractions) * image_height_px
    bottom_px = max(mask_bottom_px, landmark_bottom_px)

    pixel_height = bottom_px - top_px
    if pixel_height <= 0:
        raise ValueError("computed a non-positive pixel height")
    return height_cm / pixel_height
