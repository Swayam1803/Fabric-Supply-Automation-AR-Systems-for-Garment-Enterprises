"""Build ml/models/fabric_dataset/{train,test}/<class>/ from the raw DTD
(Describable Textures Dataset) archive.

DTD labels images by visual texture pattern, not fiber content -- there is
no small public dataset labeled directly as cotton/polyester/silk/denim/
stretch, so each of our 5 classes is mapped to the closest DTD texture
analogue (documented in docs/phase-logs/phase4-plan.md). This is an
explicit approximation, not real fiber classification.

Run: python -m ml.training.prepare_fabric_data
"""

import logging
import random
import shutil
from pathlib import Path

from backend.fabric_ml.classifier import CLASSES

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

RAW_IMAGES_DIR = Path(__file__).resolve().parents[2] / "ml" / "models" / "raw_dtd" / "dtd" / "images"
OUTPUT_DIR = Path(__file__).resolve().parents[2] / "ml" / "models" / "fabric_dataset"

# our fabric class -> closest DTD texture class (approximation, see plan doc)
CLASS_TO_DTD = {
    "cotton": "woven",
    "denim": "crosshatched",
    "polyester": "meshed",
    "silk": "smeared",
    "stretch": "knitted",
}

IMAGES_PER_CLASS = 150
TEST_FRACTION = 0.2
SEED = 42


def prepare() -> None:
    assert set(CLASS_TO_DTD) == set(CLASSES), "CLASS_TO_DTD must cover every class in CLASSES"
    rng = random.Random(SEED)

    if OUTPUT_DIR.exists():
        shutil.rmtree(OUTPUT_DIR)

    for fabric_class, dtd_class in CLASS_TO_DTD.items():
        src_dir = RAW_IMAGES_DIR / dtd_class
        if not src_dir.is_dir():
            raise FileNotFoundError(
                f"Expected DTD class folder not found: {src_dir}. "
                "Extract dtd-r1.0.1.tar.gz into ml/models/raw_dtd/ first."
            )
        images = sorted(src_dir.glob("*.jpg"))
        rng.shuffle(images)
        images = images[:IMAGES_PER_CLASS]
        split_idx = int(len(images) * (1 - TEST_FRACTION))
        train_images, test_images = images[:split_idx], images[split_idx:]

        for split_name, split_images in [("train", train_images), ("test", test_images)]:
            dest_dir = OUTPUT_DIR / split_name / fabric_class
            dest_dir.mkdir(parents=True, exist_ok=True)
            for image_path in split_images:
                shutil.copy(image_path, dest_dir / image_path.name)

        logger.info(
            "%s (DTD '%s'): %d train, %d test", fabric_class, dtd_class, len(train_images), len(test_images)
        )


if __name__ == "__main__":
    prepare()
