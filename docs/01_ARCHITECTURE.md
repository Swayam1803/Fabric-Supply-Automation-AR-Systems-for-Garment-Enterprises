# 01 — Architecture

## Full folder structure
This is the ENTIRE allowed structure. Do not create top-level folders or
scatter files outside these locations. If a module needs a new subfolder,
propose it here first, then create it.

```
project-root/
├── CLAUDE.md
├── README.md
├── .gitignore
├── requirements.txt              # pinned backend deps (Phase 1+)
├── docs/
│   ├── 00_PROJECT_OVERVIEW.md
│   ├── 01_ARCHITECTURE.md
│   ├── 02_MODULES.md
│   ├── 03_PHASES.md
│   ├── 04_WORKFLOW_RULES.md
│   ├── 05_PROGRESS.md
│   └── phase-logs/
│       ├── phase1-plan.md
│       ├── phase2-plan.md
│       └── ... (one per phase, created when that phase starts)
├── backend/
│   ├── main.py                  # FastAPI app entrypoint
│   ├── core/                    # config, settings, shared utils
│   ├── pose/                    # Module 2 — pose estimation
│   ├── reconstruction_3d/       # Module 3 — 3D body reconstruction
│   ├── tryon/                   # Module 4 — AR try-on backend logic
│   ├── fabric_ml/                # Module 5 — fabric classification
│   ├── sizing/                  # Module 6 — size recommendation
│   ├── db/                      # Module 7 — database models + access
│   └── api/                     # route definitions, grouped by module
├── frontend/
│   ├── index.html
│   ├── src/
│   │   ├── ar/                  # Three.js AR try-on viewer
│   │   ├── ui/                  # pages, components
│   │   └── api/                 # calls to backend
│   └── assets/garments/         # glTF garment models (free, downloaded)
├── ml/
│   ├── training/                # training scripts (fabric classifier, sizing model)
│   ├── notebooks/                # exploration only — nothing production reads these
│   └── models/                  # trained model artifacts — GITIGNORED, not committed
├── tests/
│   ├── backend/                 # mirrors backend/ structure 1:1
│   └── fixtures/                # sample images/videos for test runs
└── benchmarks/
    └── results/                 # accuracy benchmark outputs (Phase 8)
```

## Tech stack by layer

| Layer | Choice | Why |
|---|---|---|
| Backend framework | FastAPI | async, auto docs, better than senior's Flask |
| Pose estimation | MediaPipe Pose | already proven at 80% in senior's project, has z-coord for 3D |
| 3D reconstruction | Open3D (backend) | free, well-documented, CPU-friendly |
| Computer vision | OpenCV | fabric/garment image warping, overlay |
| AR rendering | Three.js + WebGL | browser-based, no app install, free |
| ML framework | TensorFlow Lite | CPU inference, quantizable, free |
| Classical ML | scikit-learn | size recommendation hybrid layer |
| Database | MongoDB Atlas free tier | free, document model fits measurement data well |
| Auth | Simple email+hashed password | no need for OAuth complexity at this scope |
| Frontend | HTML/CSS/JS (+ React if UI complexity grows) | keep it simple until Phase 7 |

## Data flow (high level)
```
Camera frame -> Pose module (2D+z landmarks)
             -> 3D Reconstruction module (normalized 3D skeleton)
             -> [branch A] Try-On module -> Three.js viewer (AR display)
             -> [branch B] Sizing module -> uses measurements + fabric ML output
Fabric image -> Fabric ML module -> fabric type -> feeds into Sizing module
User + session data -> DB module -> persisted, retrieved for history
```

## Naming conventions
- Python: snake_case files and functions, PascalCase classes
- One FastAPI router file per module, mounted in `backend/api/`
- Test files: `tests/backend/<module>/test_<thing>.py`, mirroring source path
- Model artifacts named `<module>_<version>.tflite` / `.pkl`, never overwritten silently — bump version in filename
