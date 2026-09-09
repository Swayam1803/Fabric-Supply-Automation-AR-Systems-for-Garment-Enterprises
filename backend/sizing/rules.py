"""Rule-based size chart baseline -- works standalone, no ML dependency.

Chart is a generic chest-circumference convention commonly published by
apparel retailers for unisex tops (documented in docs/phase-logs/phase5-plan.md),
not measured or invented data.
"""

SIZES = ["XS", "S", "M", "L", "XL", "XXL"]

# (upper bound cm, exclusive) for each size, in order; last band has no upper bound
CHART = [
    ("XS", 86),
    ("S", 94),
    ("M", 102),
    ("L", 110),
    ("XL", 118),
    ("XXL", float("inf")),
]

STRETCH_SHIFT_CM = 2.0  # ponytail: flat heuristic, replace with a real stretch-% model if fabric ML ever outputs elasticity data


def recommend_size_rule_based(chest_cm: float, waist_cm: float | None = None, hip_cm: float | None = None, fabric_type: str | None = None) -> dict:
    """Returns {"size": str, "confidence": float}."""
    effective_chest = chest_cm - STRETCH_SHIFT_CM if fabric_type == "stretch" else chest_cm

    lower_bound = 0.0
    for size, upper_bound in CHART:
        if effective_chest < upper_bound:
            confidence = _band_confidence(effective_chest, lower_bound, upper_bound)
            return {"size": size, "confidence": confidence}
        lower_bound = upper_bound

    return {"size": CHART[-1][0], "confidence": 1.0}


def _band_confidence(value: float, lower_bound: float, upper_bound: float) -> float:
    """1.0 at band center, tapering to 0.6 at either edge. Not a real fit study."""
    if upper_bound == float("inf") or lower_bound == 0.0:
        return 1.0
    band_width = upper_bound - lower_bound
    center = lower_bound + band_width / 2
    distance_from_center = abs(value - center) / (band_width / 2)
    return max(0.6, 1.0 - 0.4 * distance_from_center)
