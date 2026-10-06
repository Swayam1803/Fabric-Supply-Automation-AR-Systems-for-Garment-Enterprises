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

---

## Addendum (2026-10-06) — real-time dual-view measurement rebuild (Phase 5 reopened)

**Why reopened:** the single-photo estimate above is confirmed inaccurate
(flagged "not verified" above, now confirmed bad by the user: wrong heights,
too-small waists, no real depth at all — there never was a depth concept,
just `width_cm × 2.5`). Phase 9 is the actively-in-progress phase, but
per `CLAUDE.md`/`04_WORKFLOW_RULES.md` this is being done as a formal,
explicitly-approved reopening of Phase 5, not a silent detour — Active
phase in `05_PROGRESS.md` is flipped back to Phase 5 for the duration and
will flip back to Phase 9 once this is done.

**Hard constraint carried over from the user's request:** `backend/db/`
(models, `save_measurement`/`get_measurements`, connection/config) is
completely frozen — no edits, no new fields, no migrations. The DB contract
stays exactly `{chest_cm, waist_cm, hip_cm, fabric_type}` (`MeasurementIn` in
`backend/api/users.py`).

### Module placement (no `01_ARCHITECTURE.md` changes needed)
Everything lives inside Module 6's existing folder, `backend/sizing/`,
instead of a new top-level `measurement/` package:
- `backend/sizing/measurement_config.json` — all thresholds/ratios/factors/ranges
- `backend/sizing/mask_utils.py` — threshold, morph close/open, largest connected component, row scanning
- `backend/sizing/scale.py` — top-of-head/heel mask scan -> `cm_per_px`
- `backend/sizing/geometry.py` — levels, width/depth scan, Ramanujan circumference, lengths
- `backend/sizing/aggregate.py` — per-frame -> median with MAD outlier removal
- `backend/sizing/validate.py` — plausibility checks (ranges + ratios from config)
- `backend/sizing/capture_state.py` — per-view gating state machine + guidance messages
- `backend/sizing/pipeline.py` — public entry point, orchestrates the above
- `backend/sizing/measurement_legacy.py` — current `estimate_measurements_cm()`, moved verbatim, untouched behavior
- `backend/sizing/debug_captures/` — gitignored, debug frames/overlays only when `DEBUG_MEASUREMENT` is on
- `ml/training/calibrate_measurements.py` — offline calibration/validation script (fits the existing training-scripts convention, no new `tools/` folder)
- New line in `.gitignore`: `backend/sizing/debug_captures/`

### Pose model (isolated from AR try-on — zero regression risk)
`backend/pose/estimator.py` gets a second, separately-instantiated
`PoseLandmarker` using `pose_landmarker_heavy.task` (new gitignored asset
under `ml/models/`, same free/unauthenticated Google download as the
existing `pose_landmarker_lite.task` from Phase 1 — flagging per workflow
rule §6: new asset, not a paid dependency, no new pip package). The
existing lite-model `get_landmarks()`/`get_body_mask()` used by
`/ws/tryon` and `ai_tryon.py` stay byte-for-byte unchanged. New exports:
`get_landmarks_heavy(frame)` / `get_body_mask_heavy(frame)`, sharing the
existing `_detect()` logic parametrized by which landmarker instance to use.

### Transport — reuse `/ws/tryon`'s pattern, no new dependency
New `WS /ws/measure` in `backend/api/sizing.py` (existing Module 6 router),
same base64-JPEG-per-message protocol as `/ws/tryon`. One
`capture_state.py` state machine instance per connection (closure, not
global). Per received frame: decode -> heavy landmarks + mask -> state
machine evaluates gating -> reply `{state, message, accepted_count, done}`.
On `done` for both views (front then side), run `pipeline.py` on the
accumulated accepted frames and reply with the final result instead.

### Capture gating (per view, per spec section 4)
`WAITING_FOR_BODY -> ADJUST_DISTANCE -> HOLD_POSE -> CAPTURING -> DONE`.
Accept a frame only if: key-landmark visibility > 0.6, body height in mask
70-92% of frame height, mid-hip x within middle 40% of frame width, arms
away from torso / shoulders level (front) or in profile (side, per the
shoulder-overlap check), stillness over last ~10 frames, valid segmentation
mask with a plausible largest-component area. Collect N=30 accepted frames
per view; need >=20 surviving frames after MAD outlier removal or the user
is asked to retake that view. All numeric thresholds live in
`measurement_config.json`.

### Mask prep, scale, geometry (per spec sections 5-7, unchanged from what was already approved)
Threshold @0.5 -> morphological close then open (5x5 kernel, 2 iterations)
-> keep largest connected component (`cv2.connectedComponents`). Scale:
`top_px` = topmost mask row, `bottom_px` = lowest of mask-bottom/heel
landmarks (29,30)/foot-index landmarks (31,32); `cm_per_px = height_cm /
(bottom_px - top_px)`. Levels (neck/chest/waist/hip) as torso-length-ratio
rows per the table in the original request; width/depth via contiguous
foreground run through the torso-center x; circumference via Ramanujan's
ellipse approximation times a per-measurement correction factor (default
1.0, tunable via calibration); lengths (shoulder/arm/torso/inseam) via
landmark distances with correction factors. Height is echoed back from
user input, never "measured."

### Aggregation & validation (section 8)
Median across the 30(ish) accepted frames per view after removing values
>3x MAD from the median. Plausibility checks (per-measurement min/max
ranges, depth<width, waist<=chest*1.3, hip>=waist*0.8, left/right arm
length within 10%) from config; failing checks return a clear
retake-this-view error instead of saving/returning anything.

### Output contract (hard constraint — same as original request section 0.2)
`pipeline.py`'s public function returns `{chest_cm, waist_cm, hip_cm}` (same
keys/types as `measurement_legacy.py`, verified by a schema test) plus
extra UI-only keys (`neck_cm`, `shoulder_cm`, `sleeve_cm`, `inseam_cm`,
`height_cm`, size/fit fields). The frontend's "save to profile" action
builds the `{chest_cm, waist_cm, hip_cm, fabric_type}` subset before
calling the existing `POST /users/{user_id}/measurements` — extra fields
never reach `save_measurement`. No file under `backend/db/` is touched;
confirmed via `git diff --stat` before this addendum is closed out.

### Legacy preserved (hard constraint 0.3)
`measurement_legacy.py` keeps the exact current behavior; the existing
`/recommend-size-from-image` endpoint is untouched and keeps using it. The
new dual-view flow is reachable only via the new `/ws/measure` + a new
frontend screen — purely additive, nothing old is deleted.

### Frontend (Module 8)
New `frontend/src/ui/measurementCapture.js`: height input (validated
100-230cm) -> front capture (on-screen + Web Speech API voice guidance) ->
side capture -> result screen, driven by the `/ws/measure` state-machine
messages. Wired into the existing `app.js` screen state machine and a new
`/measure` route in the already-built `router.js`. No new dependency.

### Calibration tooling (section 9)
`ml/training/calibrate_measurements.py`: reads a user-filled CSV of
tape-measured values + saved per-frame measurement JSON (from
`debug_captures/`), computes MAE/mean-error/%-error per measurement, fits
each correction factor via least squares, prints a before/after table, and
asks before overwriting `measurement_config.json`. Never touches the DB.

### Debug overlay (section 10)
Behind `DEBUG_MEASUREMENT` (config flag, off by default): draws landmarks,
mask outline, measurement rows, and width/depth segments with cm values;
optionally saves the median frame per view to `backend/sizing/debug_captures/`.

### Tests
`tests/backend/sizing/`: `test_mask_utils.py`, `test_scale.py`,
`test_geometry.py` (synthetic `cv2.ellipse`/`cv2.rectangle` masks of known
size, width/depth/circumference within 1-2%; Ramanujan circle case a=b ->
2*pi*a), `test_aggregate.py` (MAD outlier removal), `test_validate.py`,
and a schema test proving `pipeline.py`'s output is a superset of
`measurement_legacy.py`'s keys/types. Existing
`tests/backend/sizing/test_measurements.py` (legacy) and all DB tests stay
untouched and passing — proves no regression.

### Files
- New: `backend/sizing/{measurement_config.json, mask_utils.py, scale.py,
  geometry.py, aggregate.py, validate.py, capture_state.py, pipeline.py,
  measurement_legacy.py}`
- New: `ml/training/calibrate_measurements.py`
- New (gitignored): `ml/models/pose_landmarker_heavy.task`,
  `backend/sizing/debug_captures/`
- New: `frontend/src/ui/measurementCapture.js`
- Touched: `backend/pose/estimator.py` (add heavy-model path, existing
  lite path untouched), `backend/api/sizing.py` (add `WS /ws/measure`,
  existing routes untouched), `frontend/src/ui/app.js` (wire new screen),
  `frontend/src/ui/router.js` (add `/measure` route), `.gitignore`
- New tests: `tests/backend/sizing/{test_mask_utils,test_scale,
  test_geometry,test_aggregate,test_validate,test_pipeline_schema}.py`
- Explicitly NOT touched: anything under `backend/db/`, `backend/tryon/`
  (except none), `backend/api/users.py`, `backend/api/tryon.py`

### Verification
- `pytest tests/` passes, including all new synthetic-geometry tests.
- Boot `uvicorn backend.main:app`, drive `/ws/measure` with a real
  WebSocket client against the fixture image (and a synthetic second
  "side view" frame) end-to-end, log the request/response sequence.
- `git diff --stat` reviewed before closing out: confirm zero files under
  `backend/db/` appear.
- `python -m ml.training.calibrate_measurements` run against at least a
  placeholder/self-measured CSV to confirm it executes and reports numbers
  (real tape-measurement validation against another person is flagged as
  **not verified by me**, same class of limitation as the original
  camera-accuracy gap — needs a live human with a tape measure).

### Task 11 live verification (2026-10-06)

`uvicorn backend.main:app` could not be booted in this sandbox for this
check: its startup hook calls `ensure_admin_seeded`, which reaches out to
the real MongoDB Atlas cluster configured in `.env` -- confirmed in
isolation (`db.list_collection_names()` hangs past a 15s timeout while
every DB-free call returns instantly), an environment limitation, same
class as this project's documented "no webcam/GUI here" limitation, not a
bug in this plan's code. `/ws/measure` itself has zero DB dependency, so
instead booted a minimal scratch FastAPI app mounting the real, unmodified
`backend.api.sizing.router` (not committed -- scratchpad only) on a real
TCP port, and drove it with a real `websockets` client over a real socket
(not `TestClient`/ASGI-internal), sending the project's
`tests/fixtures/sample_person.jpg` fixture repeatedly to
`ws://127.0.0.1:8010/ws/measure?height_cm=175`. Result: 35 real round-trips,
every response well-formed JSON (`state`, `message`, `accepted_count`,
`done`, `view`), zero crashes, zero malformed frames -- confirms the real
heavy-model inference call, base64 decode, and gating wiring all work
end-to-end over a real socket. The fixture never reached `accepted_count >
0` because `sample_person.jpg` is a documented atypical pose (a sideways
lunge, per the 2026-08-06 Phase 3 session log in `05_PROGRESS.md`) that
fails the front view's "keep your shoulders level" gate -- expected, not a
bug; the gating logic itself is already exhaustively unit-tested against
compliant synthetic poses in Task 9. **Not verified by me:** a full
`uvicorn backend.main:app` boot + live webcam walkthrough reaching an
actual `done`/result response needs a human on a machine that can reach
Atlas and has a real camera.

### Exit criteria this satisfies (reopened Phase 5, `03_PHASES.md`)
- [ ] Dual-view pipeline produces measurements within a documented,
  calibration-tracked error margin of tape-measured ground truth for at
  least one real person (requires the live human step above)
- [ ] Legacy single-photo path still passes all its original tests, proving
  no regression
- [ ] `git diff --stat` confirms zero `backend/db/` files touched

---

## Implementation Plan (2026-10-06)

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Replace the single-photo `estimate_measurements_cm()` with a real-time,
dual-view (front+side) MediaPipe-segmentation + OpenCV-geometry measurement
pipeline, reachable over a new `/ws/measure` WebSocket, without touching
`backend/db/` or regressing the existing AR try-on pose path.

**Architecture:** All new logic lives inside Module 6's existing
`backend/sizing/` folder as small, single-purpose files (mask cleanup, scale,
geometry, aggregation, validation, capture-gating state machine, pipeline
orchestrator), following this project's existing lazy-init/pure-function
style (see `backend/tryon/overlay.py`, `backend/sizing/rules.py`). The AR
try-on pose path (`get_landmarks`/`get_body_mask`, lite model) is left
byte-for-byte unchanged; measurement capture gets its own heavy-model
landmarker instance. Transport reuses `/ws/tryon`'s exact
base64-JPEG-per-message WebSocket pattern — no new dependency.

**Tech Stack:** FastAPI (existing), MediaPipe Tasks API `PoseLandmarker`
(existing, new `heavy` model asset), OpenCV (`cv2`, existing), NumPy
(existing), stdlib `statistics`/`math`/`json`. No new pip packages.

