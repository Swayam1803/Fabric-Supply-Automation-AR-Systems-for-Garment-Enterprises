"""Per-connection, per-view capture gating state machine: decides whether
an incoming frame is good enough to accept, and what guidance to show the
user otherwise.
"""
import logging
import statistics
from dataclasses import dataclass, field
from enum import Enum

from backend.pose.estimator import Landmark
from backend.reconstruction_3d.skeleton import LEFT_HIP, LEFT_SHOULDER, RIGHT_HIP, RIGHT_SHOULDER
from backend.sizing.mask_utils import row_run_through_x, vertical_extent

logger = logging.getLogger(__name__)

NOSE = 0
LEFT_ANKLE, RIGHT_ANKLE = 27, 28
LEFT_HEEL, RIGHT_HEEL = 29, 30
LEFT_FOOT_INDEX, RIGHT_FOOT_INDEX = 31, 32

REQUIRED_LANDMARKS = (
    NOSE, LEFT_SHOULDER, RIGHT_SHOULDER, LEFT_HIP, RIGHT_HIP,
    LEFT_ANKLE, RIGHT_ANKLE, LEFT_HEEL, RIGHT_HEEL, LEFT_FOOT_INDEX, RIGHT_FOOT_INDEX,
)
# A genuine side-profile pose occludes one whole side of the body -- the
# far shoulder/hip sit behind the near side, and MediaPipe correctly
# reports low visibility for them. Requiring every landmark in
# REQUIRED_LANDMARKS (both sides) made a real side pose impossible to ever
# pass. The side view only needs one side's torso landmarks (plus the
# nose) to be visible -- whichever side is actually facing the camera.
#
# Ankle/heel/foot-index are deliberately NOT required here, unlike the
# front view: real backend logs from a user-reported bug showed these
# consistently low (0.02-0.36) on BOTH sides simultaneously in a side
# pose -- not a left-vs-right occlusion pattern, just MediaPipe genuinely
# struggling to confidently place small, distant foot landmarks from that
# angle. None of chest/waist/hip/neck/shoulder/sleeve need them, and the
# mask-based distance gate (body_height_ratio, below) already verifies
# the whole body is framed, independent of any single landmark's
# confidence.
LEFT_SIDE_LANDMARKS = (NOSE, LEFT_SHOULDER, LEFT_HIP)
RIGHT_SIDE_LANDMARKS = (NOSE, RIGHT_SHOULDER, RIGHT_HIP)


class CaptureState(Enum):
    WAITING_FOR_BODY = "waiting_for_body"
    ADJUST_DISTANCE = "adjust_distance"
    HOLD_POSE = "hold_pose"
    CAPTURING = "capturing"
    DONE = "done"
    TIMEOUT = "timeout"


@dataclass
class _GateResult:
    ok: bool
    state: CaptureState
    message: str


def _check_gates(landmarks, mask, view: str, image_width_px: int, image_height_px: int,
                  recent_positions: list[tuple[float, float]], config: dict,
                  reference_shoulder_width_px: float | None) -> _GateResult:
    if not landmarks:
        return _GateResult(False, CaptureState.WAITING_FOR_BODY, "Step into frame -- head to feet must be visible.")

    threshold = config["visibility_threshold"]
    if view == "front":
        visible_enough = all(landmarks[i].visibility > threshold for i in REQUIRED_LANDMARKS)
    else:
        visible_enough = (
            all(landmarks[i].visibility > threshold for i in LEFT_SIDE_LANDMARKS)
            or all(landmarks[i].visibility > threshold for i in RIGHT_SIDE_LANDMARKS)
        )
    if not visible_enough:
        if view != "front":
            left_vis = {i: round(landmarks[i].visibility, 2) for i in LEFT_SIDE_LANDMARKS}
            right_vis = {i: round(landmarks[i].visibility, 2) for i in RIGHT_SIDE_LANDMARKS}
            logger.info("side view: visibility gate failed (threshold=%.2f) left=%s right=%s", threshold, left_vis, right_vis)
        return _GateResult(False, CaptureState.WAITING_FOR_BODY, "Step into frame -- head to feet must be visible.")

    if mask is None:
        return _GateResult(False, CaptureState.WAITING_FOR_BODY, "Can't see your outline clearly -- check lighting.")

    extent = vertical_extent(mask)
    if extent is None:
        return _GateResult(False, CaptureState.WAITING_FOR_BODY, "Can't see your outline clearly -- check lighting.")

    body_height_px = extent[1] - extent[0]
    ratio = body_height_px / image_height_px
    if ratio < config["body_height_ratio_min"] or ratio > config["body_height_ratio_max"]:
        if view != "front":
            # Cross-check against the landmarks' own head-to-foot span --
            # if this disagrees a lot with the mask's extent, the mask
            # (not the user's real position) is the problem: likely
            # clean_mask's "largest connected component" picked up
            # something other than the person (a narrower side-profile
            # silhouette has much less pixel area than front-on, so
            # background noise/shadow can out-compete it).
            foot_y = max(landmarks[i].y for i in (LEFT_ANKLE, RIGHT_ANKLE, LEFT_HEEL, RIGHT_HEEL, LEFT_FOOT_INDEX, RIGHT_FOOT_INDEX))
            landmark_height_px = (foot_y - landmarks[NOSE].y) * image_height_px
            logger.info(
                "side view: distance gate failed ratio=%.2f (mask extent=%s, body_height_px=%d) landmark_height_px=%d image_height_px=%d",
                ratio, extent, body_height_px, landmark_height_px, image_height_px,
            )
        if ratio < config["body_height_ratio_min"]:
            return _GateResult(False, CaptureState.ADJUST_DISTANCE, "Step closer to the camera.")
        return _GateResult(False, CaptureState.ADJUST_DISTANCE, "Step back from the camera.")

    mid_hip_x = (landmarks[LEFT_HIP].x + landmarks[RIGHT_HIP].x) / 2
    half_band = config["center_band_fraction"] / 2
    if not (0.5 - half_band <= mid_hip_x <= 0.5 + half_band):
        return _GateResult(False, CaptureState.ADJUST_DISTANCE, "Center yourself in the frame.")

    pose_ok, pose_message = _check_pose(landmarks, mask, view, image_width_px, image_height_px, config, reference_shoulder_width_px)
    if not pose_ok:
        return _GateResult(False, CaptureState.HOLD_POSE, pose_message)

    shoulder_mid_px = (
        (landmarks[LEFT_SHOULDER].x + landmarks[RIGHT_SHOULDER].x) / 2 * image_width_px,
        (landmarks[LEFT_SHOULDER].y + landmarks[RIGHT_SHOULDER].y) / 2 * image_height_px,
    )
    recent_positions.append(shoulder_mid_px)
    del recent_positions[:-config["stillness_window"]]
    if len(recent_positions) >= config["stillness_window"]:
        xs, ys = [p[0] for p in recent_positions], [p[1] for p in recent_positions]
        movement = (max(xs) - min(xs)) + (max(ys) - min(ys))
        if movement > config["stillness_threshold_px"]:
            return _GateResult(False, CaptureState.HOLD_POSE, "Hold still.")

    return _GateResult(True, CaptureState.CAPTURING, "Capturing...")


