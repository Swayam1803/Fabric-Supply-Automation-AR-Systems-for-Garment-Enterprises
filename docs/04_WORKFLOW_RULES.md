# 04 — Workflow Rules (read before every session's first edit)

These rules exist to stop unstructured, random file creation and skipped
steps. Follow them exactly, every session.

## 1. Session start checklist
- Read `05_PROGRESS.md` — find the current phase.
- Read that phase's section in `03_PHASES.md`.
- Read the relevant module(s) in `02_MODULES.md`.
- If a `docs/phase-logs/phaseN-plan.md` already exists for the current
  phase, read it — don't re-plan from scratch, continue from where it left off.

## 2. Plan before code, always
- For any new task (even inside an already-approved phase), write or update
  `docs/phase-logs/phaseN-plan.md` with: what you're building, which files
  you'll create/touch, and how you'll verify it.
- Wait for explicit go-ahead before implementing, unless the user has said
  "proceed through phase N without stopping" for that specific phase.

## 3. File & folder discipline
- Only create files inside the structure defined in `01_ARCHITECTURE.md`.
- If a new file doesn't fit an existing folder, STOP and propose an update
  to `01_ARCHITECTURE.md` first — do not create it "temporarily."
- Never create duplicate/alternate versions of a file (e.g. `main_v2.py`,
  `test_new.py`) — edit the existing file or explicitly replace it.
- No stray scratch files, notebooks, or "quick test" scripts left in the repo
  root. Exploration notebooks belong in `ml/notebooks/` only, and only for ML modules.

## 4. Phase gating
- Do not begin work belonging to Phase N+1 while Phase N's exit criteria
  (in `03_PHASES.md`) are unchecked in `05_PROGRESS.md`.
- If you discover Phase N+1 work is required to unblock Phase N (rare),
  stop and flag this explicitly rather than quietly doing it out of order.

## 5. Verification, not assumption
- Every module change ships with a way to check it worked: a test, a
  visualization, a printed metric, or a manual verification step logged in
  `05_PROGRESS.md`.
- Never report a result (accuracy, working demo, etc.) that wasn't actually
  run. If something is a stub, a mock, or untested, say so explicitly.

## 6. Dependencies & architecture changes
- Don't add a new library or service not listed in `01_ARCHITECTURE.md`
  without flagging it and getting confirmation — especially anything that
  might be paid or require extra hardware (hard constraint from
  `00_PROJECT_OVERVIEW.md`).

## 7. End of session
- Update `05_PROGRESS.md`: what got done, what got verified, what's still open.
- Commit to git with a clear message referencing the phase/module.

## 8. When in doubt
- Prefer stopping and asking over guessing. A clarifying question costs
  a few seconds; an unstructured file or skipped step costs hours later.
