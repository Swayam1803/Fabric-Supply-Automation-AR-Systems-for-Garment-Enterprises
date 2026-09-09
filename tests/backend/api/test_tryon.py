from pathlib import Path

import cv2
import numpy as np

from backend.api.tryon import composite_frame

FIXTURE_PATH = Path(__file__).resolve().parents[3] / "tests" / "fixtures" / "sample_person.jpg"
GARMENT_PATH = Path(__file__).resolve().parents[3] / "tests" / "fixtures" / "garment_shirt.png"


def _decode(jpeg_bytes: bytes):
    return cv2.imdecode(np.frombuffer(jpeg_bytes, dtype=np.uint8), cv2.IMREAD_COLOR)


def _garment():
    from backend.tryon.overlay import GARMENT_ANCHORS

    image = cv2.imread(str(GARMENT_PATH), cv2.IMREAD_UNCHANGED)
    return image, GARMENT_ANCHORS


def test_composites_garment_onto_a_detected_person():
    frame_bytes, tracking = composite_frame(FIXTURE_PATH.read_bytes(), _garment())

    assert tracking is True
    decoded = _decode(frame_bytes)
    assert decoded is not None
    assert decoded.shape[2] == 3  # still a plain JPEG frame, garment alpha-composited in


def test_no_garment_still_reports_tracking():
    frame_bytes, tracking = composite_frame(FIXTURE_PATH.read_bytes(), None)

    assert tracking is True
    assert _decode(frame_bytes) is not None


def test_undecodable_bytes_returns_input_unchanged_and_not_tracking():
    frame_bytes, tracking = composite_frame(b"not a jpeg", _garment())

    assert tracking is False
    assert frame_bytes == b"not a jpeg"