**Spec:** `docs/phase-logs/phase5-plan.md` — the "Addendum (2026-10-06) — real-time
dual-view measurement rebuild" section directly above this plan, and the
original user request it was derived from (see conversation).

## Global Constraints

- `backend/db/` (every file in it) is completely frozen — no task in this
  plan may create, modify, or delete anything there.
- The DB contract stays exactly `{chest_cm, waist_cm, hip_cm, fabric_type}`
  (`MeasurementIn` in `backend/api/users.py`) — extra measurement fields are
  API/UI-only and must never be passed to `save_measurement`.
- No new top-level folders or new entries in `01_ARCHITECTURE.md` — every new
  file lives inside an existing module folder (`backend/sizing/`,
  `ml/training/`, `frontend/src/ui/`).
- No new pip dependency. Reuse MediaPipe's existing Tasks API, OpenCV, NumPy,
  and stdlib only.
- The existing lite-model `get_landmarks()`/`get_body_mask()` and the
  existing `/recommend-size-from-image` endpoint must keep passing their
  current tests unmodified — this is an additive rebuild, not a replacement.
- All tunable thresholds/ratios/factors/ranges live in one file,
  `backend/sizing/measurement_config.json` — never hardcoded inline in a
  `.py` file.
- Round every returned cm measurement to 1 decimal place.

## Review Focus

