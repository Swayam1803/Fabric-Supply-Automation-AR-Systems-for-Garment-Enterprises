"""AI-based virtual try-on (CatVTON), an alternative to overlay.py's 2D warp.

Calls into an external, unmodified CatVTON checkout at ml/vendor/CatVTON/
(CC BY-NC-SA 4.0, https://github.com/Zheng-Chong/CatVTON -- not vendored
into this repo; see docs/phase-logs/phase7-plan.md addendum for why, and
README.md for the one-time `git clone` setup step). This module is this
project's own code, calling that external pipeline the same way it would
call any other installed dependency.

Much slower than overlay.py (~1-2 min/image even on a GPU vs. instant), but
produces genuine garment-conditioned generation instead of a flat 2D warp.
CPU-only machines will see multi-minute inference -- see phase7-plan.md's
feasibility investigation for measured numbers on both paths.
"""
import logging
import sys
from pathlib import Path

import cv2
import numpy as np
import torch
from PIL import Image

from backend.pose.estimator import get_body_mask, get_landmarks
from backend.reconstruction_3d.skeleton import LEFT_HIP, LEFT_SHOULDER, RIGHT_HIP, RIGHT_SHOULDER

logger = logging.getLogger(__name__)

VENDOR_DIR = Path(__file__).resolve().parents[2] / "ml" / "vendor" / "CatVTON"
BASE_CKPT = "runwayml/stable-diffusion-inpainting"
ATTN_CKPT = "zhengchong/CatVTON"
TARGET_WIDTH, TARGET_HEIGHT = 768, 1024

_pipeline = None


NOSE = 0  # MediaPipe's 33-point pose landmark index for the nose
LEFT_ELBOW, RIGHT_ELBOW = 13, 14

# How far down from the shoulder (toward the elbow) and how far out past the
# shoulder the sleeve zone reaches. `# ponytail:` heuristic, same class of
# guess as x_margin below -- upgrade path is real fit-photo measurements if
# this ever needs to be more precise than "plausibly covers a short sleeve".
# _SLEEVE_X_MARGIN_FRACTION must clearly exceed the torso band's own 0.35
# x_margin, or it's a no-op whenever arms hang close to the torso (elbow.x
# almost equal to shoulder.x) -- confirmed by inspecting the real mask this
# produced against a user-reported photo before this was widened.
_SLEEVE_LENGTH_FRACTION = 0.55
_SLEEVE_X_MARGIN_FRACTION = 0.9


