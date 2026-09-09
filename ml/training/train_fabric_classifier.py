"""Transfer-learning fine-tune of pretrained MobileNetV2 on the fabric_dataset
built by prepare_fabric_data.py. CPU-only, small dataset -- frozen backbone,
few epochs. Run: python -m ml.training.train_fabric_classifier
"""

import logging
from pathlib import Path

import torch
from torch import nn, optim
from torch.utils.data import DataLoader
from torchvision import datasets, models, transforms

from backend.fabric_ml.classifier import CLASSES

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

DATASET_DIR = Path(__file__).resolve().parents[2] / "ml" / "models" / "fabric_dataset"
CHECKPOINT_PATH = Path(__file__).resolve().parents[2] / "ml" / "models" / "fabric_classifier_v1.pt"
EPOCHS = 8
BATCH_SIZE = 16

_TRANSFORM = transforms.Compose(
    [
        transforms.Resize((224, 224)),
        transforms.ToTensor(),
        transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225]),
    ]
)


def build_model() -> nn.Module:
    model = models.mobilenet_v2(weights=models.MobileNet_V2_Weights.IMAGENET1K_V1)
    for param in model.features.parameters():
        param.requires_grad = False
    model.classifier[1] = nn.Linear(model.last_channel, len(CLASSES))
    return model


def train() -> None:
    train_dir = DATASET_DIR / "train"
    dataset = datasets.ImageFolder(train_dir, transform=_TRANSFORM)
    if dataset.classes != CLASSES:
        raise ValueError(
            f"train_dir class folders {dataset.classes} don't match expected {CLASSES} "
            "-- re-run prepare_fabric_data.py"
        )
    loader = DataLoader(dataset, batch_size=BATCH_SIZE, shuffle=True)

    model = build_model()
    model.train()
    criterion = nn.CrossEntropyLoss()
    optimizer = optim.Adam(model.classifier.parameters(), lr=1e-3)

    for epoch in range(EPOCHS):
        total_loss = 0.0
        for images, labels in loader:
            optimizer.zero_grad()
            loss = criterion(model(images), labels)
            loss.backward()
            optimizer.step()
            total_loss += loss.item()
        logger.info("epoch %d/%d loss=%.4f", epoch + 1, EPOCHS, total_loss / len(loader))

    CHECKPOINT_PATH.parent.mkdir(parents=True, exist_ok=True)
    torch.save(model.state_dict(), CHECKPOINT_PATH)
    logger.info("saved checkpoint to %s", CHECKPOINT_PATH)


if __name__ == "__main__":
    train()
