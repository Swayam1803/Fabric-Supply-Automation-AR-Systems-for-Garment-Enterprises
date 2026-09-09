"""Train the sizing ML confidence layer on the synthetic dataset produced by
prepare_sizing_data.py. Prints real (not invented) held-out accuracy on the
synthetic split -- see docs/phase-logs/phase5-plan.md for why this data is
synthetic rather than real fit-outcome data.

Run: python -m ml.training.train_sizing_model
"""

import csv
import pickle
from pathlib import Path

from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split

DATASET_PATH = Path(__file__).resolve().parents[2] / "ml" / "models" / "sizing_dataset.csv"
MODEL_PATH = Path(__file__).resolve().parents[2] / "ml" / "models" / "sizing_model.pkl"
SEED = 42


def train() -> None:
    with DATASET_PATH.open(newline="") as f:
        rows = list(csv.DictReader(f))

    X = [[float(r["chest_cm"]), float(r["waist_cm"]), float(r["hip_cm"])] for r in rows]
    y = [r["size"] for r in rows]

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=SEED, stratify=y)

    model = RandomForestClassifier(n_estimators=100, random_state=SEED)
    model.fit(X_train, y_train)

    train_acc = model.score(X_train, y_train)
    test_acc = model.score(X_test, y_test)
    print(f"train accuracy: {train_acc:.3f}  held-out (synthetic) accuracy: {test_acc:.3f}")

    MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)
    with MODEL_PATH.open("wb") as f:
        pickle.dump(model, f)
    print(f"Saved model to {MODEL_PATH}")


if __name__ == "__main__":
    train()
