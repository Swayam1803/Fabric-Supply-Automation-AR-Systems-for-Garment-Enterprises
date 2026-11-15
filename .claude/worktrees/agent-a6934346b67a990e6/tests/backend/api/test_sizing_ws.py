import base64
from pathlib import Path

import cv2
import numpy as np
import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from backend.api.sizing import MeasurementSession, handle_measurement_frame
from backend.api.sizing import router as sizing_router
from backend.pose.estimator import Landmark
from backend.sizing.capture_state import CaptureState, ViewCapture
from backend.sizing.pipeline import load_config

FIXTURE_PATH = Path(__file__).resolve().parents[3] / "tests" / "fixtures" / "sample_person.jpg"
CONFIG = load_config()


def _measure_app() -> FastAPI:
    app = FastAPI()
    app.include_router(sizing_router)
    return app


def test_undecodable_bytes_returns_an_error_state():
    session = MeasurementSession(front=ViewCapture("front", CONFIG), height_cm=175)

    response = handle_measurement_frame(session, b"not a jpeg", CONFIG)

    assert response["state"] == "error"


def test_validate_height_cm_rejects_values_outside_the_configured_range():
    from backend.api.sizing import validate_height_cm

    assert validate_height_cm(CONFIG["height_cm_min"] - 1, CONFIG) is not None
    assert validate_height_cm(CONFIG["height_cm_max"] + 1, CONFIG) is not None
    assert validate_height_cm((CONFIG["height_cm_min"] + CONFIG["height_cm_max"]) / 2, CONFIG) is None


def test_routes_to_side_view_once_front_is_done():
    session = MeasurementSession(front=ViewCapture("front", CONFIG), height_cm=175)
    session.front.state = CaptureState.DONE
    landmarks = [Landmark(x=0.5, y=0.5, z=0.0, visibility=1.0) for _ in range(33)]
    mask = np.zeros((100, 100), dtype=np.uint8)
    session.front.accepted = [(landmarks, mask, 100, 100)] * CONFIG["frames_per_view"]

    response = handle_measurement_frame(session, FIXTURE_PATH.read_bytes(), CONFIG)

    assert response["view"] == "side"
    assert session.side is not None


def test_runs_the_pipeline_once_both_views_are_done():
    session = MeasurementSession(front=ViewCapture("front", CONFIG), height_cm=175)
    landmarks = [Landmark(x=0.5, y=0.5, z=0.0, visibility=1.0) for _ in range(33)]
    mask = np.zeros((100, 100), dtype=np.uint8)
    mask[10:90, 20:80] = 255
    accepted = [(landmarks, mask, 100, 100)] * CONFIG["frames_per_view"]
    session.front.state, session.front.accepted = CaptureState.DONE, accepted
    session.side = ViewCapture("side", CONFIG)
    session.side.state, session.side.accepted = CaptureState.DONE, accepted

    response = handle_measurement_frame(session, b"irrelevant -- not decoded on this path", CONFIG)

    assert "state" in response or "chest_cm" in response  # retake or a real result, never a crash


def test_ws_malformed_base64_message_gets_a_graceful_error_not_a_crash():
    """Security-review finding: base64.b64decode on a malformed message was
    unhandled, propagating a binascii.Error out of the WS route (reproduced:
    'Error Incorrect padding' surfaced as an unhandled exception through a
    real TestClient connection before this fix)."""
    client = TestClient(_measure_app())
    with client.websocket_connect("/ws/measure?height_cm=175") as ws:
        ws.send_text("not-valid-base64!!!")
        response = ws.receive_json()

    assert response["state"] == "error"


def test_ws_closes_the_connection_after_too_many_failed_attempts(monkeypatch):
    """Security-review finding: an attacker could hold a /ws/measure
    connection open indefinitely, forcing a full heavy-model inference per
    message with no bound. The per-view attempts cap alone isn't enough --
    handle_measurement_frame still runs inference on every message BEFORE
    the cheap cap-check inside submit_frame -- so the route itself must
    close the socket once a view times out, or a client can keep paying
    for (and the server keeps absorbing) full inference calls forever."""
    tiny_config = {**CONFIG, "max_attempts_per_view": 2}
    monkeypatch.setattr("backend.api.sizing.load_config", lambda: tiny_config)

    blank = np.zeros((480, 640, 3), dtype=np.uint8)  # decodes fine, no person -> never accepted
    _, encoded = cv2.imencode(".jpg", blank)
    message = base64.b64encode(encoded.tobytes()).decode("ascii")

    client = TestClient(_measure_app())
    with client.websocket_connect("/ws/measure?height_cm=175") as ws:
        ws.send_text(message)
        ws.receive_json()  # attempt 1: still gating

        ws.send_text(message)
        timeout_response = ws.receive_json()  # attempt 2: hits the cap
        assert timeout_response["state"] == "timeout"

        with pytest.raises(Exception):
            ws.receive_json()  # server must have closed -- nothing more to receive