def _check_pose(landmarks, mask, view: str, image_width_px: int, image_height_px: int,
                 config: dict, reference_shoulder_width_px: float | None) -> tuple[bool, str]:
    if view == "front":
        shoulder_width_px = abs(landmarks[LEFT_SHOULDER].x - landmarks[RIGHT_SHOULDER].x) * image_width_px
        shoulder_y_gap_px = abs(landmarks[LEFT_SHOULDER].y - landmarks[RIGHT_SHOULDER].y) * image_height_px
        if shoulder_width_px > 0 and shoulder_y_gap_px > config["shoulder_level_tolerance_fraction"] * shoulder_width_px:
            return False, "Keep your shoulders level."

        shoulder_y_px = min(landmarks[LEFT_SHOULDER].y, landmarks[RIGHT_SHOULDER].y) * image_height_px
        hip_y_px = (landmarks[LEFT_HIP].y + landmarks[RIGHT_HIP].y) / 2 * image_height_px
        chest_row = int(shoulder_y_px + 0.25 * (hip_y_px - shoulder_y_px))
        center_x = int((landmarks[LEFT_HIP].x + landmarks[RIGHT_HIP].x) / 2 * image_width_px)
        run = row_run_through_x(mask, chest_row, center_x)
        if run is not None and shoulder_width_px > 0:
            chest_width_px = run[1] - run[0] + 1  # inclusive pixel range, see Task 4's ruling
            if chest_width_px > config["arm_touching_width_ratio"] * shoulder_width_px:
                return False, "Move your arms away from your body."
        return True, "Hold still."

    # side view: in a true profile, both shoulder landmarks sit at
    # (almost) the same x -- a large x-gap means the person isn't turned.
    shoulder_x_gap_px = abs(landmarks[LEFT_SHOULDER].x - landmarks[RIGHT_SHOULDER].x) * image_width_px
    if reference_shoulder_width_px and shoulder_x_gap_px > config["profile_overlap_fraction"] * reference_shoulder_width_px:
        return False, "Turn fully to your side."
    return True, "Hold still."


@dataclass
class ViewCapture:
    view: str
    config: dict
    reference_shoulder_width_px: float | None = None
    state: CaptureState = CaptureState.WAITING_FOR_BODY
    accepted: list[tuple] = field(default_factory=list)
    _recent_positions: list[tuple[float, float]] = field(default_factory=list)
    _attempts: int = 0

    def shoulder_width_px(self) -> float:
        """Median shoulder-width (px) across this view's accepted frames --
        used as the side view's `reference_shoulder_width_px`."""
        widths = [abs(lm[LEFT_SHOULDER].x - lm[RIGHT_SHOULDER].x) * w for lm, _, w, _ in self.accepted]
        return statistics.median(widths)

    def submit_frame(self, landmarks, mask, image_width_px: int, image_height_px: int) -> dict:
        if self.state == CaptureState.DONE:
            return self._status("This view is already complete.")

        self._attempts += 1
        max_attempts = self.config.get("max_attempts_per_view")
        if max_attempts and self._attempts >= max_attempts:
            self.state = CaptureState.TIMEOUT
            return self._status("Too many attempts without completing this view -- please reconnect and try again.")

        gate = _check_gates(
            landmarks, mask, self.view, image_width_px, image_height_px,
            self._recent_positions, self.config, self.reference_shoulder_width_px,
        )
        self.state = gate.state
        if not gate.ok:
            return self._status(gate.message)

        self.accepted.append((landmarks, mask, image_width_px, image_height_px))
        if len(self.accepted) >= self.config["frames_per_view"]:
            self.state = CaptureState.DONE
            return self._status("View complete.")
        return self._status(gate.message)

    def _status(self, message: str) -> dict:
        return {
            "state": self.state.value,
            "message": message,
            "accepted_count": len(self.accepted),
            "done": self.state == CaptureState.DONE,
        }
