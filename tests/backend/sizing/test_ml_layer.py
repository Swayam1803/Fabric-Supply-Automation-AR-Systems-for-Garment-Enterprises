from backend.sizing.ml_layer import predict_size_probabilities
from backend.sizing.rules import SIZES


def test_predict_size_probabilities_returns_a_distribution_over_sizes():
    probabilities = predict_size_probabilities(98, 88, 99)
    assert probabilities is not None, "no trained model artifact found -- run `python -m ml.training.train_sizing_model` first"
    assert set(probabilities) <= set(SIZES)
    assert abs(sum(probabilities.values()) - 1.0) < 1e-6
    assert all(0.0 <= p <= 1.0 for p in probabilities.values())


def test_predict_size_probabilities_fills_in_missing_waist_and_hip():
    probabilities = predict_size_probabilities(98, None, None)
    assert probabilities is not None
