import base64
import binascii
import logging
from dataclasses import dataclass

import cv2
import numpy as np
from fastapi import APIRouter, Form, HTTPException, UploadFile, WebSocket, WebSocketDisconnect
from fastapi.concurrency import run_in_threadpool
from pydantic import BaseModel

from backend.pose.estimator import get_landmarks, get_landmarks_and_mask_heavy
from backend.sizing.capture_state import CaptureState, ViewCapture
from backend.sizing.mask_utils import clean_mask
from backend.sizing.measurement_legacy import estimate_measurements_cm
from backend.sizing.ml_layer import predict_size_probabilities
from backend.sizing.pipeline import load_config, run_measurement_pipeline
from backend.sizing.rules import recommend_size_rule_based

logger = logging.getLogger(__name__)
router = APIRouter()


class SizeRequest(BaseModel):
    chest_cm: float
    waist_cm: float | None = None
    hip_cm: float | None = None
    fabric_type: str | None = None


def _recommend(chest_cm: float, waist_cm: float | None, hip_cm: float | None, fabric_type: str | None) -> dict:
    rule_result = recommend_size_rule_based(chest_cm, waist_cm, hip_cm, fabric_type)

    probabilities = predict_size_probabilities(chest_cm, waist_cm, hip_cm)
    if probabilities is not None and rule_result["size"] in probabilities:
        return {"size": rule_result["size"], "confidence": probabilities[rule_result["size"]], "method": "rule+ml"}

    return {"size": rule_result["size"], "confidence": rule_result["confidence"], "method": "rule-only"}


@router.post("/recommend-size")
def recommend_size(request: SizeRequest) -> dict:
    return _recommend(request.chest_cm, request.waist_cm, request.hip_cm, request.fabric_type)


@router.post("/recommend-size-from-image")
async def recommend_size_from_image(file: UploadFile, height_cm: float = Form(...), fabric_type: str | None = Form(None)) -> dict:
    """Estimates measurements from a photo + your entered height, then recommends a size.

    Approximate, not a tape measurement -- see backend/sizing/measurement_legacy.py
    and docs/phase-logs/phase5-plan.md for the documented error sources.
    """
    image_bytes = await file.read()
    frame = cv2.imdecode(np.frombuffer(image_bytes, dtype=np.uint8), cv2.IMREAD_COLOR)
    if frame is None:
        raise HTTPException(400, "could not decode image")

    landmarks = get_landmarks(frame)
    if not landmarks:
        raise HTTPException(400, "no person detected in image")

    image_height_px, image_width_px = frame.shape[:2]
    measurements = estimate_measurements_cm(landmarks, image_width_px, image_height_px, height_cm)

    result = _recommend(measurements["chest_cm"], measurements["waist_cm"], measurements["hip_cm"], fabric_type)
    return {**result, "estimated_measurements_cm": measurements}


@dataclass
class MeasurementSession:
    front: ViewCapture
    height_cm: float
    side: ViewCapture | None = None


def validate_height_cm(height_cm: float, config: dict) -> str | None:
    """Returns a human-readable error if `height_cm` is outside the
    configured valid range, or None if it's fine."""
    low, high = config["height_cm_min"], config["height_cm_max"]
    if not (low <= height_cm <= high):
        return f"height_cm must be between {low} and {high}"
    return None


def handle_measurement_frame(session: MeasurementSession, frame_bytes: bytes, config: dict) -> dict:
    """Routes one incoming WS frame to whichever view isn't done yet, or --
    once both are done -- runs the pipeline and returns the final result
    (resetting whichever view the pipeline asks to be retaken).
    """
    if session.front.state == CaptureState.DONE and session.side is not None and session.side.state == CaptureState.DONE:
        result = run_measurement_pipeline(session.front.accepted, session.side.accepted, session.height_cm, config)
        if result.get("state") == "retake":
            if result["view"] in ("front", "front_or_side"):
                session.front = ViewCapture("front", config)
            if result["view"] in ("side", "front_or_side"):
                session.side = None
        return result

    frame = cv2.imdecode(np.frombuffer(frame_bytes, dtype=np.uint8), cv2.IMREAD_COLOR)
    if frame is None:
        return {"state": "error", "message": "could not decode frame", "done": False}

    landmarks, raw_mask = get_landmarks_and_mask_heavy(frame)
    # clean_mask() (threshold @0.5 + morphology + largest-component) must
    # run before the mask is used for gating or stored for later geometry
    # -- the raw soft mask's >0-everywhere-nonzero edges badly distort both
    # (confirmed: unthresholded, a real mask's foreground area is ~7x too
    # large, inflating every width/depth measurement by a similar factor).
    mask = clean_mask(raw_mask) if raw_mask is not None else None
    h, w = frame.shape[:2]

    if session.front.state != CaptureState.DONE:
        status = session.front.submit_frame(landmarks, mask, w, h)
        status["view"] = "front"
        return status

    if session.side is None:
        session.side = ViewCapture("side", config, reference_shoulder_width_px=session.front.shoulder_width_px())

    status = session.side.submit_frame(landmarks, mask, w, h)
    status["view"] = "side"
    return status


@router.websocket("/ws/measure")
async def measure_stream(websocket: WebSocket, height_cm: float) -> None:
    """Receives one base64-JPEG frame per message (same protocol as
    /ws/tryon), gates it through the front-then-side capture state machine,
    and replies with capture-status JSON until both views are done, then
    replies with the final measurement result (or a retake request).
    """
    config = load_config()
    height_error = validate_height_cm(height_cm, config)
    if height_error is not None:
        await websocket.accept()
        await websocket.send_json({"state": "error", "message": height_error})
        await websocket.close()
        return

    await websocket.accept()
    session = MeasurementSession(front=ViewCapture("front", config), height_cm=height_cm)
    try:
        while True:
            message = await websocket.receive_text()
            try:
                frame_bytes = base64.b64decode(message)
            except (binascii.Error, ValueError):
                await websocket.send_json({"state": "error", "message": "invalid base64 frame", "done": False})
                continue

            # Runs off the event loop -- get_landmarks_and_mask_heavy is a
            # synchronous, CPU-bound heavy-model inference call; calling it
            # directly here would freeze the entire server (every other
            # request, even /health) for the duration, same reasoning as
            # backend/api/tryon.py's tryon_ai.
            response = await run_in_threadpool(handle_measurement_frame, session, frame_bytes, config)
            await websocket.send_json(response)

            # A terminal reply -- either a timed-out view or a successful
            # final result -- ends the connection. Without this, a client
            # that doesn't voluntarily disconnect after its result could
            # keep sending frames and re-trigger the full pipeline (a scan
            # over all 60 accepted frames) on every single message, with
            # no bound at all.
            if response.get("state") == "timeout" or "chest_cm" in response:
                await websocket.close()
                return
    except WebSocketDisconnect:
        logger.info("Client disconnected from /ws/measure")
