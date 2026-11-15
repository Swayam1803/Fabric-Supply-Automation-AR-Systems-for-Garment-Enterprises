"""Manual verification for Module 3. Run with:

    python -m backend.reconstruction_3d.visualize

Renders the normalized 3D skeleton for the sample fixture image and saves a
screenshot as evidence for the report.
"""
from pathlib import Path

import cv2
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from backend.pose.estimator import get_landmarks
from backend.reconstruction_3d.skeleton import get_3d_skeleton

FIXTURE = Path(__file__).resolve().parents[2] / "tests" / "fixtures" / "sample_person.jpg"
SCREENSHOT = Path(__file__).resolve().parents[2] / "docs" / "phase-logs" / "phase2_screenshot.png"


def main() -> None:
    frame = cv2.imread(str(FIXTURE))
    landmarks = get_landmarks(frame)
    if not landmarks:
        raise RuntimeError(f"No person detected in {FIXTURE}")

    skeleton = get_3d_skeleton(landmarks)
    xs, ys, zs = zip(*skeleton.joints)

    fig = plt.figure(figsize=(6, 8))
    ax = fig.add_subplot(projection="3d")
    # Image-space y grows downward; flip it so the figure stands upright.
    for i, j in skeleton.connections:
        ax.plot([xs[i], xs[j]], [-ys[i], -ys[j]], [zs[i], zs[j]], c="tab:blue")
    ax.scatter(xs, [-y for y in ys], zs, c="tab:red", s=15)
    ax.set_title("Phase 2 — normalized 3D skeleton (sample_person.jpg)")
    # z is depth, so a top-down view (looking straight down the z-axis) gives
    # a front-on view of the body in the x/y plane.
    ax.view_init(elev=90, azim=-90)
    ax.set_box_aspect((max(xs) - min(xs), max(-y for y in ys) - min(-y for y in ys), 1))

    SCREENSHOT.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(SCREENSHOT)
    print(f"Saved screenshot to {SCREENSHOT}")


if __name__ == "__main__":
    main()
