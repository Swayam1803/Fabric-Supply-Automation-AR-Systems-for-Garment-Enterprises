"""Plausibility checks run on the final aggregated measurement set before
the pipeline returns it. Never raises -- returns a list of human-readable
problem strings (empty = everything passed)."""


def validate_measurements(measurements: dict, config: dict) -> list[str]:
    problems: list[str] = []

    for key, (low, high) in config["plausible_ranges_cm"].items():
        if key in measurements and not (low <= measurements[key] <= high):
            problems.append(f"{key}={measurements[key]:.1f} is outside the plausible {low}-{high}cm range")

    if "chest_width_cm" in measurements and "chest_depth_cm" in measurements:
        if measurements["chest_depth_cm"] >= measurements["chest_width_cm"]:
            problems.append("chest depth should be smaller than chest width")

    if "waist_cm" in measurements and "chest_cm" in measurements:
        if measurements["waist_cm"] > measurements["chest_cm"] * 1.3:
            problems.append("waist is implausibly large relative to chest (>1.3x)")

    if "hip_cm" in measurements and "waist_cm" in measurements:
        if measurements["hip_cm"] < measurements["waist_cm"] * 0.8:
            problems.append("hip is implausibly small relative to waist (<0.8x)")

    if "left_arm_cm" in measurements and "right_arm_cm" in measurements:
        left, right = measurements["left_arm_cm"], measurements["right_arm_cm"]
        if max(left, right) > 0 and abs(left - right) > 0.1 * max(left, right):
            problems.append("left/right arm lengths differ by more than 10%")

    return problems