- **No person in frame mid-stream:** `/ws/measure` must report
  `state: "waiting_for_body"` and keep the connection open, never raise/500,
  when a frame has no detectable landmarks (covered in Task 9's gate test
  and Task 11's decode-failure test).
- **All-identical measurement values (MAD = 0):** aggregation must not
  divide by zero when every frame produces the exact same value for a key
  (covered in Task 6's test).
- **Too few frames survive outlier removal:** if fewer than
  `min_valid_frames` frames remain for a view after MAD filtering, the
  pipeline must return a named "retake this view" result, not a crash or a
  silently-averaged-over-garbage number (covered in Task 8's test).
- **Segmentation mask missing or empty for an otherwise-landmark-valid
  frame:** `scale.py`/`mask_utils.py` must raise a clear `ValueError` rather
  than returning `inf`/`nan` or indexing an empty array (covered in Task 2
  and Task 3's tests).
- **Height input outside the valid range reaches the WS endpoint:** must be
  rejected with a clear error and the socket closed, not silently used to
  compute nonsense `cm_per_px` (covered in Task 11's test).

---

### Task 1: Move the legacy single-photo estimator to `measurement_legacy.py`

**Files:**
- Create: `backend/sizing/measurement_legacy.py` (verbatim copy of current `backend/sizing/measurements.py`, docstring updated to say "legacy")
- Delete: `backend/sizing/measurements.py`
- Modify: `backend/api/sizing.py:7` (import line)
- Create: `tests/backend/sizing/test_measurement_legacy.py` (copy of current `test_measurements.py`, import updated)
- Delete: `tests/backend/sizing/test_measurements.py`

**Interfaces:**
- Produces: `estimate_measurements_cm(landmarks, image_width_px, image_height_px, height_cm) -> dict` (unchanged signature/behavior) at its new import path `backend.sizing.measurement_legacy`.

- [ ] **Step 1: Copy the file with an updated module docstring**

Create `backend/sizing/measurement_legacy.py` with the exact content of the
current `backend/sizing/measurements.py`, except the module docstring's
first line becomes:

```python
"""LEGACY single-photo estimate -- superseded by backend/sizing/pipeline.py's
dual-view pipeline, kept unmodified so the existing /recommend-size-from-image
endpoint and its tests keep working exactly as before.

Convert raw pose landmarks into approximate real-world cm body measurements.
```

(the rest of the docstring and all code below it is unchanged, byte-for-byte).

- [ ] **Step 2: Delete the old file and update the one import site**

Delete `backend/sizing/measurements.py`. In `backend/api/sizing.py`, change:

```python
from backend.sizing.measurements import estimate_measurements_cm
```

to:

```python
from backend.sizing.measurement_legacy import estimate_measurements_cm
```

- [ ] **Step 3: Rename the test file's import**

Create `tests/backend/sizing/test_measurement_legacy.py` with the same
content as the current `tests/backend/sizing/test_measurements.py`, except
line 5 changes from:

```python
from backend.sizing.measurements import estimate_measurements_cm
```

to:

```python
from backend.sizing.measurement_legacy import estimate_measurements_cm
```

Delete the old `tests/backend/sizing/test_measurements.py`.

- [ ] **Step 4: Run the full suite to confirm nothing broke**

Run: `pytest tests/ -v`
Expected: same pass count as before this task (no new tests added yet), all
green — in particular `tests/backend/sizing/test_measurement_legacy.py`'s 3
tests and `tests/backend/api/test_sizing.py` (if it exists) / any test that
imports `backend.api.sizing`.

- [ ] **Step 5: Commit**

```bash
git add backend/sizing/measurement_legacy.py backend/api/sizing.py tests/backend/sizing/test_measurement_legacy.py
git rm backend/sizing/measurements.py tests/backend/sizing/test_measurements.py
git commit -m "refactor: rename legacy single-photo estimator to measurement_legacy.py"
```

---

### Task 2: `measurement_config.json` + `mask_utils.py`

**Files:**
- Create: `backend/sizing/measurement_config.json`
- Create: `backend/sizing/mask_utils.py`
- Test: `tests/backend/sizing/test_mask_utils.py`

**Interfaces:**
- Produces: `clean_mask(raw_mask: np.ndarray) -> np.ndarray` (uint8, 0 or 255),
  `vertical_extent(mask: np.ndarray) -> tuple[int, int] | None`,
  `row_run_through_x(mask: np.ndarray, row: int, center_x: int, row_band: int = 2) -> tuple[int, int] | None`.
  These three are used by every later task in this plan (`scale.py`,
  `geometry.py`, `capture_state.py`).

- [ ] **Step 1: Write the config file**

Create `backend/sizing/measurement_config.json`:

```json
{
  "frames_per_view": 30,
  "min_valid_frames": 20,
  "mad_outlier_multiplier": 3.0,
  "visibility_threshold": 0.6,
  "body_height_ratio_min": 0.70,
  "body_height_ratio_max": 0.92,
  "center_band_fraction": 0.40,
  "shoulder_level_tolerance_fraction": 0.08,
  "profile_overlap_fraction": 0.25,
  "stillness_window": 10,
  "stillness_threshold_px": 6.0,
  "arm_touching_width_ratio": 1.6,
  "height_cm_min": 100,
  "height_cm_max": 230,
  "debug_measurement": false,
  "level_ratios": {
    "neck_mouth_fraction": 0.35,
    "chest_fraction": 0.25,
    "chest_search_band": 0.05,
    "waist_min_fraction": 0.45,
    "waist_max_fraction": 0.85,
    "hip_min_fraction": -0.05,
    "hip_max_fraction": 0.20
  },
  "correction_factors": {
    "chest_factor": 1.0,
    "waist_factor": 1.0,
    "hip_factor": 1.0,
    "neck_factor": 1.0,
    "shoulder_factor": 1.12,
    "inseam_factor": 0.95
  },
  "plausible_ranges_cm": {
    "chest_cm": [60, 160],
    "waist_cm": [50, 150],
    "hip_cm": [70, 170],
    "neck_cm": [25, 55],
    "shoulder_cm": [30, 60]
  }
}
```

- [ ] **Step 2: Write the failing tests**

Create `tests/backend/sizing/test_mask_utils.py`:

```python
import numpy as np

from backend.sizing.mask_utils import clean_mask, row_run_through_x, vertical_extent


def test_clean_mask_keeps_largest_component_and_drops_noise():
    raw = np.zeros((200, 200), dtype=np.float32)
    raw[40:160, 60:140] = 1.0  # a big "body" blob, 120x80
    raw[5:8, 5:8] = 1.0  # a tiny isolated noise speck

    cleaned = clean_mask(raw)

    assert cleaned[6, 6] == 0  # noise speck removed
    assert cleaned[100, 100] == 255  # body blob kept
    assert np.sum(cleaned == 255) >= 120 * 80 * 0.9  # body blob mostly intact


def test_vertical_extent_matches_known_band():
    mask = np.zeros((300, 200), dtype=np.uint8)
    mask[50:150, :] = 255

    assert vertical_extent(mask) == (50, 149)


def test_vertical_extent_returns_none_for_empty_mask():
    mask = np.zeros((300, 200), dtype=np.uint8)

    assert vertical_extent(mask) is None


def test_row_run_through_x_returns_the_contiguous_run():
    mask = np.zeros((300, 200), dtype=np.uint8)
    mask[100:105, 40:160] = 255

    assert row_run_through_x(mask, row=102, center_x=100) == (40, 159)


def test_row_run_through_x_returns_none_when_center_outside_any_run():
    mask = np.zeros((300, 200), dtype=np.uint8)
    mask[100:105, 40:160] = 255

    assert row_run_through_x(mask, row=102, center_x=10) is None
```

- [ ] **Step 3: Run tests to verify they fail**

Run: `pytest tests/backend/sizing/test_mask_utils.py -v`
Expected: FAIL with `ModuleNotFoundError: No module named 'backend.sizing.mask_utils'`

- [ ] **Step 4: Implement `mask_utils.py`**

Create `backend/sizing/mask_utils.py`:

```python
"""Segmentation-mask cleanup and row-scanning helpers shared by scale.py,
geometry.py, and capture_state.py.
"""
import cv2
import numpy as np


def clean_mask(raw_mask: np.ndarray) -> np.ndarray:
    """Thresholds a float 0..1 segmentation mask at 0.5, morphologically
    closes then opens it (5x5 kernel, 2 iterations each) to remove holes and
    noise, then keeps only the largest connected component.

    Returns a uint8 mask (each pixel 0 or 255).
    """
    binary = (raw_mask > 0.5).astype(np.uint8) * 255
    kernel = np.ones((5, 5), np.uint8)
    closed = cv2.morphologyEx(binary, cv2.MORPH_CLOSE, kernel, iterations=2)
    opened = cv2.morphologyEx(closed, cv2.MORPH_OPEN, kernel, iterations=2)

    num_labels, labels = cv2.connectedComponents(opened)
    if num_labels <= 1:
        return opened  # no foreground survived cleanup

    sizes = [int(np.sum(labels == i)) for i in range(1, num_labels)]
    largest_label = 1 + sizes.index(max(sizes))
    return np.where(labels == largest_label, 255, 0).astype(np.uint8)


def vertical_extent(mask: np.ndarray) -> tuple[int, int] | None:
    """Returns (top_row, bottom_row) of foreground pixels, or None if `mask`
    has no foreground at all.
    """
    rows = np.where(mask.any(axis=1))[0]
    if rows.size == 0:
        return None
    return int(rows[0]), int(rows[-1])


def row_run_through_x(mask: np.ndarray, row: int, center_x: int, row_band: int = 2) -> tuple[int, int] | None:
    """Averages `mask` over rows [row-row_band, row+row_band] into one
    majority-vote boolean row, then returns (left_x, right_x) of the
    contiguous foreground run containing `center_x`.

    Returns None if `row` is out of bounds, the band has no foreground, or
    `center_x` doesn't fall inside a foreground run.
    """
    h = mask.shape[0]
    r0, r1 = max(row - row_band, 0), min(row + row_band + 1, h)
    if r0 >= r1:
        return None

    row_mask = (mask[r0:r1] > 0).mean(axis=0) >= 0.5

    if not (0 <= center_x < row_mask.shape[0]) or not row_mask[center_x]:
        return None

    left = center_x
    while left > 0 and row_mask[left - 1]:
        left -= 1
    right = center_x
    while right < row_mask.shape[0] - 1 and row_mask[right + 1]:
        right += 1
    return left, right
```

- [ ] **Step 5: Run tests to verify they pass**

Run: `pytest tests/backend/sizing/test_mask_utils.py -v`
Expected: PASS (5/5)

- [ ] **Step 6: Commit**

```bash
git add backend/sizing/measurement_config.json backend/sizing/mask_utils.py tests/backend/sizing/test_mask_utils.py
git commit -m "feat: add measurement config + mask cleanup/row-scan utilities"
```

---

### Task 3: `scale.py`

**Files:**
- Create: `backend/sizing/scale.py`
- Test: `tests/backend/sizing/test_scale.py`

**Interfaces:**
- Consumes: `vertical_extent` from `backend.sizing.mask_utils`.
- Produces: `compute_cm_per_px(mask: np.ndarray, landmarks: list[Landmark], image_height_px: int, height_cm: float) -> float`.
  Used by `pipeline.py` (Task 8).

- [ ] **Step 1: Write the failing tests**

Create `tests/backend/sizing/test_scale.py`:

```python
import numpy as np
import pytest

from backend.pose.estimator import Landmark
from backend.sizing.scale import compute_cm_per_px

LEFT_HEEL, RIGHT_HEEL, LEFT_FOOT_INDEX, RIGHT_FOOT_INDEX = 29, 30, 31, 32


def _landmarks_with_feet_at(y_fraction: float) -> list[Landmark]:
    landmarks = [Landmark(x=0.5, y=0.5, z=0.0, visibility=1.0) for _ in range(33)]
    for i in (LEFT_HEEL, RIGHT_HEEL, LEFT_FOOT_INDEX, RIGHT_FOOT_INDEX):
        landmarks[i] = Landmark(x=0.5, y=y_fraction, z=0.0, visibility=1.0)
    return landmarks


def test_cm_per_px_uses_mask_bottom_when_feet_land_above_it():
    mask = np.zeros((400, 200), dtype=np.uint8)
    mask[20:400, :] = 255  # top_px=20, bottom_px=399
    landmarks = _landmarks_with_feet_at(0.5)  # foot y=200px, well above mask bottom

    cm_per_px = compute_cm_per_px(mask, landmarks, image_height_px=400, height_cm=180)

    assert cm_per_px == pytest.approx(180 / (399 - 20))


def test_cm_per_px_uses_foot_landmarks_when_they_extend_below_the_mask():
    mask = np.zeros((400, 200), dtype=np.uint8)
    mask[20:300, :] = 255  # top_px=20, mask bottom_px=299
    landmarks = _landmarks_with_feet_at(0.95)  # foot y=380px, below the mask

    cm_per_px = compute_cm_per_px(mask, landmarks, image_height_px=400, height_cm=180)

    assert cm_per_px == pytest.approx(180 / (380 - 20))


def test_cm_per_px_raises_for_an_empty_mask():
    mask = np.zeros((400, 200), dtype=np.uint8)
    landmarks = _landmarks_with_feet_at(0.95)

    with pytest.raises(ValueError):
        compute_cm_per_px(mask, landmarks, image_height_px=400, height_cm=180)
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `pytest tests/backend/sizing/test_scale.py -v`
Expected: FAIL with `ModuleNotFoundError: No module named 'backend.sizing.scale'`

- [ ] **Step 3: Implement `scale.py`**

Create `backend/sizing/scale.py`:

```python
"""Converts a view's segmentation mask + landmarks into a pixel-to-cm scale,
using the user-entered height as the only available calibration reference
(no depth sensor / reference object under this project's "no extra
hardware" constraint).
"""
from backend.pose.estimator import Landmark
from backend.sizing.mask_utils import vertical_extent

LEFT_HEEL, RIGHT_HEEL = 29, 30
LEFT_FOOT_INDEX, RIGHT_FOOT_INDEX = 31, 32


def compute_cm_per_px(mask, landmarks: list[Landmark], image_height_px: int, height_cm: float) -> float:
    """`top_px` is the topmost mask row (top of head -- not the nose
    landmark, which sits well below the crown). `bottom_px` is the lower of
    the mask's own bottom row and the heel/foot-index landmark rows, since a
    tight segmentation mask sometimes crops just above the feet.

    Raises ValueError if the mask has no foreground or the resulting pixel
    height isn't positive.
    """
    extent = vertical_extent(mask)
    if extent is None:
        raise ValueError("segmentation mask has no foreground pixels")
    top_px, mask_bottom_px = extent

    foot_fractions = [
        landmarks[LEFT_HEEL].y, landmarks[RIGHT_HEEL].y,
        landmarks[LEFT_FOOT_INDEX].y, landmarks[RIGHT_FOOT_INDEX].y,
    ]
    landmark_bottom_px = max(foot_fractions) * image_height_px
    bottom_px = max(mask_bottom_px, landmark_bottom_px)

    pixel_height = bottom_px - top_px
    if pixel_height <= 0:
        raise ValueError("computed a non-positive pixel height")
    return height_cm / pixel_height
```

- [ ] **Step 4: Run tests to verify they pass**

Run: `pytest tests/backend/sizing/test_scale.py -v`
Expected: PASS (3/3)

- [ ] **Step 5: Commit**

```bash
git add backend/sizing/scale.py tests/backend/sizing/test_scale.py
git commit -m "feat: add pixel-to-cm scale calculation from mask + height"
```

---

### Task 4: `geometry.py` — levels, width/depth scan, Ramanujan circumference

**Files:**
- Create: `backend/sizing/geometry.py`
- Test: `tests/backend/sizing/test_geometry.py`

**Interfaces:**
- Consumes: `row_run_through_x` from `backend.sizing.mask_utils`; `LEFT_SHOULDER, RIGHT_SHOULDER, LEFT_HIP, RIGHT_HIP` from `backend.reconstruction_3d.skeleton`.
- Produces: `level_search_rows_px(landmarks, image_height_px, level_ratios) -> dict[str, tuple[float, float]]`
  (keys: `"neck_search"`, `"chest_search"`, `"waist_search"`, `"hip_search"`),
  `torso_center_x_px(landmarks, image_width_px) -> int`,
  `scan_width_px(mask, row_range, center_x, widest) -> int | None`,
  `ramanujan_circumference(a, b) -> float`.
  Used by `pipeline.py` (Task 8) and `capture_state.py` (Task 9).

- [ ] **Step 1: Write the failing tests**

Create `tests/backend/sizing/test_geometry.py`:

```python
import math

import numpy as np
import pytest

from backend.pose.estimator import Landmark
from backend.sizing.geometry import (
    level_search_rows_px,
    ramanujan_circumference,
    scan_width_px,
    torso_center_x_px,
)

MOUTH_LEFT, MOUTH_RIGHT = 9, 10
LEFT_SHOULDER, RIGHT_SHOULDER = 11, 12
LEFT_HIP, RIGHT_HIP = 23, 24

LEVEL_RATIOS = {
    "neck_mouth_fraction": 0.35,
    "chest_fraction": 0.25,
    "chest_search_band": 0.05,
    "waist_min_fraction": 0.45,
    "waist_max_fraction": 0.85,
    "hip_min_fraction": -0.05,
    "hip_max_fraction": 0.20,
}


def _standing_landmarks() -> list[Landmark]:
    landmarks = [Landmark(x=0.5, y=0.5, z=0.0, visibility=1.0) for _ in range(33)]
    landmarks[MOUTH_LEFT] = Landmark(x=0.48, y=0.20, z=0.0, visibility=1.0)
    landmarks[MOUTH_RIGHT] = Landmark(x=0.52, y=0.20, z=0.0, visibility=1.0)
    landmarks[LEFT_SHOULDER] = Landmark(x=0.35, y=0.25, z=0.0, visibility=1.0)
    landmarks[RIGHT_SHOULDER] = Landmark(x=0.65, y=0.25, z=0.0, visibility=1.0)
    landmarks[LEFT_HIP] = Landmark(x=0.40, y=0.55, z=0.0, visibility=1.0)
    landmarks[RIGHT_HIP] = Landmark(x=0.60, y=0.55, z=0.0, visibility=1.0)
    return landmarks


def test_level_search_rows_px_orders_neck_above_chest_above_waist_above_hip():
    rows = level_search_rows_px(_standing_landmarks(), image_height_px=1000, level_ratios=LEVEL_RATIOS)

    assert set(rows) == {"neck_search", "chest_search", "waist_search", "hip_search"}
    neck_row = sum(rows["neck_search"]) / 2
    chest_row = sum(rows["chest_search"]) / 2
    waist_row = sum(rows["waist_search"]) / 2
    hip_row = sum(rows["hip_search"]) / 2
    assert neck_row < chest_row < waist_row < hip_row


def test_torso_center_x_px_is_the_hip_midpoint():
    center = torso_center_x_px(_standing_landmarks(), image_width_px=1000)

    assert center == 500  # (0.40 + 0.60) / 2 * 1000


def test_scan_width_px_finds_the_widest_row_in_range():
    mask = np.zeros((200, 200), dtype=np.uint8)
    mask[50, 60:90] = 255   # width 30
    mask[51, 40:160] = 255  # width 120 (widest)
    mask[52, 70:100] = 255  # width 30

    width = scan_width_px(mask, row_range=(50, 52), center_x=100, widest=True)

    assert width == 120


def test_scan_width_px_finds_the_narrowest_row_in_range():
    mask = np.zeros((200, 200), dtype=np.uint8)
    mask[50, 40:160] = 255  # width 120
    mask[51, 70:100] = 255  # width 30 (narrowest)
    mask[52, 60:140] = 255  # width 80

    width = scan_width_px(mask, row_range=(50, 52), center_x=90, widest=False)

    assert width == 30


def test_scan_width_px_returns_none_when_no_row_has_a_valid_run():
    mask = np.zeros((200, 200), dtype=np.uint8)

    assert scan_width_px(mask, row_range=(50, 52), center_x=90, widest=True) is None


def test_ramanujan_circumference_matches_a_circle():
    radius = 10.0

    circumference = ramanujan_circumference(radius, radius)

    assert circumference == pytest.approx(2 * math.pi * radius, rel=1e-9)


def test_ramanujan_circumference_matches_a_known_ellipse_approximation():
    a, b = 12.0, 8.0

    circumference = ramanujan_circumference(a, b)

    expected = math.pi * (3 * (a + b) - math.sqrt((3 * a + b) * (a + 3 * b)))
    assert circumference == pytest.approx(expected, rel=1e-9)
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `pytest tests/backend/sizing/test_geometry.py -v`
Expected: FAIL with `ModuleNotFoundError: No module named 'backend.sizing.geometry'`

- [ ] **Step 3: Implement `geometry.py`**

Create `backend/sizing/geometry.py`:

```python
"""Body-measurement geometry: torso-length-ratio "levels" (neck/chest/
waist/hip rows), mask row-scanning for width/depth at each level, and
Ramanujan's ellipse-circumference approximation for converting a
width+depth pair into a circumference.
"""
import math

from backend.pose.estimator import Landmark
from backend.reconstruction_3d.skeleton import LEFT_HIP, LEFT_SHOULDER, RIGHT_HIP, RIGHT_SHOULDER
from backend.sizing.mask_utils import row_run_through_x

MOUTH_LEFT, MOUTH_RIGHT = 9, 10


def level_search_rows_px(landmarks: list[Landmark], image_height_px: int, level_ratios: dict) -> dict[str, tuple[float, float]]:
    """Returns a (start_row, end_row) pixel-row search range for each of
    neck/chest/waist/hip, as fractions of torso length (mid-shoulder-y to
    mid-hip-y) per `level_ratios`. The caller scans within each range for
    the widest (chest/hip) or narrowest (waist) row; neck's range is a
    single row repeated as both ends.
    """
    shoulder_y = (landmarks[LEFT_SHOULDER].y + landmarks[RIGHT_SHOULDER].y) / 2 * image_height_px
    hip_y = (landmarks[LEFT_HIP].y + landmarks[RIGHT_HIP].y) / 2 * image_height_px
    mouth_y = (landmarks[MOUTH_LEFT].y + landmarks[MOUTH_RIGHT].y) / 2 * image_height_px
    torso = hip_y - shoulder_y

    neck_row = shoulder_y - (shoulder_y - mouth_y) * level_ratios["neck_mouth_fraction"]
    chest_row = shoulder_y + torso * level_ratios["chest_fraction"]
    chest_band = torso * level_ratios["chest_search_band"]

    return {
        "neck_search": (neck_row, neck_row),
        "chest_search": (chest_row - chest_band, chest_row + chest_band),
        "waist_search": (
            shoulder_y + torso * level_ratios["waist_min_fraction"],
            shoulder_y + torso * level_ratios["waist_max_fraction"],
        ),
        "hip_search": (
            hip_y + torso * level_ratios["hip_min_fraction"],
            hip_y + torso * level_ratios["hip_max_fraction"],
        ),
    }


def torso_center_x_px(landmarks: list[Landmark], image_width_px: int) -> int:
    return int((landmarks[LEFT_HIP].x + landmarks[RIGHT_HIP].x) / 2 * image_width_px)


def scan_width_px(mask, row_range: tuple[float, float], center_x: int, widest: bool) -> int | None:
    """Scans every integer row in `row_range` (inclusive), and returns the
    widest (widest=True) or narrowest (widest=False) contiguous run through
    `center_x` found across those rows. Returns None if no row in range has
    a valid run through `center_x`.
    """
    best = None
    for row in range(int(row_range[0]), int(row_range[1]) + 1):
        run = row_run_through_x(mask, row, center_x)
        if run is None:
            continue
        width = run[1] - run[0]
        if best is None or (widest and width > best) or (not widest and width < best):
            best = width
    return best


def ramanujan_circumference(a: float, b: float) -> float:
    """Ramanujan's approximation for an ellipse's circumference, given
    semi-major/minor axes `a`, `b` (same units as the result).
    """
    return math.pi * (3 * (a + b) - math.sqrt((3 * a + b) * (a + 3 * b)))
```

- [ ] **Step 4: Run tests to verify they pass**

Run: `pytest tests/backend/sizing/test_geometry.py -v`
Expected: PASS (7/7)

- [ ] **Step 5: Commit**

```bash
git add backend/sizing/geometry.py tests/backend/sizing/test_geometry.py
git commit -m "feat: add measurement level rows, mask width scanning, Ramanujan circumference"
```

---

### Task 5: `geometry.py` — lengths (shoulder, arm, torso, inseam)

**Files:**
- Modify: `backend/sizing/geometry.py` (append)
- Test: `tests/backend/sizing/test_geometry.py` (append)

**Interfaces:**
- Produces (appended to Task 4's module): `shoulder_width_cm(landmarks, image_width_px, image_height_px, cm_per_px, shoulder_factor) -> float`,
  `arm_lengths_cm(landmarks, image_width_px, image_height_px, cm_per_px) -> tuple[float, float]` (left, right),
  `torso_length_cm(landmarks, image_height_px, cm_per_px) -> float`,
  `inseam_cm(landmarks, image_height_px, cm_per_px, inseam_factor) -> float`.
  Used by `pipeline.py` (Task 8).

- [ ] **Step 1: Write the failing tests**

Append to `tests/backend/sizing/test_geometry.py`:

```python
from backend.sizing.geometry import arm_lengths_cm, inseam_cm, shoulder_width_cm, torso_length_cm

LEFT_ELBOW, RIGHT_ELBOW = 13, 14
LEFT_WRIST, RIGHT_WRIST = 15, 16
LEFT_ANKLE, RIGHT_ANKLE = 27, 28


def _landmarks_for_lengths() -> list[Landmark]:
    landmarks = [Landmark(x=0.5, y=0.5, z=0.0, visibility=1.0) for _ in range(33)]
    landmarks[LEFT_SHOULDER] = Landmark(x=0.4, y=0.2, z=0.0, visibility=1.0)
    landmarks[RIGHT_SHOULDER] = Landmark(x=0.6, y=0.2, z=0.0, visibility=1.0)
    landmarks[LEFT_ELBOW] = Landmark(x=0.3, y=0.4, z=0.0, visibility=1.0)
    landmarks[RIGHT_ELBOW] = Landmark(x=0.7, y=0.4, z=0.0, visibility=1.0)
    landmarks[LEFT_WRIST] = Landmark(x=0.3, y=0.6, z=0.0, visibility=1.0)
    landmarks[RIGHT_WRIST] = Landmark(x=0.7, y=0.6, z=0.0, visibility=1.0)
    landmarks[LEFT_HIP] = Landmark(x=0.45, y=0.5, z=0.0, visibility=1.0)
    landmarks[RIGHT_HIP] = Landmark(x=0.55, y=0.5, z=0.0, visibility=1.0)
    landmarks[LEFT_ANKLE] = Landmark(x=0.45, y=0.9, z=0.0, visibility=1.0)
    landmarks[RIGHT_ANKLE] = Landmark(x=0.55, y=0.9, z=0.0, visibility=1.0)
    return landmarks


def test_shoulder_width_cm_applies_the_correction_factor():
    landmarks = _landmarks_for_lengths()
    # shoulder px distance = 0.2 * 1000 = 200px, cm_per_px=0.5 -> 100cm raw

    width = shoulder_width_cm(landmarks, image_width_px=1000, image_height_px=1000, cm_per_px=0.5, shoulder_factor=1.12)

    assert width == pytest.approx(100 * 1.12)


def test_arm_lengths_cm_returns_left_and_right_separately():
    landmarks = _landmarks_for_lengths()

    left_cm, right_cm = arm_lengths_cm(landmarks, image_width_px=1000, image_height_px=1000, cm_per_px=1.0)

    assert left_cm == pytest.approx(right_cm)  # symmetric synthetic pose
    assert left_cm > 0


def test_torso_length_cm_is_shoulder_to_hip_distance():
    landmarks = _landmarks_for_lengths()
    # mid-shoulder y=0.2, mid-hip y=0.5 -> 0.3 * 1000px = 300px

    length = torso_length_cm(landmarks, image_height_px=1000, cm_per_px=0.5)

    assert length == pytest.approx(300 * 0.5)


def test_inseam_cm_applies_the_correction_factor():
    landmarks = _landmarks_for_lengths()
    # mid-hip y=0.5, mid-ankle y=0.9 -> 0.4 * 1000px = 400px

    length = inseam_cm(landmarks, image_height_px=1000, cm_per_px=0.5, inseam_factor=0.95)

    assert length == pytest.approx(400 * 0.5 * 0.95)
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `pytest tests/backend/sizing/test_geometry.py -v`
Expected: the 4 new tests FAIL with `ImportError` (names not yet defined); the 7 from Task 4 still PASS.

- [ ] **Step 3: Append the length functions to `geometry.py`**

Append to `backend/sizing/geometry.py`:

```python
LEFT_ELBOW, RIGHT_ELBOW = 13, 14
LEFT_WRIST, RIGHT_WRIST = 15, 16
LEFT_ANKLE, RIGHT_ANKLE = 27, 28


def _dist_px(a: Landmark, b: Landmark, image_width_px: int, image_height_px: int) -> float:
    return math.hypot((a.x - b.x) * image_width_px, (a.y - b.y) * image_height_px)


def shoulder_width_cm(landmarks: list[Landmark], image_width_px: int, image_height_px: int, cm_per_px: float, shoulder_factor: float) -> float:
    """MediaPipe's shoulder landmarks are joint centers, not the outer
    shoulder edge -- `shoulder_factor` (config default 1.12) corrects for that.
    """
    px = _dist_px(landmarks[LEFT_SHOULDER], landmarks[RIGHT_SHOULDER], image_width_px, image_height_px)
    return px * cm_per_px * shoulder_factor


def arm_lengths_cm(landmarks: list[Landmark], image_width_px: int, image_height_px: int, cm_per_px: float) -> tuple[float, float]:
    """Returns (left_arm_cm, right_arm_cm) -- shoulder->elbow->wrist, each
    side independently, so callers can check left/right symmetry."""
    def one_side(shoulder_i, elbow_i, wrist_i):
        return (
            _dist_px(landmarks[shoulder_i], landmarks[elbow_i], image_width_px, image_height_px)
            + _dist_px(landmarks[elbow_i], landmarks[wrist_i], image_width_px, image_height_px)
        ) * cm_per_px

    return one_side(LEFT_SHOULDER, LEFT_ELBOW, LEFT_WRIST), one_side(RIGHT_SHOULDER, RIGHT_ELBOW, RIGHT_WRIST)


def torso_length_cm(landmarks: list[Landmark], image_height_px: int, cm_per_px: float) -> float:
    shoulder_y = (landmarks[LEFT_SHOULDER].y + landmarks[RIGHT_SHOULDER].y) / 2 * image_height_px
    hip_y = (landmarks[LEFT_HIP].y + landmarks[RIGHT_HIP].y) / 2 * image_height_px
    return (hip_y - shoulder_y) * cm_per_px


def inseam_cm(landmarks: list[Landmark], image_height_px: int, cm_per_px: float, inseam_factor: float) -> float:
    hip_y = (landmarks[LEFT_HIP].y + landmarks[RIGHT_HIP].y) / 2 * image_height_px
    ankle_y = (landmarks[LEFT_ANKLE].y + landmarks[RIGHT_ANKLE].y) / 2 * image_height_px
    return (ankle_y - hip_y) * cm_per_px * inseam_factor
```

- [ ] **Step 4: Run tests to verify they pass**

Run: `pytest tests/backend/sizing/test_geometry.py -v`
Expected: PASS (11/11)

- [ ] **Step 5: Commit**

```bash
git add backend/sizing/geometry.py tests/backend/sizing/test_geometry.py
git commit -m "feat: add shoulder/arm/torso/inseam length formulas"
```

---

### Task 6: `aggregate.py`

**Files:**
- Create: `backend/sizing/aggregate.py`
- Test: `tests/backend/sizing/test_aggregate.py`

**Interfaces:**
- Produces: `aggregate_frames(frame_measurements: list[dict], mad_outlier_multiplier: float) -> tuple[dict, int]`
  (aggregated per-key medians, and the minimum surviving-frame count across keys).
  Used by `pipeline.py` (Task 8).

- [ ] **Step 1: Write the failing tests**

Create `tests/backend/sizing/test_aggregate.py`:

```python
from backend.sizing.aggregate import aggregate_frames


def test_aggregate_frames_drops_an_obvious_outlier():
    frames = [{"chest_cm": v} for v in [90.0, 91.0, 89.5, 90.5, 200.0]]  # 200 is the outlier

    aggregated, surviving = aggregate_frames(frames, mad_outlier_multiplier=3.0)

    assert aggregated["chest_cm"] == 90.0  # median of the 4 non-outlier values... 
    assert surviving == 4


def test_aggregate_frames_handles_all_identical_values_without_dividing_by_zero():
    frames = [{"waist_cm": 80.0} for _ in range(10)]

    aggregated, surviving = aggregate_frames(frames, mad_outlier_multiplier=3.0)

    assert aggregated["waist_cm"] == 80.0
    assert surviving == 10


def test_aggregate_frames_handles_multiple_keys_independently():
    frames = [
        {"chest_cm": 90.0, "waist_cm": 70.0},
        {"chest_cm": 91.0, "waist_cm": 71.0},
        {"chest_cm": 89.0, "waist_cm": 500.0},  # outlier only in waist_cm
    ]

    aggregated, surviving = aggregate_frames(frames, mad_outlier_multiplier=1.0)

    assert aggregated["chest_cm"] == 90.0
    assert aggregated["waist_cm"] == 70.0
    assert surviving == 2  # waist_cm's outlier removal leaves the fewest survivors
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `pytest tests/backend/sizing/test_aggregate.py -v`
Expected: FAIL with `ModuleNotFoundError: No module named 'backend.sizing.aggregate'`

- [ ] **Step 3: Implement `aggregate.py`**

Create `backend/sizing/aggregate.py`:

```python
"""Per-frame -> single-view aggregation: median across accepted frames,
after dropping values more than `mad_outlier_multiplier` x MAD from the
per-key median.
"""
import statistics


def aggregate_frames(frame_measurements: list[dict], mad_outlier_multiplier: float) -> tuple[dict, int]:
    """`frame_measurements` is one {key: float} dict per accepted frame, all
    sharing the same keys. Returns (aggregated, surviving_count) --
    `surviving_count` is the smallest number of frames that survived outlier
    removal across all keys (each key's outliers are independent), so
    callers can compare it against `min_valid_frames` to decide whether this
    view needs a retake.
    """
    keys = frame_measurements[0].keys()
    aggregated: dict = {}
    surviving_count = len(frame_measurements)

    for key in keys:
        values = [frame[key] for frame in frame_measurements]
        median = statistics.median(values)
        mad = statistics.median([abs(v - median) for v in values])

        if mad == 0:
            survivors = values
        else:
            survivors = [v for v in values if abs(v - median) <= mad_outlier_multiplier * mad]

        aggregated[key] = statistics.median(survivors) if survivors else median
        surviving_count = min(surviving_count, len(survivors))

    return aggregated, surviving_count
```

- [ ] **Step 4: Run tests to verify they pass**

Run: `pytest tests/backend/sizing/test_aggregate.py -v`
Expected: PASS (3/3)

- [ ] **Step 5: Commit**

```bash
git add backend/sizing/aggregate.py tests/backend/sizing/test_aggregate.py
git commit -m "feat: add median+MAD-outlier-removal frame aggregation"
```

---

### Task 7: `validate.py`

**Files:**
- Create: `backend/sizing/validate.py`
- Test: `tests/backend/sizing/test_validate.py`

**Interfaces:**
- Produces: `validate_measurements(measurements: dict, config: dict) -> list[str]` (empty list = all checks passed).
  Used by `pipeline.py` (Task 8).

- [ ] **Step 1: Write the failing tests**

Create `tests/backend/sizing/test_validate.py`:

```python
from backend.sizing.validate import validate_measurements

CONFIG = {
    "plausible_ranges_cm": {
        "chest_cm": [60, 160],
        "waist_cm": [50, 150],
        "hip_cm": [70, 170],
        "neck_cm": [25, 55],
        "shoulder_cm": [30, 60],
    },
}


def test_validate_passes_a_plausible_set():
    measurements = {
        "chest_cm": 100.0, "waist_cm": 85.0, "hip_cm": 100.0,
        "chest_width_cm": 50.0, "chest_depth_cm": 25.0,
        "left_arm_cm": 60.0, "right_arm_cm": 61.0,
    }

    assert validate_measurements(measurements, CONFIG) == []


def test_validate_flags_a_value_outside_its_plausible_range():
    measurements = {"chest_cm": 300.0}

    problems = validate_measurements(measurements, CONFIG)

    assert any("chest_cm" in p for p in problems)


def test_validate_flags_depth_not_smaller_than_width():
    measurements = {"chest_width_cm": 40.0, "chest_depth_cm": 45.0}

    problems = validate_measurements(measurements, CONFIG)

    assert any("depth" in p for p in problems)


def test_validate_flags_waist_too_close_to_or_larger_than_chest():
    measurements = {"chest_cm": 90.0, "waist_cm": 130.0}  # > 1.3x chest

    problems = validate_measurements(measurements, CONFIG)

    assert any("waist" in p for p in problems)


def test_validate_flags_asymmetric_arm_lengths():
    measurements = {"left_arm_cm": 60.0, "right_arm_cm": 80.0}

    problems = validate_measurements(measurements, CONFIG)

    assert any("arm" in p for p in problems)
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `pytest tests/backend/sizing/test_validate.py -v`
Expected: FAIL with `ModuleNotFoundError: No module named 'backend.sizing.validate'`

- [ ] **Step 3: Implement `validate.py`**

Create `backend/sizing/validate.py`:

```python
"""Plausibility checks run on the final aggregated measurement set before
the pipeline returns it. Never raises -- returns a list of human-readable
problem strings (empty = everything passed)."""


def validate_measurements(measurements: dict, config: dict) -> list[str]:
    problems: list[str] = []

    for key, (low, high) in config["plausible_ranges_cm"].items():
        if key in measurements and not (low <= measurements[key] <= high):
            problems.append(f"{key}={measurements[key]:.1f} is outside the plausible {low}-{high}cm range")

    if "chest_width_cm" in measurements and "chest_depth_cm" in measurements:
        if measurements["chest_depth_cm"] >= measurements["chest_width_cm"]:
            problems.append("chest depth should be smaller than chest width")

    if "waist_cm" in measurements and "chest_cm" in measurements:
        if measurements["waist_cm"] > measurements["chest_cm"] * 1.3:
            problems.append("waist is implausibly large relative to chest (>1.3x)")

    if "hip_cm" in measurements and "waist_cm" in measurements:
        if measurements["hip_cm"] < measurements["waist_cm"] * 0.8:
            problems.append("hip is implausibly small relative to waist (<0.8x)")

    if "left_arm_cm" in measurements and "right_arm_cm" in measurements:
        left, right = measurements["left_arm_cm"], measurements["right_arm_cm"]
        if max(left, right) > 0 and abs(left - right) > 0.1 * max(left, right):
            problems.append("left/right arm lengths differ by more than 10%")

    return problems
```

- [ ] **Step 4: Run tests to verify they pass**

Run: `pytest tests/backend/sizing/test_validate.py -v`
Expected: PASS (5/5)

- [ ] **Step 5: Commit**

```bash
git add backend/sizing/validate.py tests/backend/sizing/test_validate.py
git commit -m "feat: add measurement plausibility validation"
```

---

### Task 8: `pipeline.py` — the public entry point

**Files:**
- Create: `backend/sizing/pipeline.py`
- Test: `tests/backend/sizing/test_pipeline.py`

**Interfaces:**
- Consumes: `compute_cm_per_px` (Task 3); `level_search_rows_px, torso_center_x_px, scan_width_px, ramanujan_circumference, shoulder_width_cm, arm_lengths_cm, torso_length_cm, inseam_cm` (Tasks 4-5); `aggregate_frames` (Task 6); `validate_measurements` (Task 7); `clean_mask` (Task 2).
- Produces: `load_config() -> dict`, `run_measurement_pipeline(front_accepted: list[tuple], side_accepted: list[tuple], height_cm: float, config: dict) -> dict`.
  Each item in `front_accepted`/`side_accepted` is `(landmarks: list[Landmark], mask: np.ndarray, image_width_px: int, image_height_px: int)`.
  Return value is either a result dict containing at least `{chest_cm, waist_cm, hip_cm}` (all `float`, rounded to 1 decimal) plus extras, or `{"state": "retake", "view": "front"|"side", "message": str}`.
  Used by `backend/api/sizing.py`'s `/ws/measure` (Task 11).

- [ ] **Step 1: Write the failing tests**

Create `tests/backend/sizing/test_pipeline.py`:

```python
import numpy as np
import pytest

from backend.pose.estimator import Landmark
from backend.sizing.pipeline import load_config, run_measurement_pipeline

NOSE = 0
MOUTH_LEFT, MOUTH_RIGHT = 9, 10
LEFT_SHOULDER, RIGHT_SHOULDER = 11, 12
LEFT_ELBOW, RIGHT_ELBOW = 13, 14
LEFT_WRIST, RIGHT_WRIST = 15, 16
LEFT_HIP, RIGHT_HIP = 23, 24
LEFT_ANKLE, RIGHT_ANKLE = 27, 28
LEFT_HEEL, RIGHT_HEEL = 29, 30
LEFT_FOOT_INDEX, RIGHT_FOOT_INDEX = 31, 32

IMG_W, IMG_H = 400, 1000


def _synthetic_landmarks() -> list[Landmark]:
    """A simple, internally-consistent standing pose: head at the top,
    shoulders at 20%, hips at 50%, ankles at 95% of image height."""
    lm = [Landmark(x=0.5, y=0.5, z=0.0, visibility=1.0) for _ in range(33)]
    lm[NOSE] = Landmark(x=0.5, y=0.08, z=0.0, visibility=1.0)
    lm[MOUTH_LEFT] = Landmark(x=0.48, y=0.12, z=0.0, visibility=1.0)
    lm[MOUTH_RIGHT] = Landmark(x=0.52, y=0.12, z=0.0, visibility=1.0)
    lm[LEFT_SHOULDER] = Landmark(x=0.35, y=0.20, z=0.0, visibility=1.0)
    lm[RIGHT_SHOULDER] = Landmark(x=0.65, y=0.20, z=0.0, visibility=1.0)
    lm[LEFT_ELBOW] = Landmark(x=0.30, y=0.35, z=0.0, visibility=1.0)
    lm[RIGHT_ELBOW] = Landmark(x=0.70, y=0.35, z=0.0, visibility=1.0)
    lm[LEFT_WRIST] = Landmark(x=0.28, y=0.48, z=0.0, visibility=1.0)
    lm[RIGHT_WRIST] = Landmark(x=0.72, y=0.48, z=0.0, visibility=1.0)
    lm[LEFT_HIP] = Landmark(x=0.42, y=0.50, z=0.0, visibility=1.0)
    lm[RIGHT_HIP] = Landmark(x=0.58, y=0.50, z=0.0, visibility=1.0)
    lm[LEFT_ANKLE] = Landmark(x=0.45, y=0.93, z=0.0, visibility=1.0)
    lm[RIGHT_ANKLE] = Landmark(x=0.55, y=0.93, z=0.0, visibility=1.0)
    for i in (LEFT_HEEL, RIGHT_HEEL, LEFT_FOOT_INDEX, RIGHT_FOOT_INDEX):
        lm[i] = Landmark(x=0.5, y=0.95, z=0.0, visibility=1.0)
    return lm


def _synthetic_mask(width_px: int) -> np.ndarray:
    """A simple constant-width vertical band from 5% to 95% of image height,
    wide enough to comfortably contain the synthetic landmarks' torso."""
    mask = np.zeros((IMG_H, IMG_W), dtype=np.uint8)
    x0, x1 = (IMG_W - width_px) // 2, (IMG_W + width_px) // 2
    mask[int(IMG_H * 0.05):int(IMG_H * 0.95), x0:x1] = 255
    return mask


def _accepted_frames(width_px: int, count: int = 25) -> list[tuple]:
    landmarks = _synthetic_landmarks()
    mask = _synthetic_mask(width_px)
    return [(landmarks, mask, IMG_W, IMG_H) for _ in range(count)]


def test_load_config_has_the_expected_top_level_keys():
    config = load_config()

    assert "frames_per_view" in config
    assert "plausible_ranges_cm" in config
    assert "correction_factors" in config


def test_pipeline_output_is_a_superset_of_the_legacy_schema():
    config = load_config()
    front = _accepted_frames(width_px=200)  # front view: wide (width)
    side = _accepted_frames(width_px=120)    # side view: narrower (depth)

    result = run_measurement_pipeline(front, side, height_cm=175, config=config)

    assert {"chest_cm", "waist_cm", "hip_cm"} <= result.keys()
    for key in ("chest_cm", "waist_cm", "hip_cm"):
        assert isinstance(result[key], float)


def test_pipeline_requests_a_retake_when_too_few_frames_survive_outlier_removal():
    config = load_config()
    landmarks = _synthetic_landmarks()
    mask = _synthetic_mask(200)
    # Only 5 near-identical frames, far fewer than min_valid_frames (20) --
    # this view can never produce a trustworthy aggregate.
    front = [(landmarks, mask, IMG_W, IMG_H) for _ in range(5)]
    side = _accepted_frames(width_px=120)

    result = run_measurement_pipeline(front, side, height_cm=175, config=config)

    assert result.get("state") == "retake"
    assert result.get("view") == "front"
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `pytest tests/backend/sizing/test_pipeline.py -v`
Expected: FAIL with `ModuleNotFoundError: No module named 'backend.sizing.pipeline'`

- [ ] **Step 3: Implement `pipeline.py`**

Create `backend/sizing/pipeline.py`:

```python
"""Public entry point for the dual-view measurement pipeline: aggregates
accepted front+side frames, combines front-view widths with side-view
depths into circumferences via Ramanujan's approximation, and validates
the result -- returning either the final measurement dict or a
"retake this view" result.
"""
import json
from pathlib import Path

from backend.sizing.aggregate import aggregate_frames
from backend.sizing.geometry import (
    arm_lengths_cm,
    inseam_cm,
    level_search_rows_px,
    ramanujan_circumference,
    scan_width_px,
    shoulder_width_cm,
    torso_center_x_px,
    torso_length_cm,
)
from backend.sizing.scale import compute_cm_per_px
from backend.sizing.validate import validate_measurements

_CONFIG_PATH = Path(__file__).resolve().parent / "measurement_config.json"

_LEVELS = ("neck", "chest", "waist", "hip")
_WIDEST_BY_LEVEL = {"neck": True, "chest": True, "waist": False, "hip": True}


def load_config() -> dict:
    return json.loads(_CONFIG_PATH.read_text())


def _per_frame_measurements(landmarks, mask, image_width_px: int, image_height_px: int, height_cm: float, config: dict) -> dict:
    cm_per_px = compute_cm_per_px(mask, landmarks, image_height_px, height_cm)
    rows = level_search_rows_px(landmarks, image_height_px, config["level_ratios"])
    center_x = torso_center_x_px(landmarks, image_width_px)

    out = {}
    for level in _LEVELS:
        width_px = scan_width_px(mask, rows[f"{level}_search"], center_x, widest=_WIDEST_BY_LEVEL[level])
        out[f"{level}_cm"] = (width_px or 0) * cm_per_px

    factors = config["correction_factors"]
    out["shoulder_cm"] = shoulder_width_cm(landmarks, image_width_px, image_height_px, cm_per_px, factors["shoulder_factor"])
    left_arm, right_arm = arm_lengths_cm(landmarks, image_width_px, image_height_px, cm_per_px)
    out["left_arm_cm"], out["right_arm_cm"] = left_arm, right_arm
    out["torso_cm"] = torso_length_cm(landmarks, image_height_px, cm_per_px)
    out["inseam_cm"] = inseam_cm(landmarks, image_height_px, cm_per_px, factors["inseam_factor"])
    return out


def run_measurement_pipeline(front_accepted: list[tuple], side_accepted: list[tuple], height_cm: float, config: dict) -> dict:
    front_per_frame = [_per_frame_measurements(lm, mask, w, h, height_cm, config) for lm, mask, w, h in front_accepted]
    side_per_frame = [_per_frame_measurements(lm, mask, w, h, height_cm, config) for lm, mask, w, h in side_accepted]

    front_agg, front_n = aggregate_frames(front_per_frame, config["mad_outlier_multiplier"])
    side_agg, side_n = aggregate_frames(side_per_frame, config["mad_outlier_multiplier"])

    if front_n < config["min_valid_frames"]:
        return {"state": "retake", "view": "front", "message": "Not enough stable frames captured -- please retake the front view."}
    if side_n < config["min_valid_frames"]:
        return {"state": "retake", "view": "side", "message": "Not enough stable frames captured -- please retake the side view."}

    factors = config["correction_factors"]
    combined: dict = {"height_cm": round(height_cm, 1)}
    for level in _LEVELS:
        a, b = front_agg[f"{level}_cm"] / 2, side_agg[f"{level}_cm"] / 2
        combined[f"{level}_width_cm"] = front_agg[f"{level}_cm"]
        combined[f"{level}_depth_cm"] = side_agg[f"{level}_cm"]
        combined[f"{level}_cm"] = ramanujan_circumference(a, b) * factors[f"{level}_factor"]

    for key in ("shoulder_cm", "left_arm_cm", "right_arm_cm", "torso_cm", "inseam_cm"):
        combined[key] = front_agg[key]

    problems = validate_measurements(combined, config)
    if problems:
        return {"state": "retake", "view": "front_or_side", "message": "; ".join(problems)}

    # Final schema: legacy-compatible keys + extras, rounded, internal
    # *_width_cm/*_depth_cm scratch values dropped (they were only needed
    # for the depth<width validation check above).
    result = {
        "chest_cm": round(combined["chest_cm"], 1),
        "waist_cm": round(combined["waist_cm"], 1),
        "hip_cm": round(combined["hip_cm"], 1),
        "neck_cm": round(combined["neck_cm"], 1),
        "shoulder_cm": round(combined["shoulder_cm"], 1),
        "sleeve_cm": round((combined["left_arm_cm"] + combined["right_arm_cm"]) / 2, 1),
        "torso_cm": round(combined["torso_cm"], 1),
        "inseam_cm": round(combined["inseam_cm"], 1),
        "height_cm": combined["height_cm"],
    }
    return result
```

- [ ] **Step 4: Run tests to verify they pass**

Run: `pytest tests/backend/sizing/test_pipeline.py -v`
Expected: PASS (3/3). If `test_pipeline_output_is_a_superset_of_the_legacy_schema`
fails validation (e.g. the synthetic constant-width mask makes waist==chest,
tripping a ratio check), adjust the synthetic mask's width per-level in the
test fixture (e.g. make the mask slightly narrower in the waist band) rather
than loosening `validate.py` -- the test fixture's job is to describe a
plausible body, not to force a pass.

- [ ] **Step 5: Commit**

```bash
git add backend/sizing/pipeline.py tests/backend/sizing/test_pipeline.py
git commit -m "feat: add dual-view measurement pipeline orchestrator"
```

---

### Task 9: `capture_state.py` — per-view capture gating state machine

**Files:**
- Create: `backend/sizing/capture_state.py`
- Test: `tests/backend/sizing/test_capture_state.py`

**Interfaces:**
- Consumes: `row_run_through_x, vertical_extent` (Task 2); `LEFT_SHOULDER, RIGHT_SHOULDER, LEFT_HIP, RIGHT_HIP` (`backend.reconstruction_3d.skeleton`).
- Produces: `CaptureState` (Enum: `WAITING_FOR_BODY, ADJUST_DISTANCE, HOLD_POSE, CAPTURING, DONE`),
  `ViewCapture` class with `__init__(self, view: str, config: dict, reference_shoulder_width_px: float | None = None)`,
  `.submit_frame(landmarks, mask, image_width_px, image_height_px) -> dict` (keys: `state, message, accepted_count, done`),
  `.accepted: list[tuple]`, `.shoulder_width_px() -> float`.
  Used by `backend/api/sizing.py`'s `/ws/measure` (Task 11).

- [ ] **Step 1: Write the failing tests**

Create `tests/backend/sizing/test_capture_state.py`:

```python
import numpy as np

from backend.pose.estimator import Landmark
from backend.sizing.capture_state import CaptureState, ViewCapture
from backend.sizing.pipeline import load_config

LEFT_SHOULDER, RIGHT_SHOULDER = 11, 12
LEFT_HIP, RIGHT_HIP = 23, 24

CONFIG = load_config()
IMG_W, IMG_H = 400, 1000


def _good_landmarks() -> list[Landmark]:
    """A centered, correctly-proportioned, arms-away front pose that should
    pass every gate."""
    lm = [Landmark(x=0.5, y=0.5, z=0.0, visibility=1.0) for _ in range(33)]
    lm[0] = Landmark(x=0.5, y=0.08, z=0.0, visibility=1.0)  # nose
    lm[LEFT_SHOULDER] = Landmark(x=0.40, y=0.20, z=0.0, visibility=1.0)
    lm[RIGHT_SHOULDER] = Landmark(x=0.60, y=0.20, z=0.0, visibility=1.0)
    lm[LEFT_HIP] = Landmark(x=0.45, y=0.50, z=0.0, visibility=1.0)
    lm[RIGHT_HIP] = Landmark(x=0.55, y=0.50, z=0.0, visibility=1.0)
    for i in (27, 28, 29, 30, 31, 32):  # ankles/heels/foot-index
        lm[i] = Landmark(x=0.5, y=0.90, z=0.0, visibility=1.0)
    return lm


def _good_mask() -> np.ndarray:
    """Body spans 10%-90% of frame height (80% -- inside the 70-92% gate),
    and is comfortably narrower than 1.6x the synthetic shoulder width at
    chest height, so the arms-away-from-torso check passes."""
    mask = np.zeros((IMG_H, IMG_W), dtype=np.uint8)
    mask[int(IMG_H * 0.10):int(IMG_H * 0.90), 150:250] = 255
    return mask


def test_waiting_for_body_when_no_landmarks_detected():
    view = ViewCapture("front", CONFIG)

    status = view.submit_frame([], None, IMG_W, IMG_H)

    assert status["state"] == CaptureState.WAITING_FOR_BODY.value
    assert status["accepted_count"] == 0


def test_adjust_distance_when_body_too_small_in_frame():
    view = ViewCapture("front", CONFIG)
    mask = np.zeros((IMG_H, IMG_W), dtype=np.uint8)
    mask[400:600, 150:250] = 255  # only 20% of frame height

    status = view.submit_frame(_good_landmarks(), mask, IMG_W, IMG_H)

    assert status["state"] == CaptureState.ADJUST_DISTANCE.value


def test_accepts_a_good_frame_and_increments_count():
    view = ViewCapture("front", CONFIG)

    status = view.submit_frame(_good_landmarks(), _good_mask(), IMG_W, IMG_H)

    assert status["accepted_count"] == 1
    assert status["state"] == CaptureState.CAPTURING.value


def test_reaches_done_after_frames_per_view_good_frames():
    view = ViewCapture("front", CONFIG)
    landmarks, mask = _good_landmarks(), _good_mask()

    status = None
    for _ in range(CONFIG["frames_per_view"]):
        status = view.submit_frame(landmarks, mask, IMG_W, IMG_H)

    assert status["done"] is True
    assert status["state"] == CaptureState.DONE.value
    assert len(view.accepted) == CONFIG["frames_per_view"]


def test_side_view_rejects_a_frontal_pose_as_not_in_profile():
    front_shoulder_width_px = abs(0.60 - 0.40) * IMG_W  # matches _good_landmarks()
    view = ViewCapture("side", CONFIG, reference_shoulder_width_px=front_shoulder_width_px)

    status = view.submit_frame(_good_landmarks(), _good_mask(), IMG_W, IMG_H)

    assert status["state"] == CaptureState.HOLD_POSE.value
    assert status["accepted_count"] == 0
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `pytest tests/backend/sizing/test_capture_state.py -v`
Expected: FAIL with `ModuleNotFoundError: No module named 'backend.sizing.capture_state'`

- [ ] **Step 3: Implement `capture_state.py`**

Create `backend/sizing/capture_state.py`:

```python
"""Per-connection, per-view capture gating state machine: decides whether
an incoming frame is good enough to accept, and what guidance to show the
user otherwise.
"""
import statistics
from dataclasses import dataclass, field
from enum import Enum

from backend.pose.estimator import Landmark
from backend.reconstruction_3d.skeleton import LEFT_HIP, LEFT_SHOULDER, RIGHT_HIP, RIGHT_SHOULDER
from backend.sizing.mask_utils import row_run_through_x, vertical_extent

NOSE = 0
LEFT_ANKLE, RIGHT_ANKLE = 27, 28
LEFT_HEEL, RIGHT_HEEL = 29, 30
LEFT_FOOT_INDEX, RIGHT_FOOT_INDEX = 31, 32

REQUIRED_LANDMARKS = (
    NOSE, LEFT_SHOULDER, RIGHT_SHOULDER, LEFT_HIP, RIGHT_HIP,
    LEFT_ANKLE, RIGHT_ANKLE, LEFT_HEEL, RIGHT_HEEL, LEFT_FOOT_INDEX, RIGHT_FOOT_INDEX,
)


class CaptureState(Enum):
    WAITING_FOR_BODY = "waiting_for_body"
    ADJUST_DISTANCE = "adjust_distance"
    HOLD_POSE = "hold_pose"
    CAPTURING = "capturing"
    DONE = "done"


@dataclass
class _GateResult:
    ok: bool
    state: CaptureState
    message: str


def _check_gates(landmarks, mask, view: str, image_width_px: int, image_height_px: int,
                  recent_positions: list[tuple[float, float]], config: dict,
                  reference_shoulder_width_px: float | None) -> _GateResult:
    if not landmarks or not all(landmarks[i].visibility > config["visibility_threshold"] for i in REQUIRED_LANDMARKS):
        return _GateResult(False, CaptureState.WAITING_FOR_BODY, "Step into frame -- head to feet must be visible.")

    if mask is None:
        return _GateResult(False, CaptureState.WAITING_FOR_BODY, "Can't see your outline clearly -- check lighting.")

    extent = vertical_extent(mask)
    if extent is None:
        return _GateResult(False, CaptureState.WAITING_FOR_BODY, "Can't see your outline clearly -- check lighting.")

    body_height_px = extent[1] - extent[0]
    ratio = body_height_px / image_height_px
    if ratio < config["body_height_ratio_min"]:
        return _GateResult(False, CaptureState.ADJUST_DISTANCE, "Step closer to the camera.")
    if ratio > config["body_height_ratio_max"]:
        return _GateResult(False, CaptureState.ADJUST_DISTANCE, "Step back from the camera.")

    mid_hip_x = (landmarks[LEFT_HIP].x + landmarks[RIGHT_HIP].x) / 2
    half_band = config["center_band_fraction"] / 2
    if not (0.5 - half_band <= mid_hip_x <= 0.5 + half_band):
        return _GateResult(False, CaptureState.ADJUST_DISTANCE, "Center yourself in the frame.")

    pose_ok, pose_message = _check_pose(landmarks, mask, view, image_width_px, image_height_px, config, reference_shoulder_width_px)
    if not pose_ok:
        return _GateResult(False, CaptureState.HOLD_POSE, pose_message)

    shoulder_mid_px = (
        (landmarks[LEFT_SHOULDER].x + landmarks[RIGHT_SHOULDER].x) / 2 * image_width_px,
        (landmarks[LEFT_SHOULDER].y + landmarks[RIGHT_SHOULDER].y) / 2 * image_height_px,
    )
    recent_positions.append(shoulder_mid_px)
    del recent_positions[:-config["stillness_window"]]
    if len(recent_positions) >= config["stillness_window"]:
        xs, ys = [p[0] for p in recent_positions], [p[1] for p in recent_positions]
        movement = (max(xs) - min(xs)) + (max(ys) - min(ys))
        if movement > config["stillness_threshold_px"]:
            return _GateResult(False, CaptureState.HOLD_POSE, "Hold still.")

    return _GateResult(True, CaptureState.CAPTURING, "Capturing...")


def _check_pose(landmarks, mask, view: str, image_width_px: int, image_height_px: int,
                 config: dict, reference_shoulder_width_px: float | None) -> tuple[bool, str]:
    if view == "front":
        shoulder_width_px = abs(landmarks[LEFT_SHOULDER].x - landmarks[RIGHT_SHOULDER].x) * image_width_px
        shoulder_y_gap_px = abs(landmarks[LEFT_SHOULDER].y - landmarks[RIGHT_SHOULDER].y) * image_height_px
        if shoulder_width_px > 0 and shoulder_y_gap_px > config["shoulder_level_tolerance_fraction"] * shoulder_width_px:
            return False, "Keep your shoulders level."

        shoulder_y_px = min(landmarks[LEFT_SHOULDER].y, landmarks[RIGHT_SHOULDER].y) * image_height_px
        hip_y_px = (landmarks[LEFT_HIP].y + landmarks[RIGHT_HIP].y) / 2 * image_height_px
        chest_row = int(shoulder_y_px + 0.25 * (hip_y_px - shoulder_y_px))
        center_x = int((landmarks[LEFT_HIP].x + landmarks[RIGHT_HIP].x) / 2 * image_width_px)
        run = row_run_through_x(mask, chest_row, center_x)
        if run is not None and shoulder_width_px > 0:
            chest_width_px = run[1] - run[0]
            if chest_width_px > config["arm_touching_width_ratio"] * shoulder_width_px:
                return False, "Move your arms away from your body."
        return True, "Hold still."

    # side view: in a true profile, both shoulder landmarks sit at
    # (almost) the same x -- a large x-gap means the person isn't turned.
    shoulder_x_gap_px = abs(landmarks[LEFT_SHOULDER].x - landmarks[RIGHT_SHOULDER].x) * image_width_px
    if reference_shoulder_width_px and shoulder_x_gap_px > config["profile_overlap_fraction"] * reference_shoulder_width_px:
        return False, "Turn fully to your side."
    return True, "Hold still."


@dataclass
class ViewCapture:
    view: str
    config: dict
    reference_shoulder_width_px: float | None = None
    state: CaptureState = CaptureState.WAITING_FOR_BODY
    accepted: list[tuple] = field(default_factory=list)
    _recent_positions: list[tuple[float, float]] = field(default_factory=list)

    def shoulder_width_px(self) -> float:
        """Median shoulder-width (px) across this view's accepted frames --
        used as the side view's `reference_shoulder_width_px`."""
        widths = [abs(lm[LEFT_SHOULDER].x - lm[RIGHT_SHOULDER].x) * w for lm, _, w, _ in self.accepted]
        return statistics.median(widths)

    def submit_frame(self, landmarks, mask, image_width_px: int, image_height_px: int) -> dict:
        if self.state == CaptureState.DONE:
            return self._status("This view is already complete.")

        gate = _check_gates(
            landmarks, mask, self.view, image_width_px, image_height_px,
            self._recent_positions, self.config, self.reference_shoulder_width_px,
        )
        self.state = gate.state
        if not gate.ok:
            return self._status(gate.message)

        self.accepted.append((landmarks, mask, image_width_px, image_height_px))
        if len(self.accepted) >= self.config["frames_per_view"]:
            self.state = CaptureState.DONE
            return self._status("View complete.")
        return self._status(gate.message)

    def _status(self, message: str) -> dict:
        return {
            "state": self.state.value,
            "message": message,
            "accepted_count": len(self.accepted),
            "done": self.state == CaptureState.DONE,
        }
```

- [ ] **Step 4: Run tests to verify they pass**

Run: `pytest tests/backend/sizing/test_capture_state.py -v`
Expected: PASS (5/5)

- [ ] **Step 5: Commit**

```bash
git add backend/sizing/capture_state.py tests/backend/sizing/test_capture_state.py
git commit -m "feat: add per-view capture gating state machine"
```

---

### Task 10: Heavy-model pose landmarker path (isolated from the AR try-on path)

**Files:**
- Modify: `backend/pose/estimator.py`
- Test: `tests/backend/pose/test_estimator.py` (append)

**Interfaces:**
- Produces (appended): `get_landmarks_heavy(frame: np.ndarray) -> list[Landmark]`, `get_body_mask_heavy(frame: np.ndarray) -> np.ndarray | None`.
  Used by `backend/api/sizing.py`'s `/ws/measure` (Task 11).
- The existing `get_landmarks(frame)` / `get_body_mask(frame)` keep their current behavior and model (lite) unchanged -- this task only adds, never edits, those two functions or `_landmarker`/`_options`/`_detect`.

- [ ] **Step 1: Download the heavy model asset**

Run (PowerShell):
```powershell
Invoke-WebRequest -Uri "https://storage.googleapis.com/mediapipe-models/pose_landmarker/pose_landmarker_heavy/float16/latest/pose_landmarker_heavy.task" -OutFile "ml/models/pose_landmarker_heavy.task"
```
Confirm the file exists and is non-trivial in size (tens of MB):
Run: `Get-Item ml/models/pose_landmarker_heavy.task | Select-Object Length`

- [ ] **Step 2: Write the failing test**

Append to `tests/backend/pose/test_estimator.py`:

```python
from backend.pose.estimator import get_body_mask_heavy, get_landmarks_heavy


def test_get_landmarks_heavy_returns_33_landmarks_for_known_image():
    frame = cv2.imread(str(FIXTURE_PATH))

    landmarks = get_landmarks_heavy(frame)

    assert len(landmarks) == 33
    for lm in landmarks:
        assert 0.0 <= lm.visibility <= 1.0


def test_get_landmarks_heavy_returns_empty_list_when_no_person_present():
    blank_frame = np.zeros((480, 640, 3), dtype=np.uint8)

    assert get_landmarks_heavy(blank_frame) == []


def test_get_body_mask_heavy_returns_a_frame_sized_mask_for_known_image():
    frame = cv2.imread(str(FIXTURE_PATH))

    mask = get_body_mask_heavy(frame)

    assert mask is not None
    assert mask.shape[:2] == frame.shape[:2]


def test_existing_lite_path_is_unaffected():
    """Regression guard: the lite-model path this task must not touch."""
    frame = cv2.imread(str(FIXTURE_PATH))

    landmarks = get_landmarks(frame)

    assert len(landmarks) == 33
```

- [ ] **Step 3: Run tests to verify they fail**

Run: `pytest tests/backend/pose/test_estimator.py -v`
Expected: the 3 new tests FAIL with `ImportError`; the pre-existing 2 (including the new regression-guard test's underlying behavior, via the already-passing `test_get_landmarks_returns_33_landmarks_for_known_image`) still PASS.

- [ ] **Step 4: Add the heavy-model path**

In `backend/pose/estimator.py`, after the existing `MODEL_PATH` line, add a
second path constant and, after `_landmarker = vision.PoseLandmarker.create_from_options(_options)`,
add a lazily-created heavy landmarker plus a `_detect` call parametrized by
which landmarker to use. Modify the file like this:

```python
MODEL_PATH = Path(__file__).resolve().parents[2] / "ml" / "models" / "pose_landmarker_lite.task"
HEAVY_MODEL_PATH = Path(__file__).resolve().parents[2] / "ml" / "models" / "pose_landmarker_heavy.task"
```

Change `_detect` to accept a landmarker parameter (defaulting to the
existing lite one, so the existing two public functions need no call-site
changes):

```python
def _detect(frame: np.ndarray, landmarker=None) -> tuple[list[Landmark], np.ndarray | None]:
    landmarker = landmarker or _landmarker
    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb_frame)

    result = landmarker.detect(mp_image)

    if not result.pose_landmarks:
        logger.info("No person detected in frame")
        return [], None

    landmarks = [
        Landmark(x=lm.x, y=lm.y, z=lm.z, visibility=lm.visibility or 0.0)
        for lm in result.pose_landmarks[0]
    ]
    mask = result.segmentation_masks[0].numpy_view() if result.segmentation_masks else None
    return landmarks, mask
```

Then, at the end of the file, add the heavy landmarker (lazily created on
first use, same pattern as `fabric_ml/classifier.py`'s lazy model load, so
importing this module doesn't eagerly load a second multi-tens-of-MB model
that most callers -- AR try-on -- never need) and its two public functions:

```python
_heavy_landmarker = None


def _get_heavy_landmarker():
    global _heavy_landmarker
    if _heavy_landmarker is None:
        heavy_options = vision.PoseLandmarkerOptions(
            base_options=BaseOptions(model_asset_path=str(HEAVY_MODEL_PATH)),
            running_mode=vision.RunningMode.IMAGE,
            num_poses=1,
            output_segmentation_masks=True,
        )
        _heavy_landmarker = vision.PoseLandmarker.create_from_options(heavy_options)
    return _heavy_landmarker


def get_landmarks_heavy(frame: np.ndarray) -> list[Landmark]:
    """Same as get_landmarks(), but using the heavy model for the higher
    accuracy the measurement pipeline needs -- isolated from the lite model
    AR try-on depends on, so this never slows down or changes that path.
    """
    return _detect(frame, landmarker=_get_heavy_landmarker())[0]


def get_body_mask_heavy(frame: np.ndarray) -> np.ndarray | None:
    """Heavy-model counterpart to get_body_mask() -- see get_landmarks_heavy()."""
    return _detect(frame, landmarker=_get_heavy_landmarker())[1]
```

- [ ] **Step 5: Run tests to verify they pass**

Run: `pytest tests/backend/pose/test_estimator.py -v`
Expected: PASS (6/6)

- [ ] **Step 6: Run the full suite to confirm zero regression on the AR try-on path**

Run: `pytest tests/backend/tryon/ tests/backend/api/test_tryon.py -v`
Expected: all still PASS, unchanged pass count from before this task.

- [ ] **Step 7: Commit**

```bash
git add backend/pose/estimator.py tests/backend/pose/test_estimator.py
git commit -m "feat: add isolated heavy-model pose+segmentation path for measurement capture"
```

(`ml/models/pose_landmarker_heavy.task` is gitignored via the existing
`ml/models/` rule in `.gitignore` -- nothing to add there for this task.)

---

### Task 11: `WS /ws/measure` endpoint

**Files:**
- Modify: `backend/api/sizing.py`
- Test: `tests/backend/api/test_sizing_ws.py`

**Interfaces:**
- Consumes: `ViewCapture, CaptureState` (Task 9); `run_measurement_pipeline, load_config` (Task 8); `get_landmarks_heavy, get_body_mask_heavy` (Task 10).
- Produces: `MeasurementSession` dataclass, `validate_height_cm(height_cm: float, config: dict) -> str | None` (returns an error message, or `None` if valid), `handle_measurement_frame(session: MeasurementSession, frame_bytes: bytes, config: dict) -> dict`, and the `WS /ws/measure` route itself.

- [ ] **Step 1: Write the failing tests**

Create `tests/backend/api/test_sizing_ws.py`:

```python
from pathlib import Path

import numpy as np

from backend.api.sizing import MeasurementSession, handle_measurement_frame
from backend.pose.estimator import Landmark
from backend.sizing.capture_state import CaptureState, ViewCapture
from backend.sizing.pipeline import load_config

FIXTURE_PATH = Path(__file__).resolve().parents[3] / "tests" / "fixtures" / "sample_person.jpg"
CONFIG = load_config()


def test_undecodable_bytes_returns_an_error_state():
    session = MeasurementSession(front=ViewCapture("front", CONFIG), height_cm=175)

    response = handle_measurement_frame(session, b"not a jpeg", CONFIG)

    assert response["state"] == "error"


def test_validate_height_cm_rejects_values_outside_the_configured_range():
    from backend.api.sizing import validate_height_cm

    assert validate_height_cm(CONFIG["height_cm_min"] - 1, CONFIG) is not None
    assert validate_height_cm(CONFIG["height_cm_max"] + 1, CONFIG) is not None
    assert validate_height_cm((CONFIG["height_cm_min"] + CONFIG["height_cm_max"]) / 2, CONFIG) is None


def test_routes_to_side_view_once_front_is_done():
    session = MeasurementSession(front=ViewCapture("front", CONFIG), height_cm=175)
    session.front.state = CaptureState.DONE
    landmarks = [Landmark(x=0.5, y=0.5, z=0.0, visibility=1.0) for _ in range(33)]
    mask = np.zeros((100, 100), dtype=np.uint8)
    session.front.accepted = [(landmarks, mask, 100, 100)] * CONFIG["frames_per_view"]

    response = handle_measurement_frame(session, FIXTURE_PATH.read_bytes(), CONFIG)

    assert response["view"] == "side"
    assert session.side is not None


def test_runs_the_pipeline_once_both_views_are_done():
    session = MeasurementSession(front=ViewCapture("front", CONFIG), height_cm=175)
    landmarks = [Landmark(x=0.5, y=0.5, z=0.0, visibility=1.0) for _ in range(33)]
    mask = np.zeros((100, 100), dtype=np.uint8)
    mask[10:90, 20:80] = 255
    accepted = [(landmarks, mask, 100, 100)] * CONFIG["frames_per_view"]
    session.front.state, session.front.accepted = CaptureState.DONE, accepted
    session.side = ViewCapture("side", CONFIG)
    session.side.state, session.side.accepted = CaptureState.DONE, accepted

    response = handle_measurement_frame(session, b"irrelevant -- not decoded on this path", CONFIG)

    assert "state" in response or "chest_cm" in response  # retake or a real result, never a crash
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `pytest tests/backend/api/test_sizing_ws.py -v`
Expected: FAIL with `ImportError: cannot import name 'MeasurementSession' from 'backend.api.sizing'`

- [ ] **Step 3: Implement the handler + route**

In `backend/api/sizing.py`, update the imports at the top of the file:

```python
import base64
from dataclasses import dataclass, field

import cv2
import numpy as np
from fastapi import APIRouter, Form, HTTPException, UploadFile, WebSocket, WebSocketDisconnect
from pydantic import BaseModel

from backend.pose.estimator import get_body_mask_heavy, get_landmarks, get_landmarks_heavy
from backend.sizing.capture_state import CaptureState, ViewCapture
from backend.sizing.measurement_legacy import estimate_measurements_cm
from backend.sizing.ml_layer import predict_size_probabilities
from backend.sizing.pipeline import load_config, run_measurement_pipeline
from backend.sizing.rules import recommend_size_rule_based
```

(this replaces the old `from backend.sizing.measurements import estimate_measurements_cm`
line from Task 1 with the already-updated `measurement_legacy` import, and
adds the new imports needed below.)

Then append to the end of the file:

```python
@dataclass
class MeasurementSession:
    front: ViewCapture
    height_cm: float
    side: ViewCapture | None = None


def validate_height_cm(height_cm: float, config: dict) -> str | None:
    """Returns a human-readable error if `height_cm` is outside the
    configured valid range, or None if it's fine."""
    low, high = config["height_cm_min"], config["height_cm_max"]
    if not (low <= height_cm <= high):
        return f"height_cm must be between {low} and {high}"
    return None


def handle_measurement_frame(session: MeasurementSession, frame_bytes: bytes, config: dict) -> dict:
    """Routes one incoming WS frame to whichever view isn't done yet, or --
    once both are done -- runs the pipeline and returns the final result
    (resetting whichever view the pipeline asks to be retaken).
    """
    if session.front.state == CaptureState.DONE and session.side is not None and session.side.state == CaptureState.DONE:
        result = run_measurement_pipeline(session.front.accepted, session.side.accepted, session.height_cm, config)
        if result.get("state") == "retake":
            if result["view"] in ("front", "front_or_side"):
                session.front = ViewCapture("front", config)
            if result["view"] in ("side", "front_or_side"):
                session.side = None
        return result

    frame = cv2.imdecode(np.frombuffer(frame_bytes, dtype=np.uint8), cv2.IMREAD_COLOR)
    if frame is None:
        return {"state": "error", "message": "could not decode frame", "done": False}

    landmarks = get_landmarks_heavy(frame)
    mask = get_body_mask_heavy(frame)
    h, w = frame.shape[:2]

    if session.front.state != CaptureState.DONE:
        status = session.front.submit_frame(landmarks, mask, w, h)
        status["view"] = "front"
        return status

    if session.side is None:
        session.side = ViewCapture("side", config, reference_shoulder_width_px=session.front.shoulder_width_px())

    status = session.side.submit_frame(landmarks, mask, w, h)
    status["view"] = "side"
    return status


@router.websocket("/ws/measure")
async def measure_stream(websocket: WebSocket, height_cm: float) -> None:
    """Receives one base64-JPEG frame per message (same protocol as
    /ws/tryon), gates it through the front-then-side capture state machine,
    and replies with capture-status JSON until both views are done, then
    replies with the final measurement result (or a retake request).
    """
    config = load_config()
    height_error = validate_height_cm(height_cm, config)
    if height_error is not None:
        await websocket.accept()
        await websocket.send_json({"state": "error", "message": height_error})
        await websocket.close()
        return

    await websocket.accept()
    session = MeasurementSession(front=ViewCapture("front", config), height_cm=height_cm)
    try:
        while True:
            message = await websocket.receive_text()
            response = handle_measurement_frame(session, base64.b64decode(message), config)
            await websocket.send_json(response)
    except WebSocketDisconnect:
        logger.info("Client disconnected from /ws/measure")
```

Add `import logging` and `logger = logging.getLogger(__name__)` near the
top of the file if `backend/api/sizing.py` doesn't already have them (it
currently doesn't).

- [ ] **Step 4: Run tests to verify they pass**

Run: `pytest tests/backend/api/test_sizing_ws.py -v`
Expected: PASS (4/4)

- [ ] **Step 5: Run the full suite**

Run: `pytest tests/ -v`
Expected: every test passes, including all prior tasks' tests and the
pre-existing `/recommend-size`, `/recommend-size-from-image` tests
(now importing `measurement_legacy`).

- [ ] **Step 6: Manual live verification (matches the project's existing
  `/ws/tryon` verification pattern -- see `05_PROGRESS.md`'s Phase 3
  session log)**

Boot the real app: `uvicorn backend.main:app`. From a Python shell with the
`websockets` package (already a dependency), connect to
`ws://127.0.0.1:8000/ws/measure?height_cm=175`, send the fixture image as a
base64 text message repeatedly, and confirm the JSON responses show
`accepted_count` climbing and eventually `done: true` for the front view,
then route to `view: "side"`. Log the request/response sequence into this
plan file's Verification section once done.

- [ ] **Step 7: Commit**

```bash
git add backend/api/sizing.py tests/backend/api/test_sizing_ws.py
git commit -m "feat: add WS /ws/measure dual-view capture endpoint"
```

---

### Task 12: `ml/training/calibrate_measurements.py`

**Files:**
- Create: `ml/training/calibrate_measurements.py`
- Test: `tests/ml/training/test_calibrate_measurements.py`

**Interfaces:**
- Produces: `compute_errors(tape_values: dict, predicted_values: dict) -> dict` (per-key `{mae, mean_error, pct_error}`),
  `fit_correction_factor(tape_values: list[float], predicted_values: list[float]) -> float` (least-squares ratio),
  and a `main()` CLI entry point reading a CSV + per-frame JSON directory, printing a before/after table, and writing suggested factors into `measurement_config.json` only after an interactive confirmation.

- [ ] **Step 1: Write the failing tests**

Create `tests/ml/training/test_calibrate_measurements.py` (create
`tests/ml/__init__.py` and `tests/ml/training/__init__.py` if they don't
already exist):

```python
import pytest

from ml.training.calibrate_measurements import compute_errors, fit_correction_factor


def test_compute_errors_reports_zero_for_a_perfect_prediction():
    errors = compute_errors(tape_values={"chest_cm": 100.0}, predicted_values={"chest_cm": 100.0})

    assert errors["chest_cm"]["mae"] == 0.0
    assert errors["chest_cm"]["pct_error"] == 0.0


def test_compute_errors_reports_the_actual_discrepancy():
    errors = compute_errors(tape_values={"chest_cm": 100.0}, predicted_values={"chest_cm": 110.0})

    assert errors["chest_cm"]["mae"] == pytest.approx(10.0)
    assert errors["chest_cm"]["mean_error"] == pytest.approx(-10.0)  # predicted - tape... see note below
    assert errors["chest_cm"]["pct_error"] == pytest.approx(10.0)


def test_fit_correction_factor_recovers_a_known_scale_error():
    tape = [100.0, 90.0, 110.0]
    predicted = [v * 1.1 for v in tape]  # a consistent 10% over-prediction

    factor = fit_correction_factor(tape, predicted)

    assert factor == pytest.approx(1 / 1.1, rel=1e-6)
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `pytest tests/ml/training/test_calibrate_measurements.py -v`
Expected: FAIL with `ModuleNotFoundError: No module named 'ml.training.calibrate_measurements'`

- [ ] **Step 3: Implement `calibrate_measurements.py`**

Create `ml/training/calibrate_measurements.py`:

```python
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
```

- [ ] **Step 4: Run tests to verify they pass**

Run: `pytest tests/ml/training/test_calibrate_measurements.py -v`
Expected: PASS (3/3)

- [ ] **Step 5: Commit**

```bash
git add ml/training/calibrate_measurements.py tests/ml/training/test_calibrate_measurements.py tests/ml/__init__.py tests/ml/training/__init__.py
git commit -m "feat: add offline measurement calibration tool"
```

---

### Task 13: `.gitignore` entry + `DEBUG_MEASUREMENT` overlay flag

**Files:**
- Modify: `.gitignore`
- Modify: `backend/sizing/pipeline.py` (add debug-capture saving, gated by config)

**Interfaces:**
- Produces: debug frames/overlay images written to `backend/sizing/debug_captures/` only when `config["debug_measurement"]` is true.

- [ ] **Step 1: Add the gitignore entry**

Add this line to `.gitignore` (after the existing `ml/models/` line):

```
backend/sizing/debug_captures/
```

- [ ] **Step 2: Add debug-overlay saving to the pipeline**

In `backend/sizing/pipeline.py`, add a small helper and call it from
`run_measurement_pipeline` right before the final `return result` (only
reached on success, not on a `retake`):

```python
import cv2

DEBUG_DIR = Path(__file__).resolve().parent / "debug_captures"


def _save_debug_overlay(view: str, accepted: list[tuple], config: dict) -> None:
    if not config.get("debug_measurement") or not accepted:
        return
    DEBUG_DIR.mkdir(parents=True, exist_ok=True)
    landmarks, mask, w, h = accepted[len(accepted) // 2]  # the median-ish frame
    overlay = cv2.cvtColor(mask, cv2.COLOR_GRAY2BGR)
    for lm in landmarks:
        cv2.circle(overlay, (int(lm.x * w), int(lm.y * h)), 3, (0, 0, 255), -1)
    cv2.imwrite(str(DEBUG_DIR / f"{view}_overlay.jpg"), overlay)
```

Call it right after the `front_n`/`side_n` checks pass, before building
`combined`:

```python
    _save_debug_overlay("front", front_accepted, config)
    _save_debug_overlay("side", side_accepted, config)
```

- [ ] **Step 3: Verify manually (no automated test -- this is an
  off-by-default visual aid, not logic with a correctness contract)**

Run: set `"debug_measurement": true` in `measurement_config.json` temporarily,
run `pytest tests/backend/sizing/test_pipeline.py -v` (which exercises
`run_measurement_pipeline`), and confirm `backend/sizing/debug_captures/front_overlay.jpg`
and `side_overlay.jpg` were created. Then revert `measurement_config.json`'s
`debug_measurement` back to `false` and delete the test-generated debug
images.

- [ ] **Step 4: Commit**

```bash
git add .gitignore backend/sizing/pipeline.py
git commit -m "feat: add off-by-default debug overlay saving for measurement capture"
```

---

### Task 14: Frontend capture screen (manual verification only -- no JS test runner in this project)

**Files:**
- Create: `frontend/src/ui/measurementCapture.js`
- Modify: `frontend/src/ui/app.js` (wire in the new screen)
- Modify: `frontend/src/ui/router.js` (add `/measure` route)

**Interfaces:**
- Consumes: the existing screen-state-machine pattern in `app.js` (read it
  first -- follow its existing `showScreen()`/screen-registration
  convention rather than inventing a new one) and the existing
  `/measure`-less route table in `router.js`.
- Produces: a user-facing flow: height input (validated 100-230, matching
  `height_cm_min`/`height_cm_max` in `measurement_config.json`) -> front
  capture (guidance text + `speechSynthesis` voice) -> side capture ->
  result screen showing the returned measurements, with a "Save to profile"
  button that POSTs only `{chest_cm, waist_cm, hip_cm, fabric_type}` to the
  existing `POST /users/{user_id}/measurements` (reuse
  `frontend/src/api/client.js`'s existing auth/fetch helper -- do not
  duplicate it).

- [ ] **Step 1: Read the existing patterns before writing new code**

Read `frontend/src/ui/app.js` and `frontend/src/ui/router.js` in full (both
already exist from Phase 9) and `frontend/src/ar/viewer.js` for the
existing `getUserMedia` + WebSocket-frame-sending pattern (`startTryOn`/
`captureFrameBlob`) -- the new capture screen's webcam+WebSocket code
should follow that same structure (same base64-JPEG-per-message send loop
against `/ws/measure` instead of `/ws/tryon`), not a new one.

- [ ] **Step 2: Build `measurementCapture.js`**

Implement the screen using the patterns read in Step 1: a height `<input
type="number" min="100" max="230">`, a "Start" button that opens a
WebSocket to `/ws/measure?height_cm=<value>`, streams webcam frames the
same way `viewer.js` does, and on each JSON response updates on-screen
guidance text and calls `speechSynthesis.speak(new
SpeechSynthesisUtterance(message))` only when the message text actually
changed since the last frame (so it doesn't repeat every ~30ms). When a
response contains `chest_cm` (the final result, not a capture-status
message), stop the stream and show the result screen with a "Save to
profile" button.

- [ ] **Step 3: Wire it into `app.js` and `router.js`**

Add a `measure` entry to `app.js`'s existing screen registration
(mirroring how `tryon`/`result` screens are already registered) and a
`/measure` path to `router.js`'s existing route table (mirroring how
`/tryon` is already registered), per the exact conventions already in
those two files.

- [ ] **Step 4: Manual verification (documented limitation, same as every
  other webcam-driven feature in this project -- see `05_PROGRESS.md`'s
  Phase 3/7/9 session log entries)**

This environment has no browser/GUI/webcam. Run `uvicorn backend.main:app`
and `python frontend/serve.py`, open the app in a real browser, walk
through: enter height -> front capture (voice guidance audible, on-screen
text updates, progress visible) -> side capture -> result screen shows
plausible numbers -> "Save to profile" succeeds and the saved measurement
appears on a subsequent `GET /users/{user_id}/measurements`. Save a
screenshot to `docs/phase-logs/` per the existing convention, and record
the outcome in `05_PROGRESS.md`'s session log -- this step is explicitly
**not verified by me** until you've done it live.

- [ ] **Step 5: Commit**

```bash
git add frontend/src/ui/measurementCapture.js frontend/src/ui/app.js frontend/src/ui/router.js
git commit -m "feat: add dual-view measurement capture screen with voice guidance"
```

---

### Task 15: Close-out — regression check, DB-untouched proof, progress update

**Files:**
- None created. Read-only checks + `docs/05_PROGRESS.md` update.

- [ ] **Step 1: Run the entire suite one final time**

Run: `pytest tests/ -v`
Expected: 100% pass, including every test from Tasks 1-14 and every
pre-existing test (DB tests, users tests, tryon tests, fabric tests, rules/
ml_layer tests) unchanged in count and outcome from before this plan started.

- [ ] **Step 2: Confirm `backend/db/` was never touched**

Run: `git diff --stat main -- backend/db/` (or against whichever branch/
commit this work started from)
Expected: empty output -- zero files listed.

- [ ] **Step 3: Update `docs/05_PROGRESS.md`**

Check off the three new Phase 5 exit-criteria boxes added in this plan's
spec addendum (the dual-view-within-error-margin box only after Task 14's
live human verification + calibration run actually happened -- don't check
it off from the automated tests alone). Add a session-log entry
summarizing what was built, what was verified automatically vs. manually,
and flip "Active phase" back to Phase 9.

- [ ] **Step 4: Final commit**

```bash
git add docs/05_PROGRESS.md
git commit -m "docs: close out Phase 5 measurement rebuild, resume Phase 9"
```
