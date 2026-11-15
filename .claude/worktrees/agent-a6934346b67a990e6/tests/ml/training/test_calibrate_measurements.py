import pytest

from ml.training.calibrate_measurements import compute_errors, fit_correction_factor


def test_compute_errors_reports_zero_for_a_perfect_prediction():
    errors = compute_errors(tape_values={"chest_cm": 100.0}, predicted_values={"chest_cm": 100.0})

    assert errors["chest_cm"]["mae"] == 0.0
    assert errors["chest_cm"]["pct_error"] == 0.0


def test_compute_errors_reports_the_actual_discrepancy():
    errors = compute_errors(tape_values={"chest_cm": 100.0}, predicted_values={"chest_cm": 110.0})

    assert errors["chest_cm"]["mae"] == pytest.approx(10.0)
    assert errors["chest_cm"]["mean_error"] == pytest.approx(10.0)  # predicted(110) - tape(100): positive = over-predicts
    assert errors["chest_cm"]["pct_error"] == pytest.approx(10.0)


def test_fit_correction_factor_recovers_a_known_scale_error():
    tape = [100.0, 90.0, 110.0]
    predicted = [v * 1.1 for v in tape]  # a consistent 10% over-prediction

    factor = fit_correction_factor(tape, predicted)

    assert factor == pytest.approx(1 / 1.1, rel=1e-6)
