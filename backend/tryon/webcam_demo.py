"""Manual verification script for Stage 3a — run on a machine with a webcam.

    python -m backend.tryon.webcam_demo

Shows the live feed with the garment overlaid on the torso. Press 's' to save
a screenshot to docs/phase-logs/phase3a_screenshot.png, 'q' to quit.
"""

from pathlib import Path

import cv2

from backend.pose.estimator import get_landmarks
from backend.tryon.overlay import warp_garment

GARMENT_PATH = Path(__file__).resolve().parents[2] / "tests" / "fixtures" / "garment_shirt.png"
SCREENSHOT_PATH = Path(__file__).resolve().parents[2] / "docs" / "phase-logs" / "phase3a_screenshot.png"


def main() -> None:
    garment = cv2.imread(str(GARMENT_PATH), cv2.IMREAD_UNCHANGED)
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        raise RuntimeError("Could not open webcam (device 0)")

    try:
        while True:
            ok, frame = cap.read()
            if not ok:
                break

            landmarks = get_landmarks(frame)
            output = warp_garment(frame, landmarks, garment)
            cv2.imshow("Phase 3a - 2D Garment Overlay (q=quit, s=save)", output)

            key = cv2.waitKey(1) & 0xFF
            if key == ord("q"):
                break
            if key == ord("s"):
                cv2.imwrite(str(SCREENSHOT_PATH), output)
                print(f"Saved screenshot to {SCREENSHOT_PATH}")
    finally:
        cap.release()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
