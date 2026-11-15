import io
import logging
from pathlib import Path

import numpy as np
import onnxruntime as ort
from PIL import Image

logger = logging.getLogger(__name__)

CLASSES = ["cotton", "denim", "polyester", "silk", "stretch"]  # alphabetical -- must match torchvision.datasets.ImageFolder's class_to_idx order

MODEL_PATH = Path(__file__).resolve().parents[2] / "ml" / "models" / "fabric_classifier_v1_quant.onnx"

# MobileNetV2 was pretrained on ImageNet with this normalization; inference
# must match it or predictions are meaningless.
_IMAGENET_MEAN = np.array([0.485, 0.456, 0.406], dtype=np.float32)
_IMAGENET_STD = np.array([0.229, 0.224, 0.225], dtype=np.float32)

# Lazy — MODEL_PATH is a gitignored artifact produced by ml/training/, not
# present on a fresh checkout, so importing this module must not require it.
_session: ort.InferenceSession | None = None


def _get_session() -> ort.InferenceSession:
    global _session
    if _session is None:
        _session = ort.InferenceSession(str(MODEL_PATH), providers=["CPUExecutionProvider"])
    return _session


def _preprocess(image_bytes: bytes) -> np.ndarray:
    image = Image.open(io.BytesIO(image_bytes)).convert("RGB").resize((224, 224))
    arr = (np.asarray(image, dtype=np.float32) / 255.0 - _IMAGENET_MEAN) / _IMAGENET_STD
    return arr.transpose(2, 0, 1)[np.newaxis, ...].astype(np.float32)  # NCHW


def classify_fabric(image_bytes: bytes) -> dict:
    """Classify a fabric image. Returns {"label": str, "confidence": float}."""
    session = _get_session()
    input_name = session.get_inputs()[0].name
    logits = session.run(None, {input_name: _preprocess(image_bytes)})[0][0]
    probs = np.exp(logits - logits.max())
    probs /= probs.sum()
    idx = int(np.argmax(probs))
    return {"label": CLASSES[idx], "confidence": float(probs[idx])}
