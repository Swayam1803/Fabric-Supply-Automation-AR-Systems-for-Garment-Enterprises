from backend.sizing.rules import recommend_size_rule_based

# Hand-checked against the chart in backend/sizing/rules.py before asserting.
CASES = [
    (70, "XS"),   # well under 86
    (90, "S"),    # mid 86-94 band
    (98, "M"),    # mid 94-102 band
    (105, "L"),   # mid 102-110 band
    (114, "XL"),  # mid 110-118 band
    (125, "XXL"), # well over 118
]


def test_rule_based_hand_checked_measurement_sets():
    for chest_cm, expected_size in CASES:
        result = recommend_size_rule_based(chest_cm)
        assert result["size"] == expected_size, f"chest={chest_cm}: expected {expected_size}, got {result['size']}"
        assert 0.6 <= result["confidence"] <= 1.0


def test_boundary_measurement_gets_low_confidence():
    # 94 is the S/M boundary -- falls into M's band start, near its edge
    result = recommend_size_rule_based(94)
    assert result["size"] == "M"
    assert result["confidence"] < 0.7


def test_stretch_fabric_shifts_effective_chest_down():
    # 96cm chest is squarely M; with the 2cm stretch shift it's evaluated at 94 (M's lower edge)
    non_stretch = recommend_size_rule_based(96)
    stretch = recommend_size_rule_based(96, fabric_type="stretch")
    assert non_stretch["size"] == "M"
    assert stretch["size"] == "M"
    assert stretch["confidence"] < non_stretch["confidence"]
