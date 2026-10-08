from pathlib import Path

import cv2
import numpy as np

from backend.pose.estimator import Landmark, get_landmarks
from backend.tryon.ai_tryon import _load_garment_rgb, _torso_mask

GARMENT_PATH = Path(__file__).resolve().parents[3] / "backend" / "tryon" / "assets" / "classic_tee.png"
PERSON_PATH = Path(__file__).resolve().parents[3] / "tests" / "fixtures" / "sample_person.jpg"


def test_torso_mask_covers_the_torso_region_not_the_whole_frame():
    frame = cv2.imread(str(PERSON_PATH))
    landmarks = get_landmarks(frame)

    mask = _torso_mask(frame, landmarks)

    mask_arr = np.array(mask)
    assert mask_arr.shape == frame.shape[:2]
    assert mask_arr.sum() > 0  # something was masked
    assert mask_arr[0, 0] == 0  # far corner (background) should not be
    assert mask_arr.sum() < mask_arr.size * 255  # not the entire frame


def test_torso_mask_reaches_above_the_shoulder_line_toward_the_neck():
    """Regression test for a user-reported bug: the mask's top edge used to
    be a small fixed margin above the shoulder line, which undershot real
    collars -- CatVTON only regenerates pixels the mask covers, so anything
    above that line (a popped collar) stayed as the original garment. The
    fix anchors the top edge partway toward the nose landmark instead.
    """
    frame = np.full((480, 640, 3), (200, 200, 200), dtype=np.uint8)  # plain frame -> get_body_mask finds no person, falls back to full-frame silhouette
    base = {i: (0.5, 0.5, 0.0) for i in range(33)}
    base[0] = (0.5, 0.05, 0.0)  # nose, well above the shoulders
    base[11] = (0.35, 0.35, 0.0)  # left shoulder
    base[12] = (0.65, 0.35, 0.0)  # right shoulder
    base[23] = (0.4, 0.62, 0.0)  # left hip
    base[24] = (0.6, 0.62, 0.0)  # right hip
    landmarks = [Landmark(x=base[i][0], y=base[i][1], z=base[i][2], visibility=1.0) for i in range(33)]

    mask = _torso_mask(frame, landmarks)
    mask_arr = np.array(mask)

    # With these proportions (verified by hand against the formula):
    # old fixed-margin top edge ~row 139, new nose-anchored top edge ~row
    # 118, bottom edge ~row 326. Row 128 sits between the old and new top
    # edges -- covered by the fix, not by the old margin-only logic.
    assert mask_arr[250, 320] == 255  # torso center still covered
    assert mask_arr[128, 320] == 255  # new logic reaches this high; old margin-only logic would not have
    assert mask_arr[0, 320] == 0  # doesn't cover all the way to the top of the frame


def test_torso_mask_covers_upper_arms_for_a_half_sleeve():
    """Regression test for a user-reported bug: a half-sleeve garment
    rendered as if it were sleeveless -- the generated result only covered
    the original (sleeveless) shirt's area, not extending onto the arms.
    Root cause: the torso band is intersected with the real body silhouette,
    and in a normal arms-at-sides pose that intersection narrows back down
    to roughly the torso's own width well before reaching the elbow (the old
    code had no region reaching down the arm to compensate -- confirmed by
    inspecting the actual mask's per-row x-extent, not assumed). Fix draws a
    thick line from each shoulder partway toward the matching elbow before
    the silhouette AND.
    """
    h, w = 640, 480
    frame = np.full((h, w, 3), (200, 200, 200), dtype=np.uint8)  # plain -> silhouette falls back to full-frame
    base = {i: (0.5, 0.5, 0.0) for i in range(33)}
    base[0] = (0.5, 0.12, 0.0)  # nose
    base[11] = (0.38, 0.30, 0.0)  # left shoulder
    base[12] = (0.62, 0.30, 0.0)  # right shoulder
    base[13] = (0.34, 0.50, 0.0)  # left elbow -- hanging close to the torso, like a normal standing pose
    base[14] = (0.66, 0.50, 0.0)  # right elbow
    base[23] = (0.42, 0.62, 0.0)  # left hip
    base[24] = (0.58, 0.62, 0.0)  # right hip
    landmarks = [Landmark(x=base[i][0], y=base[i][1], z=base[i][2], visibility=1.0) for i in range(33)]

    mask_arr = np.array(_torso_mask(frame, landmarks))

    mid_arm_y = int((0.30 + 0.50) / 2 * h)  # halfway between shoulder and elbow height
    left_elbow_x = int(0.34 * w)
    assert mask_arr[mid_arm_y, left_elbow_x] == 255


def test_load_garment_rgb_flattens_transparency_onto_white():
    garment = _load_garment_rgb(GARMENT_PATH)

    assert garment.mode == "RGB"
    corner_pixel = garment.getpixel((0, 0))
    assert corner_pixel == (255, 255, 255)  # transparent background composited to white
