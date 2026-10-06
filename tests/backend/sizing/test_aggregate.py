from backend.sizing.aggregate import aggregate_frames


def test_aggregate_frames_drops_an_obvious_outlier():
    frames = [{"chest_cm": v} for v in [90.0, 91.0, 89.5, 90.5, 200.0]]  # 200 is the outlier

    aggregated, surviving = aggregate_frames(frames, mad_outlier_multiplier=3.0)

    assert aggregated["chest_cm"] == 90.25  # median of the 4 survivors [90.0, 91.0, 89.5, 90.5]
    assert surviving == 4


def test_aggregate_frames_handles_all_identical_values_without_dividing_by_zero():
    frames = [{"waist_cm": 80.0} for _ in range(10)]

    aggregated, surviving = aggregate_frames(frames, mad_outlier_multiplier=3.0)

    assert aggregated["waist_cm"] == 80.0
    assert surviving == 10


def test_aggregate_frames_handles_multiple_keys_independently():
    frames = [
        {"chest_cm": 90.0, "waist_cm": 70.0},
        {"chest_cm": 91.0, "waist_cm": 71.0},
        {"chest_cm": 89.0, "waist_cm": 500.0},  # outlier only in waist_cm
    ]

    aggregated, surviving = aggregate_frames(frames, mad_outlier_multiplier=1.0)

    assert aggregated["chest_cm"] == 90.0
    assert aggregated["waist_cm"] == 70.5  # median of the 2 survivors [70.0, 71.0]
    assert surviving == 2  # waist_cm's outlier removal leaves the fewest survivors
