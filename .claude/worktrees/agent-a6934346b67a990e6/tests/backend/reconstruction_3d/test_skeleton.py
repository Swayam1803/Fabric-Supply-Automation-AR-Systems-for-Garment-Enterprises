from backend.pose.estimator import Landmark
from backend.reconstruction_3d.skeleton import get_3d_skeleton


def _make_landmarks(scale: float = 1.0, offset: float = 0.0) -> list[Landmark]:
    base = {i: (float(i), float(i) * 0.5, float(i) * 0.1) for i in range(33)}
    base[11] = (0.4, 0.3, 0.0)  # left shoulder
    base[12] = (0.6, 0.3, 0.0)  # right shoulder
    base[23] = (0.4, 0.6, 0.0)  # left hip
    base[24] = (0.6, 0.6, 0.0)  # right hip
    return [
        Landmark(
            x=base[i][0] * scale + offset,
            y=base[i][1] * scale + offset,
            z=base[i][2] * scale + offset,
            visibility=1.0,
        )
        for i in range(33)
    ]


def test_hip_midpoint_maps_to_origin():
    skeleton = get_3d_skeleton(_make_landmarks())
    hip_mid = tuple((a + b) / 2 for a, b in zip(skeleton.joints[23], skeleton.joints[24]))
    assert all(abs(v) < 1e-9 for v in hip_mid)


def test_scale_and_offset_invariance():
    baseline = get_3d_skeleton(_make_landmarks())
    scaled = get_3d_skeleton(_make_landmarks(scale=3.0, offset=5.0))
    for a, b in zip(baseline.joints, scaled.joints):
        assert all(abs(x - y) < 1e-6 for x, y in zip(a, b))


def test_empty_landmarks_returns_empty_skeleton():
    assert get_3d_skeleton([]).joints == []
