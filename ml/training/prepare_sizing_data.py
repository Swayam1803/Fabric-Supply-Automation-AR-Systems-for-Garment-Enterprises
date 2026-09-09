"""Generate a synthetic (chest/waist/hip) -> size dataset for the sizing ML
confidence layer.

No real fit-outcome dataset exists under this project's constraints (no paid
API, no hardware, no return-rate data) -- this is explicitly synthetic, not
real measurements, documented in docs/phase-logs/phase5-plan.md. Samples are
drawn from a Gaussian around each size band's center (with boundary overlap
noise so the classes aren't trivially separable), then labeled by the same
rule-based chart used in backend/sizing/rules.py.

Run: python -m ml.training.prepare_sizing_data
"""

import csv
import random
from pathlib import Path

from backend.sizing.rules import CHART, recommend_size_rule_based

OUTPUT_PATH = Path(__file__).resolve().parents[2] / "ml" / "models" / "sizing_dataset.csv"

SAMPLES_PER_SIZE = 200
BAND_STD_CM = 4.0  # spread within/across a band -- creates boundary overlap on purpose
SEED = 42


def _band_center(size: str) -> float:
    lower = 0.0
    for band_size, upper in CHART:
        if band_size == size:
            return lower if upper == float("inf") else (lower + upper) / 2
        lower = upper
    raise ValueError(size)


def prepare() -> None:
    rng = random.Random(SEED)
    rows = []

    for size, _ in CHART:
        center = _band_center(size) if size != "XXL" else _band_center("XL") + 12  # anchor the open-ended top band
        for _ in range(SAMPLES_PER_SIZE):
            chest = max(60.0, rng.gauss(center, BAND_STD_CM))
            waist = chest - rng.uniform(8, 14)  # typical chest-waist drop, plus noise
            hip = chest + rng.uniform(-2, 4)
            label = recommend_size_rule_based(chest, waist, hip)["size"]
            rows.append((chest, waist, hip, label))

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    with OUTPUT_PATH.open("w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["chest_cm", "waist_cm", "hip_cm", "size"])
        writer.writerows(rows)

    print(f"Wrote {len(rows)} synthetic samples to {OUTPUT_PATH}")


if __name__ == "__main__":
    prepare()
