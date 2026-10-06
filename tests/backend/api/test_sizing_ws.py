from pathlib import Path

import numpy as np

from backend.api.sizing import MeasurementSession, handle_measurement_frame
from backend.pose.estimator import Landmark
from backend.sizing.capture_state import CaptureState, ViewCapture
from backend.sizing.pipeline import load_config

FIXTURE_PATH = Path(__file__).resolve().parents[3] / "tests" / "fixtures" / "sample_person.jpg"
CONFIG = load_config()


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
