"""Public entry point for the dual-view measurement pipeline: aggregates
accepted front+side frames, combines front-view widths with side-view
depths into circumferences via Ramanujan's approximation, and validates
the result -- returning either the final measurement dict or a
"retake this view" result.
"""
import json
import logging
from pathlib import Path

import cv2

from backend.sizing.aggregate import aggregate_frames
from backend.sizing.geometry import (
    arm_lengths_cm,
    inseam_cm,
    level_search_rows_px,
    ramanujan_circumference,
    scan_width_px,
    shoulder_width_cm,
    torso_center_x_px,
    torso_length_cm,
)
from backend.sizing.scale import compute_cm_per_px
from backend.sizing.validate import validate_measurements

logger = logging.getLogger(__name__)

_CONFIG_PATH = Path(__file__).resolve().parent / "measurement_config.json"
DEBUG_DIR = Path(__file__).resolve().parent / "debug_captures"

_LEVELS = ("neck", "chest", "waist", "hip")
_WIDEST_BY_LEVEL = {"neck": True, "chest": True, "waist": False, "hip": True}


def load_config() -> dict:
    return json.loads(_CONFIG_PATH.read_text())


def _save_debug_overlay(view: str, accepted: list[tuple], config: dict) -> None:
    if not config.get("debug_measurement") or not accepted:
        return
    DEBUG_DIR.mkdir(parents=True, exist_ok=True)
    landmarks, mask, w, h = accepted[len(accepted) // 2]  # the median-ish frame
    overlay = cv2.cvtColor(mask, cv2.COLOR_GRAY2BGR)
    for lm in landmarks:
        cv2.circle(overlay, (int(lm.x * w), int(lm.y * h)), 3, (0, 0, 255), -1)
    cv2.imwrite(str(DEBUG_DIR / f"{view}_overlay.jpg"), overlay)


def _per_frame_measurements(landmarks, mask, image_width_px: int, image_height_px: int, height_cm: float, config: dict) -> dict | None:
    """Returns None if any level's mask-row scan fails to find a run at
    all -- that frame must be excluded from aggregation entirely, not
    contribute a fabricated 0cm width for that measurement (the exact
    "silently averaged over garbage" failure mode the plan's Review Focus
    section warns against)."""
    cm_per_px = compute_cm_per_px(mask, landmarks, image_height_px, height_cm)
    rows = level_search_rows_px(landmarks, image_height_px, config["level_ratios"])
    center_x = torso_center_x_px(landmarks, image_width_px)

    out = {}
    for level in _LEVELS:
        width_px = scan_width_px(mask, rows[f"{level}_search"], center_x, widest=_WIDEST_BY_LEVEL[level])
        if width_px is None:
            return None
        out[f"{level}_cm"] = width_px * cm_per_px

    factors = config["correction_factors"]
    out["shoulder_cm"] = shoulder_width_cm(landmarks, image_width_px, image_height_px, cm_per_px, factors["shoulder_factor"])
    left_arm, right_arm = arm_lengths_cm(landmarks, image_width_px, image_height_px, cm_per_px)
    out["left_arm_cm"], out["right_arm_cm"] = left_arm, right_arm
    out["torso_cm"] = torso_length_cm(landmarks, image_height_px, cm_per_px)
    out["inseam_cm"] = inseam_cm(landmarks, image_height_px, cm_per_px, factors["inseam_factor"])
    return out


def run_measurement_pipeline(front_accepted: list[tuple], side_accepted: list[tuple], height_cm: float, config: dict) -> dict:
    front_per_frame = [m for m in (_per_frame_measurements(lm, mask, w, h, height_cm, config) for lm, mask, w, h in front_accepted) if m is not None]
    side_per_frame = [m for m in (_per_frame_measurements(lm, mask, w, h, height_cm, config) for lm, mask, w, h in side_accepted) if m is not None]

    front_agg, front_n = aggregate_frames(front_per_frame, config["mad_outlier_multiplier"]) if front_per_frame else ({}, 0)
    side_agg, side_n = aggregate_frames(side_per_frame, config["mad_outlier_multiplier"]) if side_per_frame else ({}, 0)

    if front_n < config["min_valid_frames"] or side_n < config["min_valid_frames"]:
        logger.info(
            "pipeline retake: front_n=%d side_n=%d min_valid_frames=%d (accepted: front=%d side=%d)",
            front_n, side_n, config["min_valid_frames"], len(front_accepted), len(side_accepted),
        )
    if front_n < config["min_valid_frames"]:
        return {"state": "retake", "view": "front", "message": "Not enough stable frames captured -- please retake the front view."}
    if side_n < config["min_valid_frames"]:
        return {"state": "retake", "view": "side", "message": "Not enough stable frames captured -- please retake the side view."}

    _save_debug_overlay("front", front_accepted, config)
    _save_debug_overlay("side", side_accepted, config)

    factors = config["correction_factors"]
    combined: dict = {"height_cm": round(height_cm, 1)}
    for level in _LEVELS:
        a, b = front_agg[f"{level}_cm"] / 2, side_agg[f"{level}_cm"] / 2
        combined[f"{level}_width_cm"] = front_agg[f"{level}_cm"]
        combined[f"{level}_depth_cm"] = side_agg[f"{level}_cm"]
        combined[f"{level}_cm"] = ramanujan_circumference(a, b) * factors[f"{level}_factor"]

    for key in ("shoulder_cm", "left_arm_cm", "right_arm_cm", "torso_cm", "inseam_cm"):
        combined[key] = front_agg[key]

    problems = validate_measurements(combined, config)
    if problems:
        logger.info("pipeline retake: validation failed %s combined=%s", problems, {k: round(v, 1) for k, v in combined.items()})
        return {"state": "retake", "view": "front_or_side", "message": "; ".join(problems)}

    # Final schema: legacy-compatible keys + extras, rounded, internal
    # *_width_cm/*_depth_cm scratch values dropped (they were only needed
    # for the depth<width validation check above).
    result = {
        "chest_cm": round(combined["chest_cm"], 1),
        "waist_cm": round(combined["waist_cm"], 1),
        "hip_cm": round(combined["hip_cm"], 1),
        "neck_cm": round(combined["neck_cm"], 1),
        "shoulder_cm": round(combined["shoulder_cm"], 1),
        "sleeve_cm": round((combined["left_arm_cm"] + combined["right_arm_cm"]) / 2, 1),
        "torso_cm": round(combined["torso_cm"], 1),
        "inseam_cm": round(combined["inseam_cm"], 1),
        "height_cm": combined["height_cm"],
    }
    return result
