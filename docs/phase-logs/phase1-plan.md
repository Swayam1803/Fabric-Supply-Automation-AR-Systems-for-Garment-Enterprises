# Phase 1 Plan — Backend Skeleton + Pose Module

**Modules touched:** 1 (Backend Core), 2 (Pose Estimation) — per `02_MODULES.md`
**Status:** DRAFT — awaiting approval, no code written yet

## Open question / assumption
No senior-project source code exists anywhere in this repo (checked root,
`docs/`, `docs/reference/`). `docs/reference/blackbook_final.md` is explicitly
historical-context-only per `README.md`. So "port the senior's MediaPipe pose
logic" has nothing to port from. **Assumption:** I'll write a fresh
MediaPipe Pose wrapper that meets Module 2's spec (33 landmarks, x/y/z/visibility)
rather than porting existing code. If you have the senior's original script,
send it before I implement and I'll port/clean it up instead.

## What I'll build
1. Repo/tooling groundwork: `.gitignore`, `.env.example`, git init.
2. **Module 1 — Backend Core:** minimal FastAPI app with env-based config,
   logging setup, and a router-registration point.
3. **Module 2 — Pose Estimation:** a MediaPipe Pose wrapper exposing
   `get_landmarks(frame) -> list[Landmark]`, returning 33 landmarks with
   x/y/z/visibility, handling "no person detected" without raising.
4. `/health` route (real) and `/measure` route (explicit stub — will return
   a clearly-labeled placeholder response, not fabricated measurement data).

## Files to create (mapped to `01_ARCHITECTURE.md` tree)
```
.gitignore
.env.example
backend/
├── main.py                 # FastAPI app entrypoint, mounts routers
├── core/
│   ├── __init__.py
│   └── config.py           # pydantic-settings, reads .env
├── pose/
│   ├── __init__.py
│   └── estimator.py        # get_landmarks(frame) wrapping MediaPipe Pose
└── api/
    ├── __init__.py         # registers routers on the app
    └── health.py           # /health + stub /measure
tests/
├── backend/
│   └── pose/
│       └── test_estimator.py
└── fixtures/
    └── sample_person.jpg   # one known test image
```
**Flag per Workflow Rule 6:** `01_ARCHITECTURE.md`'s tree doesn't list a
dependency file. I'll add `requirements.txt` at repo root (fastapi, uvicorn,
mediapipe, opencv-python, pydantic-settings, pytest) and propose this as a
one-line addition to `01_ARCHITECTURE.md` before creating it — flagging here
per rule 6, not creating silently.

## How I'll verify each piece
- **Backend Core:** run `uvicorn backend.main:app --reload`, confirm process
  boots without error; `curl localhost:8000/health` returns `200` with a
  JSON body; confirm a value in `config.py` comes from `.env` (e.g. change
  `.env`, restart, see it reflected — not hardcoded).
- **Pose module:** `pytest tests/backend/pose/test_estimator.py` — asserts
  33 landmarks returned for the fixture image, each with x/y/z/visibility;
  a second case with a no-person image (e.g. blank/landscape) asserts a
  graceful empty result, not an exception.
- **`/measure` stub:** manually hit the endpoint, confirm response is
  clearly labeled as a stub (e.g. `"status": "stub"`), not presented as real
  output — per CLAUDE.md's no-fake-results rule.
- **Git:** `git init`, first commit includes `CLAUDE.md`, all of `docs/`,
  and the Phase 1 code; confirm with `git log` and `git status` (clean tree).

## Out of scope for this phase (explicitly not building)
- 3D reconstruction, try-on, fabric ML, sizing, DB, frontend — later phases.
- Any real `/measure` output — that's a stub until pose+3D work lands.

## Definition-of-Done checklist (from `02_MODULES.md` + `03_PHASES.md`)
- [ ] FastAPI app boots via `uvicorn backend.main:app`
- [ ] `/health` returns 200
- [ ] Config loads from `.env`
- [ ] Logging configured
- [ ] Pose module returns 33 landmarks w/ x,y,z,visibility on fixture image
- [ ] Pose module handles no-person-detected without crashing
- [ ] Unit test committed against fixture image
- [ ] Git initialized, first commit made with CLAUDE.md + docs
