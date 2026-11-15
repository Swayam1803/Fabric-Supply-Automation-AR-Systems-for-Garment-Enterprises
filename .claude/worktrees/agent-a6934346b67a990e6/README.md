# Computer Vision-Driven Fabric Supply Automation and Interactive AR Fitting Systems

A final-year project extending a senior's fabric-measurement automation system
(MediaPipe pose detection + Flask, ~80% pose accuracy, ±2cm measurement
deviation) into a customer-facing AR fitting platform: 3D pose reconstruction,
in-browser AR garment try-on, ML fabric classification, and size
recommendation. No paid APIs, no extra hardware, CPU-only inference.

This repository is currently **planning-only**. No application code exists yet.
Before writing any code, read the docs in this order:

1. [`docs/00_PROJECT_OVERVIEW.md`](docs/00_PROJECT_OVERVIEW.md) — what this is and why
2. [`docs/01_ARCHITECTURE.md`](docs/01_ARCHITECTURE.md) — system design, tech stack, repo layout
3. [`docs/02_MODULES.md`](docs/02_MODULES.md) — every module, in detail
4. [`docs/03_PHASES.md`](docs/03_PHASES.md) — the build order, phase by phase
5. [`docs/04_WORKFLOW_RULES.md`](docs/04_WORKFLOW_RULES.md) — operating rules for every session
6. [`docs/05_PROGRESS.md`](docs/05_PROGRESS.md) — current phase, what's done, what's next

## If you're using Claude Code

Point it at this repo and it will read **[`CLAUDE.md`](CLAUDE.md)** automatically —
that file contains the operating rules (phase gating, file discipline, testing
discipline) it must follow. Check **[`docs/05_PROGRESS.md`](docs/05_PROGRESS.md)**
at any time to see what's done, what's in progress, and what's next.

A reasonable first prompt to Claude Code:

```
Read CLAUDE.md, then docs/05_PROGRESS.md, then all other files in docs/, and
confirm your understanding of the current phase before doing anything else.
```

## Known Limitations

- **3D depth is relative, not true depth.** MediaPipe's landmark `z` is a
  camera-relative estimate derived from a single 2D image — there's no
  stereo camera or depth sensor involved (a hard constraint of this project,
  see `docs/00_PROJECT_OVERVIEW.md`). Module 3's normalization fixes scale
  and origin (hip-centered, torso-length-normalized) so skeletons are
  comparable across shots, but the z-axis itself remains an approximation,
  not a measured real-world depth value.

- **No cloth physics.** Both try-on stages (Module 4) attach the garment
  rigidly to torso landmarks — 2D affine warp in 3a, position/scale-follow in
  3b. There's no draping, collision, or fabric simulation; this is explicitly
  out of scope for the project (see `docs/00_PROJECT_OVERVIEW.md`).

- **Placeholder garment assets.** The demo garments (`tests/fixtures/garment_shirt.png`
  for 3a, `frontend/assets/garments/shirt_placeholder.glb` for 3b) are
  generated programmatically (a flat silhouette and a torso-proportioned box,
  respectively), not downloaded/modeled realistic assets — done to avoid a
  network dependency and licensing risk. They prove the tracking/warping
  logic works; swapping in real garment art or models doesn't change any code.

- **Fabric classifier labels are a texture-pattern proxy, not real fiber
  composition.** Module 5's classes (cotton, polyester, silk, denim, stretch)
  are trained on the Describable Textures Dataset (DTD), the only public
  dataset that's both small (625MB) and free/no-auth — but DTD labels images
  by visual texture pattern, not fiber content. Each class is mapped to its
  closest DTD analogue (`stretch`→`knitted`, `denim`→`crosshatched`,
  `cotton`→`woven`, `polyester`→`meshed`, `silk`→`smeared`); see
  `docs/phase-logs/phase4-plan.md` and the 2026-08-07 entry in
  `docs/05_PROGRESS.md` for why. The recorded 78.3% accuracy
  (`benchmarks/results/fabric_classifier_accuracy.json`) measures how well
  the model tells these DTD textures apart, not real-world fiber
  identification — `polyester` and `silk` are the weakest of the 5 mappings.

## Origin

This project builds on a senior's fabric/body measurement system (MediaPipe +
Flask, warehouse/operator-focused, local storage only, no AR, no deep
learning). `docs/00_PROJECT_OVERVIEW.md` and `docs/03_PHASES.md` §"Contribution
Table" spell out exactly which gaps in that project each module here closes.
An earlier reference report from a different project scope lives at
`docs/reference/blackbook_final.md` for historical context only — it does not
describe the current scope; the `docs/` files above are the source of truth.