def _torso_mask(frame: np.ndarray, landmarks, debug_dir: Path | None = None) -> Image.Image:
    """Builds a torso-plus-sleeves mask: MediaPipe's own per-pixel body
    silhouette (get_body_mask -- same PoseLandmarker model already used for
    landmarks, just with output_segmentation_masks=True) intersected with a
    shoulder-to-hip bounding band PLUS a short band down each upper arm, so
    the mask follows the body's real contour instead of a straight-edged
    polygon, while excluding legs/head/forearms. Used instead of CatVTON's
    own DensePose/SCHP-based AutoMasker (which needs Detectron2, a likely
    install wall on this stack; see phase7-plan.md). A first cut using only
    a landmark polygon (no silhouette) produced visibly poor results -- see
    phase7-plan.md's session log for the before/after.

    The band's top edge is anchored partway from the shoulder line up to the
    nose landmark, not a fixed fraction of shoulder width -- a fixed-margin
    top edge undershot real collars (a user-reported bug: the original
    shirt's collar/shoulder-seam remained visible above the replaced torso,
    since CatVTON only regenerates pixels the mask actually covers -- see
    phase7-plan.md's session log). Scaling off the nose keeps the collar
    covered regardless of a person's proportions or how high their collar
    sits, instead of guessing a margin in shoulder-widths.

    The wider sleeve zone (added after a user-reported bug: a half-sleeve
    garment rendered as if it were sleeveless) exists because the torso band
    alone isn't enough -- it's intersected with the real body silhouette,
    and in a normal standing pose (arms resting close to the torso) that
    intersection narrows back down to roughly the torso's own width well
    before reaching the elbow, confirmed by inspecting the actual mask's
    per-row x-extent against `tests/fixtures/sample_person.jpg` (145px wide
    at the shoulder line, only 74px by mid-torso -- the old code had no
    region at all reaching down the arm to compensate).

    A first attempt at fixing this drew a thick line from each shoulder
    toward the matching elbow -- but for a common relaxed pose (arms hanging
    close to the sides, elbow.x almost equal to shoulder.x) that line points
    nearly straight down and adds essentially no *horizontal* reach beyond
    what the torso rectangle's own margin already covered, confirmed by
    inspecting the actual band against a real user-reported photo (a plain
    rectangle, no visible sleeve extension at all). Fixed by widening the
    band directly with a margin well past the torso's own, for a zone from
    the shoulder line down to partway toward the elbow -- independent of
    which direction the arm happens to hang.
    """
    h, w = frame.shape[:2]
    ls, rs = landmarks[LEFT_SHOULDER], landmarks[RIGHT_SHOULDER]
    lh, rh = landmarks[LEFT_HIP], landmarks[RIGHT_HIP]
    le, re = landmarks[LEFT_ELBOW], landmarks[RIGHT_ELBOW]
    nose = landmarks[NOSE]
    shoulder_span = abs(rs.x - ls.x) * w
    shoulder_y = min(ls.y, rs.y) * h
    neck_y = shoulder_y - (shoulder_y - nose.y * h) * 0.35  # 35% of the way from shoulders to nose

    x_margin = shoulder_span * 0.35  # a bit past the shoulders for short-sleeve coverage
    y_margin = shoulder_span * 0.15
    x0 = int(min(ls.x, rs.x) * w - x_margin)
    x1 = int(max(ls.x, rs.x) * w + x_margin)
    y0 = int(min(shoulder_y - y_margin, neck_y))
    y1 = int(max(lh.y, rh.y) * h + y_margin)

    body_mask = get_body_mask(frame)
    silhouette = (body_mask > 0.5).astype(np.uint8) * 255 if body_mask is not None else np.full((h, w), 255, np.uint8)

    band = np.zeros((h, w), dtype=np.uint8)
    band[max(y0, 0):min(y1, h), max(x0, 0):min(x1, w)] = 255

    sleeve_x_margin = shoulder_span * _SLEEVE_X_MARGIN_FRACTION
    sleeve_x0 = int(min(ls.x, rs.x) * w - sleeve_x_margin)
    sleeve_x1 = int(max(ls.x, rs.x) * w + sleeve_x_margin)
    sleeve_y1 = int(max(
        shoulder_y + (le.y * h - shoulder_y) * _SLEEVE_LENGTH_FRACTION,
        shoulder_y + (re.y * h - shoulder_y) * _SLEEVE_LENGTH_FRACTION,
    ))
    band[max(y0, 0):min(max(sleeve_y1, y0), h), max(sleeve_x0, 0):min(sleeve_x1, w)] = 255

    mask = cv2.bitwise_and(silhouette, band)

    if debug_dir is not None:  # TEMPORARY -- investigating a half-sleeve mask bug
        debug_dir.mkdir(parents=True, exist_ok=True)
        Image.fromarray(silhouette.squeeze(), mode="L").save(debug_dir / "silhouette.png")
        Image.fromarray(band, mode="L").save(debug_dir / "band.png")
        landmark_overlay = frame.copy()
        for name, (lx, ly) in {
            "LS": (ls.x * w, ls.y * h), "RS": (rs.x * w, rs.y * h),
            "LE": (le.x * w, le.y * h), "RE": (re.x * w, re.y * h),
        }.items():
            cv2.circle(landmark_overlay, (int(lx), int(ly)), 6, (0, 0, 255), -1)
        cv2.imwrite(str(debug_dir / "landmarks.jpg"), landmark_overlay)

    return Image.fromarray(mask, mode="L")


