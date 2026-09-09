# Phase 5 Plan — Size Recommendation Engine (Module 6)

## Architecture gap found — needs your confirmation before I build

Module 6's spec (`02_MODULES.md`) says it "Depends on: Module 2 (measurements)"
but Module 2/3 don't actually produce real-world body measurements. What
exists today:
- `backend/pose/estimator.py` — raw MediaPipe landmarks, image-normalized
  (0..1) pixel-space coordinates, no unit of length.
- `backend/reconstruction_3d/skeleton.py` — those landmarks re-centered on
  the hip midpoint and scaled by torso length, i.e. **unitless ratios**, not
  centimeters.
- `/measure` (`backend/api/health.py`) is still an explicit stub from
  Phase 1 — no cm-based chest/waist/hip extraction has ever been built.

Converting pose landmarks into real cm measurements needs a scale reference
(e.g. user-entered height, or a known-size object in frame) to calibrate
pixels-to-cm — that calibration step doesn't exist anywhere in this codebase
and isn't listed as any module's deliverable in `02_MODULES.md`.

**Proposed scope for Phase 5:** `POST /recommend-size` takes body
measurements directly as numeric input (`chest_cm`, `waist_cm`, `hip_cm`,
optionally `height_cm`) rather than deriving them from the pose pipeline.
This matches the Phase 5 exit criteria exactly ("verified against a few
hand-checked measurement sets" — implies externally-supplied measurement
sets, not a live camera feed) and keeps Module 6 usable standalone per its
own Definition of Done. Wiring a real camera → cm-measurement path is a
separate, uncovered piece of work — I'll flag it as an open item for Phase 7
(frontend integration) rather than quietly building it into this phase.

If you'd rather I build the pixel-to-cm calibration step now instead, tell
me and I'll replan — it's a materially bigger task (needs a calibration
strategy + its own accuracy check) and would push into Module 2/3 territory.

## Rule-based baseline (`backend/sizing/rules.py`)
Standard XS–XXL chest-circumference chart (cm), the generic convention
apparel retailers commonly publish for unisex tops — documented inline as a
generic reference chart, not measured or invented data:

| Size | Chest (cm) |
|---|---|
| XS | < 86 |
| S | 86–94 |
| M | 94–102 |
| L | 102–110 |
| XL | 110–118 |
| XXL | > 118 |

`recommend_size_rule_based(chest_cm, waist_cm=None, hip_cm=None, fabric_type=None) -> {size, confidence}`:
- Primary lookup by chest band; `confidence` = 1.0 at band center, tapering
  toward 0.6 near a boundary (simple linear falloff — not a real fit study).
- If `fabric_type == "stretch"`, shift the effective chest measurement down
  ~2cm before lookup (stretch fabric tolerates a snugger recommended size).
  `# ponytail: flat 2cm heuristic, replace with a real stretch-% model if
  the fabric ML module ever outputs elasticity data`.
- Works with zero ML dependency — matches Module 6's DoD.

## ML confidence layer (`backend/sizing/ml_layer.py`)
No real fit-outcome dataset exists (no paid API, no hardware, no return-rate
data) — training data is **synthetic, explicitly labeled as such**:
`ml/training/prepare_sizing_data.py` samples measurement triples
(chest/waist/hip) from a Gaussian around each size band's center (with
overlap noise at boundaries, so it isn't trivially separable), labeled by
the same rule-based chart. `ml/training/train_sizing_model.py` fits a
`scikit-learn` `RandomForestClassifier` (already in the approved tech stack
per `01_ARCHITECTURE.md`, unused until now) on that synthetic set, saves it
to `ml/models/sizing_model.pkl` (gitignored, same convention as the fabric
model) via stdlib `pickle`, and prints train/held-out accuracy on the
synthetic split.

`backend/sizing/ml_layer.py`: lazy-loads the pickle (same lazy-init pattern
as `fabric_ml/classifier.py`); if the artifact is missing, returns `None` so
the endpoint falls back to rule-only confidence — keeps the "no ML
dependency required" DoD true even after this layer is added.

## Endpoint (`backend/api/sizing.py`)
`POST /recommend-size` — body: `{chest_cm, waist_cm?, hip_cm?, fabric_type?}`.
1. Run rule-based lookup (always).
2. If the ML model is available, get its predicted-probability for that same
   size and use it as `confidence`; otherwise use the rule-based confidence.
3. Return `{size, confidence, method: "rule+ml" | "rule-only"}` — `method` is
   always truthful about which path produced the confidence number.
Registered in `backend/api/__init__.py`.

