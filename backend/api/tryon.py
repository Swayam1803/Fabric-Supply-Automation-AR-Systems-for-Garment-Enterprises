import base64
import logging
from pathlib import Path

import cv2
import numpy as np
from fastapi import APIRouter, Depends, HTTPException, UploadFile, WebSocket, WebSocketDisconnect
from fastapi.concurrency import run_in_threadpool
from pymongo.database import Database

from backend.db.client import get_database
from backend.pose.estimator import get_landmarks
from backend.tryon.ai_tryon import generate_ai_tryon
from backend.tryon.overlay import torso_visible, warp_garment

logger = logging.getLogger(__name__)
router = APIRouter()

ASSETS_DIR = Path(__file__).resolve().parents[1] / "tryon" / "assets"


def load_garment(db: Database, name: str) -> tuple[np.ndarray, np.ndarray] | None:
    """Looks up a garment_catalog entry by name and loads its overlay image + anchors."""
    doc = db.garment_catalog.find_one({"name": name})
    if doc is None or "image_path" not in doc:
        return None
    image = cv2.imread(str(ASSETS_DIR / doc["image_path"]), cv2.IMREAD_UNCHANGED)
    return image, np.float32(doc["anchors"])


def composite_frame(jpeg_bytes: bytes, garment: tuple[np.ndarray, np.ndarray] | None) -> tuple[bytes, bool]:
    """Decodes a JPEG frame, warps `garment` onto the wearer's torso, and re-encodes.

    Returns (jpeg_bytes_out, tracking). `tracking` is False, and the frame is
    echoed back unmodified, if the frame is undecodable or no torso is
    detected/visible.
    """
    frame = cv2.imdecode(np.frombuffer(jpeg_bytes, dtype=np.uint8), cv2.IMREAD_COLOR)
    if frame is None:
        return jpeg_bytes, False

    landmarks = get_landmarks(frame)
    tracking = torso_visible(landmarks)
    if garment is not None and tracking:
        frame = warp_garment(frame, landmarks, garment[0], garment[1])

    _, encoded = cv2.imencode(".jpg", frame, [cv2.IMWRITE_JPEG_QUALITY, 75])
    return encoded.tobytes(), tracking


@router.post("/tryon-ai")
async def tryon_ai(garment: str, file: UploadFile, db: Database = Depends(get_database)) -> dict:
    """AI-based try-on (CatVTON) -- a photo in, a generated result out.

    Not real-time: this takes roughly a minute (GPU) to many minutes
    (CPU-only) per call, unlike /ws/tryon's instant 2D overlay -- see
    docs/phase-logs/phase7-plan.md's feasibility investigation.
    """
    doc = db.garment_catalog.find_one({"name": garment})
    if doc is None or "image_path" not in doc:
        raise HTTPException(404, f"unknown garment: {garment}")

    frame = cv2.imdecode(np.frombuffer(await file.read(), dtype=np.uint8), cv2.IMREAD_COLOR)
    if frame is None:
        raise HTTPException(400, "could not decode uploaded image")

    try:
        # Runs off the event loop -- generate_ai_tryon is a synchronous,
        # CPU-bound call taking minutes on this machine; calling it directly
        # here would freeze the entire server (every other request, even
        # /health) for the whole duration, not just this one.
        result_bytes = await run_in_threadpool(generate_ai_tryon, frame, ASSETS_DIR / doc["image_path"])
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from exc

    return {"composited_frame": base64.b64encode(result_bytes).decode("ascii")}


@router.websocket("/ws/tryon")
async def tryon_stream(websocket: WebSocket, garment: str | None = None, db: Database = Depends(get_database)) -> None:
    """Receives one base64-JPEG frame per message, replies with a composited frame + tracking status.

    `garment` (query param, e.g. /ws/tryon?garment=Classic%20Tee) selects
    which garment_catalog entry to warp onto the wearer -- looked up once per
    connection, not per frame. Falls back to echoing the frame unmodified
    (still reporting `tracking`) if omitted or not found.
    """
    await websocket.accept()
    garment_data = load_garment(db, garment) if garment else None
    try:
        while True:
            message = await websocket.receive_text()
            frame_bytes, tracking = composite_frame(base64.b64decode(message), garment_data)
            await websocket.send_json({
                "tracking": tracking,
                "composited_frame": base64.b64encode(frame_bytes).decode("ascii"),
            })
    except WebSocketDisconnect:
        logger.info("Client disconnected from /ws/tryon")
