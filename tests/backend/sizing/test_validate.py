from backend.sizing.validate import validate_measurements

CONFIG = {
    "plausible_ranges_cm": {
        "chest_cm": [60, 160],
        "waist_cm": [50, 150],
        "hip_cm": [70, 170],
        "neck_cm": [25, 55],
        "shoulder_cm": [30, 60],
    },
}


def test_validate_passes_a_plausible_set():
    measurements = {
        "chest_cm": 100.0, "waist_cm": 85.0, "hip_cm": 100.0,
        "chest_width_cm": 50.0, "chest_depth_cm": 25.0,
        "left_arm_cm": 60.0, "right_arm_cm": 61.0,
    }

    assert validate_measurements(measurements, CONFIG) == []


def test_validate_flags_a_value_outside_its_plausible_range():
    measurements = {"chest_cm": 300.0}

    problems = validate_measurements(measurements, CONFIG)

    assert any("chest_cm" in p for p in problems)


def test_validate_flags_depth_not_smaller_than_width():
    measurements = {"chest_width_cm": 40.0, "chest_depth_cm": 45.0}

    problems = validate_measurements(measurements, CONFIG)

    assert any("depth" in p for p in problems)


def test_validate_flags_waist_too_close_to_or_larger_than_chest():
    measurements = {"chest_cm": 90.0, "waist_cm": 130.0}  # > 1.3x chest

    problems = validate_measurements(measurements, CONFIG)

    assert any("waist" in p for p in problems)


def test_validate_flags_asymmetric_arm_lengths():
    measurements = {"left_arm_cm": 60.0, "right_arm_cm": 80.0}

    problems = validate_measurements(measurements, CONFIG)

    assert any("arm" in p for p in problems)