## Files
- New: `backend/sizing/__init__.py`, `rules.py`, `ml_layer.py`
- New: `backend/api/sizing.py`
- New: `ml/training/prepare_sizing_data.py`, `train_sizing_model.py`
- New (gitignored, under `ml/models/`): synthetic dataset csv, `sizing_model.pkl`
- Touched: `backend/api/__init__.py` (register router)
- Touched: `requirements.txt` (add `scikit-learn` — already listed in
  `01_ARCHITECTURE.md`'s tech table, first actual use)
- New tests: `tests/backend/sizing/test_rules.py` — a handful of hand-checked
  measurement sets (e.g. chest=90→S, chest=105→L, chest=94 boundary→S or M
  per the falloff rule, stretch-fabric shift case) with expected sizes
  verified by hand against the table above before being asserted.
- New tests: `tests/backend/sizing/test_ml_layer.py` — model loads, returns a
  probability dict over the 6 sizes summing to ~1.0, graceful `None` if the
  pickle is absent.

## Verification
- `pytest tests/` passes, including the new hand-checked rule cases.
- `python -m ml.training.train_sizing_model` run for real; prints real
  synthetic-split accuracy (not fabricated) to console.
- Boot `uvicorn backend.main:app`, POST several hand-picked measurement sets
  to `/recommend-size` over real HTTP, log request/response pairs as
  evidence (same pattern as Phase 4's live `/classify-fabric` check).

## Exit criteria this satisfies (from `03_PHASES.md`)
- [ ] Baseline verified against a few hand-checked measurement sets
- [ ] ML layer's training data source documented (synthetic — explicitly, see above)

---

## Addendum (2026-08-09) — camera landmarks → cm measurements

User explicitly requested closing the gap flagged above: deriving real cm
measurements from pose landmarks instead of requiring direct numeric input.
Approved approach (only feasible option under "no extra hardware, single
webcam"):

- **Calibration:** user-entered height in cm — no depth sensor or reference
  object available, so this is the only free calibration source.
- `backend/sizing/measurements.py` — `estimate_measurements_cm(landmarks,
  image_width_px, image_height_px, height_cm)`: pixel-height = nose-to-
  ankle-midpoint vertical distance (undercounts true height — misses head
  crown and feet, not corrected); `cm_per_px = height_cm / pixel_height`;
  shoulder width (landmarks 11–12) and hip width (23–24) converted to cm;
  waist has no MediaPipe landmark, approximated as the shoulder/hip
  midpoint; circumference = width_cm × `CIRCUMFERENCE_FACTOR` (2.5, a
  generic anthropometric front-width-to-circumference ratio, flagged
  `# ponytail:` for a future per-body-type or depth-informed replacement).
- `backend/api/sizing.py` — new `POST /recommend-size-from-image` (image
  file + `height_cm` form field, optional `fabric_type`), reusing the
  existing `get_landmarks`/`recommend_size_rule_based`/
  `predict_size_probabilities` — zero duplicated sizing logic, only the
  rule+ML combination step was factored into a shared `_recommend()` helper
  used by both endpoints. Existing `/recommend-size` (direct cm input)
  unchanged.
- Tests: `tests/backend/sizing/test_measurements.py` — real landmarks from
  `tests/fixtures/sample_person.jpg`, asserts the three measurements land in
  a plausible human range (40–200cm), plus empty-landmarks and
  non-positive-height error cases. This is a sanity check, not a ground-truth
  accuracy check — no tape-measured value exists for that fixture photo.
- Live verification: booted `uvicorn backend.main:app`, POSTed the fixture
  photo + `height_cm=175` to `/recommend-size-from-image` over real HTTP.
  Got back real numbers: `chest_cm≈113`, `waist_cm≈89`, `hip_cm≈65`, size
  `XL`, `confidence=0.18` (low — the ML layer was trained on proportionally
  realistic chest/waist/hip ratios, and this fixture's hip-width estimate is
  far outside that range, likely because the fixture photo's hip landmarks
  sit close together for that pose/framing). **This is a genuine, observed
  limitation of the width-based hip estimate, not a hypothetical one** — the
  low confidence score is the ML layer correctly flagging an
  implausible-looking body-shape estimate, exactly the kind of signal it's
  useful for.
- **Not verified:** real-world cm accuracy against an actual tape
  measurement — no camera/GUI in this environment. Needs a live human
  (webcam + a tape measure) to confirm whether `CIRCUMFERENCE_FACTOR = 2.5`
  and the nose-to-ankle height proxy are anywhere close for a real body,
  before this endpoint's numbers should be trusted for anything beyond a
  rough estimate.
