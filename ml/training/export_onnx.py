"""Export the fine-tuned checkpoint to ONNX and quantize it for CPU inference.
Run: python -m ml.training.export_onnx
"""

import logging
from pathlib import Path

import torch
from onnxruntime.quantization import QuantType, quantize_dynamic
from onnxruntime.quantization.shape_inference import quant_pre_process

from backend.fabric_ml.classifier import CLASSES
from ml.training.train_fabric_classifier import CHECKPOINT_PATH, build_model

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

ONNX_PATH = Path(__file__).resolve().parents[2] / "ml" / "models" / "fabric_classifier_v1.onnx"
PREPROCESSED_PATH = Path(__file__).resolve().parents[2] / "ml" / "models" / "fabric_classifier_v1_preproc.onnx"
QUANT_PATH = Path(__file__).resolve().parents[2] / "ml" / "models" / "fabric_classifier_v1_quant.onnx"


def export() -> None:
    model = build_model()
    model.load_state_dict(torch.load(CHECKPOINT_PATH, weights_only=True))
    model.eval()

    # Fixed batch size of 1: inference (classifier.py) only ever runs one
    # image at a time, so there's no need for a dynamic batch axis.
    dummy_input = torch.zeros(1, 3, 224, 224)
    torch.onnx.export(model, dummy_input, str(ONNX_PATH), input_names=["input"], output_names=["logits"])
    logger.info("exported ONNX model to %s", ONNX_PATH)

    # The dynamo-based exporter's shape metadata confuses quantize_dynamic's
    # shape inference directly -- ORT's own quant_pre_process step fixes it up
    # first (also what its own warning message points at).
    quant_pre_process(str(ONNX_PATH), str(PREPROCESSED_PATH))
    quantize_dynamic(str(PREPROCESSED_PATH), str(QUANT_PATH), weight_type=QuantType.QUInt8)
    logger.info("quantized model (%d classes: %s) saved to %s", len(CLASSES), CLASSES, QUANT_PATH)


if __name__ == "__main__":
    export()
