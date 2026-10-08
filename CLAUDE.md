# CLAUDE.md — Project Instructions (auto-loaded every session)

## Project
**Computer Vision-Driven Fabric Supply Automation and Interactive Augmented
Reality Fitting Systems for Garment Enterprises** — a final-year project
enhancing a senior's fabric-measurement system with 3D pose reconstruction,
AR virtual try-on, ML fabric classification, and size recommendation.
No paid APIs. No extra hardware. CPU-only models, free-tier cloud services.

## Before doing ANY work this session
1. Read `docs/00_PROJECT_OVERVIEW.md` if this is your first time in this repo.
2. Read `docs/05_PROGRESS.md` to see which phase is currently active and
   what's already done. **Never start work on a phase that isn't marked
   "in progress" or "not started" in PROGRESS.md.**
3. Read the matching section of `docs/03_PHASES.md` for the active phase.
4. Read `docs/02_MODULES.md` for any module you'll touch.

## Non-negotiable rules
- **Full rules live in `docs/04_WORKFLOW_RULES.md` — read it before your
  first edit of the session and follow it exactly.**
- Do not create files or folders outside the structure defined in
  `docs/01_ARCHITECTURE.md`. If a new file type is genuinely needed, propose
  the addition to me first, update `01_ARCHITECTURE.md`, then create it.
- Do not start a new phase until the current phase's exit criteria in
  `03_PHASES.md` are checked off in `05_PROGRESS.md`.
- Before writing code for a new task, write a short plan (what you'll build,
  what files you'll touch, how you'll verify it) and wait for my go-ahead.
  Don't skip straight to implementation.
- Never present placeholder/mock output as a real result. Label it clearly
  as a stub if it is one.
- Update `05_PROGRESS.md` at the end of every session — what got done,
  what got verified, what's still open.

## Tech stack (summary — full detail in 01_ARCHITECTURE.md)
| Layer | Tech |
|---|---|
| Backend | FastAPI (Python) |
| CV / Pose | OpenCV, MediaPipe |
| 3D | Open3D (backend), Three.js (frontend) |
| ML | TensorFlow Lite, scikit-learn |
| DB | MongoDB Atlas (free tier) |
| Frontend | HTML/CSS/JS + Three.js, React optional |
| AR | AR.js / WebGL via Three.js |

## Folder structure (summary — full tree in 01_ARCHITECTURE.md)
```
/backend        -> FastAPI app, one subfolder per module
/frontend        -> web UI + Three.js AR
/ml              -> training scripts, model artifacts (gitignored)
/docs            -> this planning doc set — treat as source of truth
/docs/phase-logs -> one plan file per phase, written before implementation
/tests           -> mirrors /backend structure
```

## Commands
(Fill these in as they're created — keep this list current)
- `uvicorn backend.main:app --reload` — run backend
- `pytest` — run tests
- `python frontend/serve.py` — run frontend (port 5500; SPA-fallback static
  server so client routes like `/login`/`/tryon` survive a page refresh —
  replaces the earlier plain `python -m http.server`, see
  `docs/phase-logs/phase9-plan.md`)

Requires `ADMIN_EMAIL`/`ADMIN_PASSWORD` in `.env` to log into `/admin` — the
backend seeds that one admin account on startup if it doesn't exist yet.
