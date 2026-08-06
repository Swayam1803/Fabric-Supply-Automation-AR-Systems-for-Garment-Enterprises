# 02 — Module Specifications

Each module below owns exactly one folder (per `01_ARCHITECTURE.md`). Do not
put module logic in another module's folder, even temporarily.

---

## Module 1 — Backend Core
**Folder:** `backend/core/`, `backend/main.py`, `backend/api/`
**Purpose:** App bootstrapping, config, shared utilities, route registration.
**Depends on:** nothing (foundation layer)
**Provides to others:** app instance, settings, shared error handling, logging
**Key interfaces:**
- `backend/core/config.py` — env-based settings (DB URL, model paths, etc.)
- `backend/api/__init__.py` — registers all module routers onto the app
**Definition of Done (Phase 1):**
- [ ] FastAPI app boots with `uvicorn backend.main:app`
- [ ] `/health` returns 200
- [ ] Config loads from `.env`, not hardcoded values
- [ ] Logging configured (so later modules just `import logging`)

---

## Module 2 — Pose Estimation
**Folder:** `backend/pose/`
**Purpose:** Wrap MediaPipe Pose; extract 33 landmarks (x, y, z, visibility)
from a camera frame. This ports and cleans up the senior's core CV logic.
**Depends on:** Module 1
**Provides to others:** `get_landmarks(frame) -> list[Landmark]` used by
Modules 3, 4, 6.
**Definition of Done (Phase 1):**
- [ ] Given a sample image, returns 33 landmarks with x,y,z,visibility
- [ ] Handles "no person detected" gracefully (no crash)
- [ ] Unit test with a known sample image checked into `tests/fixtures/`

---

## Module 3 — 3D Body Reconstruction
**Folder:** `backend/reconstruction_3d/`
**Purpose:** Convert raw MediaPipe landmarks into a normalized, body-centered
3D skeleton. This is the senior project's biggest gap — they only used 2D.
**Depends on:** Module 2
**Provides to others:** `get_3d_skeleton(landmarks) -> Skeleton3D` used by
Module 4 (try-on) and exposed via WebSocket for the frontend viewer.
**Definition of Done (Phase 2):**
- [ ] Skeleton is normalized (consistent scale/origin regardless of camera distance)
- [ ] Open3D visualization script renders a recognizable 3D stick figure from a still image
- [ ] Documented accuracy/limitation note (MediaPipe's z is a relative estimate, not true depth — be explicit about this in the report)

---

## Module 4 — AR Virtual Try-On
**Folder:** `backend/tryon/` (backend logic) + `frontend/src/ar/` (viewer)
**Purpose:** Fit a garment image/model onto the user's body in real time.
Two sub-stages, built in order:
- **4a — 2D overlay:** OpenCV-warp a garment PNG onto shoulder/waist/hip landmarks.
- **4b — 3D try-on:** Stream 3D skeleton to a Three.js viewer, map onto a glTF garment model.
**Depends on:** Module 2 (4a), Module 3 (4b)
**Definition of Done (Phase 3):**
- [ ] 4a: garment tracks torso roughly in real time on webcam feed
- [ ] 4b: glTF garment loads in-browser and shifts with body pose over WebSocket
- [ ] Known limitation documented: no real cloth physics (explicitly out of scope, see `00_PROJECT_OVERVIEW.md`)

---

## Module 5 — Fabric Classification (ML)
**Folder:** `backend/fabric_ml/` (inference) + `ml/training/` (training scripts)
**Purpose:** Classify fabric type (cotton, polyester, silk, denim, stretch)
from an image, using transfer learning on a lightweight CPU model.
**Depends on:** Module 1 only (independent of pose pipeline)
**Definition of Done (Phase 4):**
- [ ] Model trained via transfer learning (MobileNetV2 base), quantized to TFLite
- [ ] Evaluation script reports real accuracy on a held-out test split — no invented numbers
- [ ] `POST /classify-fabric` endpoint returns type + confidence

---

## Module 6 — Size Recommendation Engine
**Folder:** `backend/sizing/`
**Purpose:** Recommend a size given body measurements + fabric type, combining
a rule-based standard-size-chart baseline with an ML confidence layer.
**Depends on:** Module 2 (measurements), Module 5 (fabric type, for stretch handling)
**Definition of Done (Phase 5):**
- [ ] Rule-based baseline works standalone (no ML dependency required to function)
- [ ] ML layer trained on labeled/synthetic fit-outcome data, documented as such
- [ ] `POST /recommend-size` returns size + confidence score

---

## Module 7 — Database & User Profiles
**Folder:** `backend/db/`
**Purpose:** Persist users, measurement history, fitting sessions, garment
catalog. Senior's project was local-storage only — this is cloud-backed.
**Depends on:** Module 1
**Definition of Done (Phase 6):**
- [ ] MongoDB Atlas free-tier connection works from backend
- [ ] Collections: `users`, `measurements_history`, `fitting_sessions`, `garment_catalog`
- [ ] Passwords hashed, never stored plain
- [ ] A saved measurement persists across login sessions (manually verified)

---

## Module 8 — Frontend / UI
**Folder:** `frontend/`
**Purpose:** Customer-facing web app tying every module together: camera
capture, garment gallery, AR preview, size result screen, mobile-responsive.
**Depends on:** all backend modules (consumes their APIs)
**Definition of Done (Phase 7):**
- [ ] Responsive on mobile viewport (Chrome DevTools emulator minimum)
- [ ] Loading states while pose/AR pipeline runs
- [ ] Garment gallery + AR preview + size result on one flow

---

## Module 9 — Testing & Benchmarking
**Folder:** `tests/`, `benchmarks/`
**Purpose:** Verify every module works, and produce the honest accuracy
comparison against the senior's project (±2cm, 80% pose accuracy baseline).
**Depends on:** all modules
**Definition of Done (Phase 8):**
- [ ] Unit tests exist per module in `tests/backend/<module>/`
- [ ] Benchmark script measures pose/measurement accuracy against known ground truth, same units as senior's project, output saved to `benchmarks/results/`
- [ ] README documents setup + how each module improves on the senior project
