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

## Origin

This project builds on a senior's fabric/body measurement system (MediaPipe +
Flask, warehouse/operator-focused, local storage only, no AR, no deep
learning). `docs/00_PROJECT_OVERVIEW.md` and `docs/03_PHASES.md` §"Contribution
Table" spell out exactly which gaps in that project each module here closes.
An earlier reference report from a different project scope lives at
`docs/reference/blackbook_final.md` for historical context only — it does not
describe the current scope; the `docs/` files above are the source of truth.
