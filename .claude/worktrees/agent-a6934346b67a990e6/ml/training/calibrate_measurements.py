"""Offline calibration tool: compares the measurement pipeline's output
against tape-measured ground truth and suggests corrected
`correction_factors` for backend/sizing/measurement_config.json.

Usage: python -m ml.training.calibrate_measurements <tape_csv> <captures_dir>

`tape_csv` columns: name, height, chest, waist, hip, neck, shoulder, sleeve, inseam
`captures_dir` holds one `<name>.json` per row, each the pipeline's
run_measurement_pipeline() output for that person's captured frames (see
backend/sizing/debug_captures/ -- this script never touches the DB).
"""
import csv
import json
import sys
from pathlib import Path

CONFIG_PATH = Path(__file__).resolve().parents[2] / "backend" / "sizing" / "measurement_config.json"


def compute_errors(tape_values: dict, predicted_values: dict) -> dict:
    """Returns {key: {mae, mean_error, pct_error}} for every key present in
    both dicts. `mean_error` is signed (predicted - tape, so positive means
    the pipeline over-predicts); `mae`/`pct_error` are unsigned magnitudes.
    """
    errors = {}
    for key, tape_value in tape_values.items():
        if key not in predicted_values or tape_value == 0:
            continue
        predicted_value = predicted_values[key]
        signed = predicted_value - tape_value
        errors[key] = {
            "mae": abs(signed),
            "mean_error": signed,
            "pct_error": abs(signed) / tape_value * 100,
        }
    return errors


def fit_correction_factor(tape_values: list[float], predicted_values: list[float]) -> float:
    """Least-squares correction factor: factor = sum(tape*pred) / sum(pred^2),
    the scalar that best maps `predicted_values` onto `tape_values`.
    """
    numerator = sum(t * p for t, p in zip(tape_values, predicted_values))
    denominator = sum(p * p for p in predicted_values)
    return numerator / denominator if denominator else 1.0


def main(tape_csv_path: str, captures_dir: str) -> None:
    rows = list(csv.DictReader(Path(tape_csv_path).open()))
    measurement_keys = ["chest_cm", "waist_cm", "hip_cm", "neck_cm", "shoulder_cm", "sleeve_cm", "inseam_cm"]

    all_tape: dict[str, list[float]] = {k: [] for k in measurement_keys}
    all_predicted: dict[str, list[float]] = {k: [] for k in measurement_keys}
    per_person_errors = []

    for row in rows:
        name = row["name"]
        predicted = json.loads((Path(captures_dir) / f"{name}.json").read_text())
        tape = {f"{col}_cm": float(row[col]) for col in ("chest", "waist", "hip", "neck", "shoulder", "sleeve", "inseam") if row.get(col)}

        per_person_errors.append((name, compute_errors(tape, predicted)))
        for key in measurement_keys:
            if key in tape and key in predicted:
                all_tape[key].append(tape[key])
                all_predicted[key].append(predicted[key])

    print(f"{'measurement':<12} {'mean MAE (cm)':>14} {'mean % error':>14}")
    suggested_factors = {}
    for key in measurement_keys:
        if not all_tape[key]:
            continue
        maes = [compute_errors({key: t}, {key: p})[key]["mae"] for t, p in zip(all_tape[key], all_predicted[key])]
        pct_errors = [compute_errors({key: t}, {key: p})[key]["pct_error"] for t, p in zip(all_tape[key], all_predicted[key])]
        print(f"{key:<12} {sum(maes) / len(maes):>14.2f} {sum(pct_errors) / len(pct_errors):>14.2f}")
        suggested_factors[key.replace("_cm", "_factor")] = round(fit_correction_factor(all_tape[key], all_predicted[key]), 4)

    print("\nSuggested correction_factors:", suggested_factors)
    answer = input(f"\nWrite these into {CONFIG_PATH}? [y/N] ")
    if answer.strip().lower() == "y":
        config = json.loads(CONFIG_PATH.read_text())
        config["correction_factors"].update(suggested_factors)
        CONFIG_PATH.write_text(json.dumps(config, indent=2))
        print("Written.")
    else:
        print("Not written.")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print(__doc__)
        sys.exit(1)
    main(sys.argv[1], sys.argv[2])
