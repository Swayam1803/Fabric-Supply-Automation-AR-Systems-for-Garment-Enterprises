from dataclasses import dataclass, field

from backend.pose.estimator import Landmark

LEFT_SHOULDER, RIGHT_SHOULDER = 11, 12
LEFT_HIP, RIGHT_HIP = 23, 24

# MediaPipe's 33-point pose landmark topology. Hardcoded because the legacy
# `mp.solutions.pose.POSE_CONNECTIONS` doesn't exist in the Tasks API (mediapipe 1.0.0).
POSE_CONNECTIONS = [
    (0, 1), (1, 2), (2, 3), (3, 7), (0, 4), (4, 5), (5, 6), (6, 8),
    (9, 10), (11, 12), (11, 13), (13, 15), (15, 17), (15, 19), (15, 21), (17, 19),
    (12, 14), (14, 16), (16, 18), (16, 20), (16, 22), (18, 20), (11, 23), (12, 24),
    (23, 24), (23, 25), (24, 26), (25, 27), (26, 28), (27, 29), (28, 30), (27, 31),
    (28, 32), (29, 31), (30, 32),
]


@dataclass
class Skeleton3D:
    joints: list[tuple[float, float, float]]
    connections: list[tuple[int, int]] = field(default_factory=lambda: POSE_CONNECTIONS)


def get_3d_skeleton(landmarks: list[Landmark]) -> Skeleton3D:
    """Normalize raw landmarks into a body-centered, scale-invariant 3D skeleton.

    Origin is the hip midpoint; scale is the hip-to-shoulder (torso) length.
    Rotation is left as-is (no Procrustes alignment) — out of scope for the
    Phase 2 exit criteria, which only require consistent scale/origin.
    """
    if not landmarks:
        return Skeleton3D(joints=[])

    hip_mid = _midpoint(landmarks[LEFT_HIP], landmarks[RIGHT_HIP])
    shoulder_mid = _midpoint(landmarks[LEFT_SHOULDER], landmarks[RIGHT_SHOULDER])
    scale = _distance(hip_mid, shoulder_mid) or 1.0

    joints = [
        (
            (lm.x - hip_mid[0]) / scale,
            (lm.y - hip_mid[1]) / scale,
            (lm.z - hip_mid[2]) / scale,
        )
        for lm in landmarks
    ]
    return Skeleton3D(joints=joints)


def _midpoint(a: Landmark, b: Landmark) -> tuple[float, float, float]:
    return ((a.x + b.x) / 2, (a.y + b.y) / 2, (a.z + b.z) / 2)


def _distance(a: tuple[float, float, float], b: tuple[float, float, float]) -> float:
    return sum((a[i] - b[i]) ** 2 for i in range(3)) ** 0.5
