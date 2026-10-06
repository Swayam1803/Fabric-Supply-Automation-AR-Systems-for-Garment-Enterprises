import cv2
import numpy as np
from fastapi import APIRouter, Form, HTTPException, UploadFile
from pydantic import BaseModel

from backend.pose.estimator import get_landmarks
from backend.sizing.measurement_legacy import estimate_measurements_cm
from backend.sizing.ml_layer import predict_size_probabilities
from backend.sizing.rules import recommend_size_rule_based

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

    Approximate, not a tape measurement -- see backend/sizing/measurements.py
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
