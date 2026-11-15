"""ML confidence layer on top of the rule-based baseline. Optional -- the
rule-based baseline in rules.py works standalone without this module.

Trained on synthetic data (ml/training/prepare_sizing_data.py) -- see
docs/phase-logs/phase5-plan.md.
"""

import pickle
from pathlib import Path

MODEL_PATH = Path(__file__).resolve().parents[2] / "ml" / "models" / "sizing_model.pkl"

# Lazy -- MODEL_PATH is a gitignored artifact produced by ml/training/, not
# present on a fresh checkout, so importing this module must not require it.
_model = None
_load_attempted = False


def _get_model():
    global _model, _load_attempted
    if not _load_attempted:
        _load_attempted = True
        if MODEL_PATH.exists():
            # Safe: MODEL_PATH is produced locally by ml/training/train_sizing_model.py
            # from this repo's own synthetic dataset, gitignored, never fetched from a
            # network source or accepted as user input.
            with MODEL_PATH.open("rb") as f:
                _model = pickle.load(f)
    return _model


def predict_size_probabilities(chest_cm: float, waist_cm: float | None, hip_cm: float | None) -> dict[str, float] | None:
    """Returns {size: probability} from the trained model, or None if no model artifact exists."""
    model = _get_model()
    if model is None:
        return None

    waist = waist_cm if waist_cm is not None else chest_cm - 11  # median chest-waist drop used in synthetic data
    hip = hip_cm if hip_cm is not None else chest_cm + 1

    probs = model.predict_proba([[chest_cm, waist, hip]])[0]
    return dict(zip(model.classes_, (float(p) for p in probs)))
