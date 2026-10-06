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


def test_handle_measurement_frame_cleans_the_mask_before_gating_and_storage(monkeypatch):
    """Security-review finding: clean_mask() (threshold @0.5 + morphology +
    largest-component, per the spec's mask-prep section) was defined and
    unit-tested but never actually called anywhere in the production path
    -- gating and geometry ran directly on the raw soft segmentation mask.
    Confirmed independently: grep for clean_mask outside its own module
    found zero call sites before this fix. This proves the fix wires it in
    at the one choke point both the gate and the stored/aggregated mask
    pass through.
    """
    IMG_W, IMG_H = 400, 1000
    raw_mask = np.zeros((IMG_H, IMG_W), dtype=np.float32)
    raw_mask[int(IMG_H * 0.10):int(IMG_H * 0.90), 150:250] = 0.9  # soft mask, well above the 0.5 threshold

    good_landmarks = [Landmark(x=0.5, y=0.5, z=0.0, visibility=1.0) for _ in range(33)]
    good_landmarks[0] = Landmark(x=0.5, y=0.08, z=0.0, visibility=1.0)  # nose
    good_landmarks[11] = Landmark(x=0.40, y=0.20, z=0.0, visibility=1.0)  # left shoulder
    good_landmarks[12] = Landmark(x=0.60, y=0.20, z=0.0, visibility=1.0)  # right shoulder
    good_landmarks[23] = Landmark(x=0.45, y=0.50, z=0.0, visibility=1.0)  # left hip
    good_landmarks[24] = Landmark(x=0.55, y=0.50, z=0.0, visibility=1.0)  # right hip
    for i in (27, 28, 29, 30, 31, 32):
        good_landmarks[i] = Landmark(x=0.5, y=0.90, z=0.0, visibility=1.0)

    monkeypatch.setattr("backend.api.sizing.get_landmarks_and_mask_heavy", lambda frame: (good_landmarks, raw_mask))

    session = MeasurementSession(front=ViewCapture("front", CONFIG), height_cm=175)
    blank = np.zeros((IMG_H, IMG_W, 3), dtype=np.uint8)
    _, encoded = cv2.imencode(".jpg", blank)

    response = handle_measurement_frame(session, encoded.tobytes(), CONFIG)

    assert response["accepted_count"] == 1
    stored_mask = session.front.accepted[0][1]
    assert stored_mask.dtype == np.uint8
    assert set(np.unique(stored_mask).tolist()) <= {0, 255}  # cleaned binary, not the raw 0.9 soft values


def test_ws_rejects_an_out_of_range_height_and_closes():
    """Review Focus: height input outside the valid range reaching the WS
    endpoint must be rejected with a clear error and the socket closed --
    exercised here at the real WS route, not just validate_height_cm's
    unit test."""
    client = TestClient(_measure_app())
    with client.websocket_connect(f"/ws/measure?height_cm={CONFIG['height_cm_max'] + 1}") as ws:
        response = ws.receive_json()
        assert response["state"] == "error"

        with pytest.raises(Exception):
            ws.receive_json()  # server must have closed


def test_ws_reports_waiting_for_body_and_stays_open_when_no_person_is_present():
    """Review Focus: a frame with no detectable person must report
    state == "waiting_for_body" and keep the connection open (never
    raise/500) -- exercised at the real WS route with a real blank frame,
    not just at the ViewCapture unit level."""
    blank = np.zeros((480, 640, 3), dtype=np.uint8)
    _, encoded = cv2.imencode(".jpg", blank)
    message = base64.b64encode(encoded.tobytes()).decode("ascii")

    client = TestClient(_measure_app())
    with client.websocket_connect("/ws/measure?height_cm=175") as ws:
        ws.send_text(message)
        first = ws.receive_json()
        assert first["state"] == "waiting_for_body"

        ws.send_text(message)  # connection must still be open
        second = ws.receive_json()
        assert second["state"] == "waiting_for_body"


def test_ws_closes_the_connection_after_a_successful_result(monkeypatch):
    """Security-review finding: once both views are done and the pipeline
    succeeds, the route kept looping -- every further message re-ran the
    full pipeline over all 60 accepted frames with no limit (a client
    doesn't have to close just because it got its result). The route must
    close the connection once it has sent a final result, the same way it
    already does for a timeout."""
    monkeypatch.setattr(
        "backend.api.sizing.handle_measurement_frame",
        lambda session, frame_bytes, config: {"chest_cm": 90.0, "waist_cm": 80.0, "hip_cm": 95.0},
    )

    client = TestClient(_measure_app())
    with client.websocket_connect("/ws/measure?height_cm=175") as ws:
        ws.send_text("aXJyZWxldmFudA==")  # irrelevant -- handle_measurement_frame is mocked
        result = ws.receive_json()
        assert result["chest_cm"] == 90.0

        with pytest.raises(Exception):
            ws.receive_json()  # server must have closed after the final result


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
