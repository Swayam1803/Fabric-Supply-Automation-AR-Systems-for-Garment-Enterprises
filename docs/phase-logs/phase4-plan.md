# Phase 4 Plan — Fabric Classification ML (Module 5)

## Architecture change (already approved — see 01_ARCHITECTURE.md)
`01_ARCHITECTURE.md` specified TensorFlow Lite, but neither `tensorflow`,
`tensorflow-cpu`, nor `tflite-runtime` publish wheels for this machine's
Python 3.14 (confirmed via `pip index versions` — same class of gap as
Phase 2's Open3D issue). `torch`+`torchvision` and `onnxruntime` resolve
cleanly. Swapped to: train with `torchvision`'s pretrained MobileNetV2,
export + quantize to ONNX, serve inference with the lightweight
`onnxruntime` package. Already updated in `01_ARCHITECTURE.md`'s tech table
and model-artifact naming convention. New deps to add to `requirements.txt`:
`torch`, `torchvision` (training-only, not needed at inference time),
`onnx`, `onnxruntime`.

## Dataset (revised — see session log for why)
**Original choice, TextileNet, ruled out:** its download links reported
14.5GB for a single partition (confirmed via a `Range` HEAD request) — far
too large for this machine's 21GB free disk and the phase's "small dataset"
intent, and its `.tar.gz` format isn't range-extractable, so there was no
way to cherry-pick just 5 classes cheaply. Downloads were stopped before
filling the disk. Flagged to the user, who approved switching datasets.

**Source: Describable Textures Dataset (DTD)**
(`https://www.robots.ox.ac.uk/~vgg/data/dtd/`, Cimpoi et al., CVPR 2014),
research-use license, direct HTTP download, no auth, **625MB total** — a
size that actually matches "small". DTD labels images by *visual texture
pattern* (47 classes: banded, woven, knitted, crosshatched, etc.), not by
fiber/material content, so there is no exact match for
cotton/polyester/silk/denim/stretch. This is an **explicit, documented
approximation**, not real fiber classification — mapped by the closest
structural/visual analogue:
- `stretch` → `knitted` (stretch fabrics are predominantly knit constructions — the strongest of these 5 mappings)
- `denim` → `crosshatched` (denim's diagonal twill weave visually reads as a crosshatch pattern)
- `cotton` → `woven` (cotton is very commonly a plain-weave fabric — generic but reasonable)
- `polyester` → `meshed` (technical/synthetic mesh look — weak proxy)
- `silk` → `smeared` (glossy, streaky sheen — weak proxy)

Class folder names get verified against the actual extracted archive contents
before being hardcoded (not assumed from memory). This mapping and its
weakness (especially `polyester`/`silk`) will be called out explicitly in the
report as a known limitation of using a public texture-pattern dataset in
place of a fiber-labeled one, which doesn't exist at a small download size.

Subsampling stays as planned: ~100–150 images per class for train, a
held-out ~20% per class for a real (not invented) accuracy number.

## Build

1. `ml/training/prepare_fabric_data.py` — downloads/extracts the two
   TextileNet partitions (or reads them if manually placed under
   `ml/models/raw_textilenet/`, gitignored), pulls out the 5 target classes,
   does a stratified train/test split, writes them into
   `ml/models/fabric_dataset/{train,test}/<class>/*.jpg`.
2. `ml/training/train_fabric_classifier.py` — loads pretrained
   `torchvision.models.mobilenet_v2`, freezes the feature backbone, replaces
   the classifier head with a 5-way output, fine-tunes on the train split
   (CPU, small batch size, few epochs — this is transfer learning, not
   training from scratch). Saves the trained model.
3. `ml/training/export_onnx.py` — exports the fine-tuned model to
   `ml/models/fabric_classifier_v1.onnx` and quantizes it (dynamic
   quantization via `onnxruntime.quantization.quantize_dynamic`) to
   `ml/models/fabric_classifier_v1_quant.onnx`.
4. `ml/training/evaluate_fabric_classifier.py` — runs the quantized ONNX
   model (via `onnxruntime.InferenceSession`) against the held-out test
   split, computes real accuracy (and per-class confusion), writes the
   numbers to `benchmarks/results/fabric_classifier_accuracy.json`.
5. `backend/fabric_ml/classifier.py` — `classify_fabric(image_bytes) ->
   dict(label, confidence)`: decodes the image (reusing `cv2`/`PIL`, already
   a dependency via existing packages), preprocesses to MobileNetV2's
   expected input (resize/normalize), runs the same quantized ONNX model via
   `onnxruntime.InferenceSession`, returns the top class + softmax
   confidence. No torch import here — inference only needs `onnxruntime`.
6. `backend/api/fabric.py` — `POST /classify-fabric`: accepts an uploaded
   image file, calls `classify_fabric`, returns `{label, confidence}`.
   Registered in `backend/api/__init__.py`.

## Files
- New: `ml/training/prepare_fabric_data.py`, `train_fabric_classifier.py`,
  `export_onnx.py`, `evaluate_fabric_classifier.py`
- New (gitignored, per `01_ARCHITECTURE.md`'s `ml/models/`): raw/prepared
  dataset, `fabric_classifier_v1.onnx`, `fabric_classifier_v1_quant.onnx`
- New: `backend/fabric_ml/__init__.py`, `backend/fabric_ml/classifier.py`
- New: `backend/api/fabric.py`
- Touched: `backend/api/__init__.py` (register the new router)
- Touched: `requirements.txt` (add `torch`, `torchvision`, `onnx`, `onnxruntime`)
- New: `benchmarks/results/fabric_classifier_accuracy.json`
- New tests: `tests/backend/fabric_ml/test_classifier.py` — runs the actual
  quantized ONNX model against a couple of `tests/fixtures/` sample images
  per class (small fixtures, checked in) and asserts a dict with the
  expected keys and a label in the 5-class set comes back; no live network
  or GPU needed to run the test suite.

## Verification
- `pytest tests/` passes, including the new fabric_ml test.
- `python -m ml.training.evaluate_fabric_classifier` run for real, output
  saved to `benchmarks/results/` — this is the "real accuracy number,"
  whatever it turns out to be (explicitly not fabricated, and reported even
  if it's mediocre given the small CPU-trained dataset).
- Manual: boot `uvicorn backend.main:app`, POST at least 5 sample images
  spanning multiple classes to `/classify-fabric` (via `httpx`/curl), confirm
  each returns a label + confidence and log the request/response pairs as
  evidence.

## Exit criteria this satisfies (from `03_PHASES.md`)
- [ ] Real accuracy number recorded in `benchmarks/results/`
- [ ] Endpoint tested with at least 5 sample images across classes
