# 05 — Progress Tracker

**Update this file at the end of every session.** This is how Claude Code
(and you) know what phase is active and what's already verified — read
`04_WORKFLOW_RULES.md` §1 and §4 before touching anything below.

## Current status
- **Active phase:** Phase 1 — Backend Skeleton + Pose Module
- **Status:** complete, pending user verification

## Phase checklist

### Phase 1 — Backend Skeleton + Pose Module
- [x] Server boots, `/health` returns 200
- [x] Pose module passes unit test on fixture image
- [x] Git repo initialized, first commit made

### Phase 2 — 3D Pose Reconstruction
- [ ] 3D skeleton visible in Open3D viewer, screenshot saved
- [ ] z-estimate limitation documented

### Phase 3 — AR Virtual Try-On
- [ ] 3a (2D overlay) demoed on live webcam
- [ ] 3b (3D Three.js try-on) demoed with a garment model
- [ ] Evidence (screenshots/video) saved

### Phase 4 — Fabric Classification ML
- [ ] Real accuracy number recorded
- [ ] Endpoint tested on 5+ sample images

### Phase 5 — Size Recommendation Engine
- [ ] Rule-based baseline verified
- [ ] ML layer training data source documented

### Phase 6 — Database & User Profiles
- [ ] Persistence verified (create/save/logout/login)
- [ ] Passwords confirmed hashed

### Phase 7 — Frontend Polish
- [ ] Full end-to-end flow works in browser
- [ ] Mobile viewport check passes

### Phase 8 — Testing, Benchmarking, Documentation
- [ ] All unit tests passing
- [ ] Benchmark numbers recorded (honest, not fabricated)
- [ ] README + contribution table complete

## Session log
_(Append one entry per session — newest at top)_

### 2026-08-06 — Phase 1
- Did: Scaffolded FastAPI backend (`backend/main.py`, `backend/core/config.py`,
  `backend/core/logging_config.py`, `backend/api/health.py`) with `.env`-based
  config and logging. Built `backend/pose/estimator.py` wrapping MediaPipe's
  new Tasks API (`PoseLandmarker`) — legacy `mp.solutions.pose` no longer
  exists in mediapipe 1.0.0, which is what installs on this machine's Python
  3.14. Downloaded the required `pose_landmarker_lite.task` model asset
  (Google, free, unauthenticated) into `ml/models/` (gitignored). Added
  `requirements.txt` to the repo root and to `01_ARCHITECTURE.md` (flagged
  and approved). Added `.gitignore`, `.env.example`.
- Verified: `uvicorn backend.main:app` boots; `GET /health` → 200
  `{"status":"ok"}`; `GET /measure` → 200 stub response, clearly labeled as a
  stub, not real output. Confirmed config is genuinely `.env`-driven (changed
  `.env`, restarted, value changed — not hardcoded). Pose unit tests pass
  (`pytest tests/`): 33 landmarks w/ x,y,z,visibility returned for
  `tests/fixtures/sample_person.jpg` (MediaPipe's own official sample image,
  downloaded from `storage.googleapis.com/mediapipe-assets/`, since no
  senior-project fixture or camera was available); blank-frame case returns
  `[]` without raising. Git repo initialized, first commit made.
- Open/blocked: No senior-project source code was found anywhere in this
  repo, so the pose module was written fresh from Module 2's spec rather
  than ported/cleaned-up — flag this in the report if the senior's original
  script exists elsewhere and should be cited/compared. Phase 2 (3D
  reconstruction) is next once you've reviewed this phase's work.