def _load_garment_rgb(image_path: Path) -> Image.Image:
    """Composites a transparent garment PNG (see backend/tryon/assets/) onto
    a plain white background, cropped to its actual silhouette and padded to
    CatVTON's target portrait aspect ratio (TARGET_WIDTH:TARGET_HEIGHT).

    Our garment photos are landscape flat-lays (e.g. 900x599) with the shirt
    filling well under half the canvas; CatVTON's own resize_and_padding
    fits images to a *portrait* canvas, so an unmodified landscape photo gets
    squashed down to fit the narrower dimension and the shirt ends up tiny
    and heavily letterboxed -- a weak reference for the model to condition
    on. Cropping to the silhouette (removing excess margin) and pre-padding
    to the target aspect makes the garment fill the frame CatVTON actually
    sees, instead of relying on its generic fit-and-pad to do it well for an
    aspect ratio it wasn't given a good fit for. See phase7-plan.md's
    session log for the measured before/after.
    """
    bgra = cv2.imread(str(image_path), cv2.IMREAD_UNCHANGED)
    alpha_full = bgra[:, :, 3]
    ys, xs = np.where(alpha_full > 40)
    pad = int(max(xs.max() - xs.min(), ys.max() - ys.min()) * 0.08)
    x0, x1 = max(xs.min() - pad, 0), min(xs.max() + pad, bgra.shape[1])
    y0, y1 = max(ys.min() - pad, 0), min(ys.max() + pad, bgra.shape[0])
    cropped = bgra[y0:y1, x0:x1]

    alpha = cropped[:, :, 3:4].astype(np.float32) / 255.0
    white = np.full_like(cropped[:, :, :3], 255, dtype=np.float32)
    composited = (cropped[:, :, :3].astype(np.float32) * alpha + white * (1 - alpha)).astype(np.uint8)

    h, w = composited.shape[:2]
    target_h = int(w * TARGET_HEIGHT / TARGET_WIDTH)
    if target_h > h:  # too short for target aspect -- pad vertically
        top = (target_h - h) // 2
        composited = cv2.copyMakeBorder(composited, top, target_h - h - top, 0, 0, cv2.BORDER_CONSTANT, value=(255, 255, 255))
    else:  # too tall/narrow -- pad horizontally to match target aspect instead
        target_w = int(h * TARGET_WIDTH / TARGET_HEIGHT)
        left = (target_w - w) // 2
        composited = cv2.copyMakeBorder(composited, 0, 0, left, target_w - w - left, cv2.BORDER_CONSTANT, value=(255, 255, 255))

    return Image.fromarray(cv2.cvtColor(composited, cv2.COLOR_BGR2RGB))


def get_pipeline():
    global _pipeline
    if _pipeline is not None:
        return _pipeline
    if not VENDOR_DIR.exists():
        raise RuntimeError(
            f"CatVTON not found at {VENDOR_DIR} -- run: git clone "
            "https://github.com/Zheng-Chong/CatVTON.git ml/vendor/CatVTON"
        )
    sys.path.insert(0, str(VENDOR_DIR))
    from model.pipeline import CatVTONPipeline  # external, unmodified -- see module docstring

    device = "cuda" if torch.cuda.is_available() else "cpu"
    weight_dtype = torch.float16 if device == "cuda" else torch.float32
    logger.info("Loading CatVTON pipeline on %s (this downloads several GB on first run)", device)
    _pipeline = CatVTONPipeline(
        base_ckpt=BASE_CKPT, attn_ckpt=ATTN_CKPT, attn_ckpt_version="mix",
        weight_dtype=weight_dtype, device=device, skip_safety_check=True,
    )
    return _pipeline


def generate_ai_tryon(person_frame: np.ndarray, garment_image_path: Path, debug_dir: Path | None = None) -> bytes:
    """Runs CatVTON on a person photo + garment photo, returns a composited JPEG.

    Raises ValueError if no torso is detected in `person_frame`.

    If `debug_dir` is given, saves the intermediate artifacts there for
    visual inspection: 01_original.jpg, 02_mask.png, 03_agnostic_preview.jpg
    (what CatVTON actually sees as "masked out" -- the fast part, no GPU
    inference needed to check mask coverage), 04_garment_condition.jpg,
    05_result.jpg. Useful for checking whether a mask-coverage fix actually
    covers what it should *before* spending a multi-minute inference run.
    """
    landmarks = get_landmarks(person_frame)
    if not landmarks:
        raise ValueError("no person detected")

    person_image = Image.fromarray(cv2.cvtColor(person_frame, cv2.COLOR_BGR2RGB))
    mask = _torso_mask(person_frame, landmarks, debug_dir=debug_dir)
    garment = _load_garment_rgb(garment_image_path)

    if debug_dir is not None:
        debug_dir.mkdir(parents=True, exist_ok=True)
        cv2.imwrite(str(debug_dir / "01_original.jpg"), person_frame)
        mask.save(debug_dir / "02_mask.png")
        mask_bool = np.array(mask) < 128
        agnostic_preview = person_frame.copy()
        agnostic_preview[~mask_bool] = 0  # blacks out exactly what CatVTON will treat as "to regenerate"
        cv2.imwrite(str(debug_dir / "03_agnostic_preview.jpg"), agnostic_preview)
        garment.save(debug_dir / "04_garment_condition.jpg")

    pipeline = get_pipeline()
    [result] = pipeline(image=person_image, condition_image=garment, mask=mask, height=TARGET_HEIGHT, width=TARGET_WIDTH)

    result_bgr = cv2.cvtColor(np.array(result), cv2.COLOR_RGB2BGR)
    if debug_dir is not None:
        cv2.imwrite(str(debug_dir / "05_result.jpg"), result_bgr)
    _, encoded = cv2.imencode(".jpg", result_bgr, [cv2.IMWRITE_JPEG_QUALITY, 90])
    return encoded.tobytes()
