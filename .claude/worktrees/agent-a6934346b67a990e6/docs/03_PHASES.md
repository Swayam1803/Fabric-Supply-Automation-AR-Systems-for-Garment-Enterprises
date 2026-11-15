# 03 — Phases (Structured Development Workflow)

**Rule for every phase, no exceptions:**
1. Write a short plan at `docs/phase-logs/phaseN-plan.md` BEFORE writing any
   code — what you'll build, which module(s) from `02_MODULES.md` it touches,
   what files you'll create/edit, how you'll verify it works.
2. Get that plan reviewed (by the user) before implementing.
3. Implement only what's in the reviewed plan. If scope needs to change,
   update the plan file first, flag the change, then continue.
4. Verify against the Definition of Done for the module(s) touched (see
   `02_MODULES.md`) AND the exit criteria below.
5. Check off the exit criteria in `05_PROGRESS.md`, commit to git.
6. Only then may the next phase begin.

Never skip step 1 (plan-before-code) even for "small" changes — this is the
rule most responsible for preventing random, unstructured file creation.

---

## Phase 1 — Backend Skeleton + Pose Module (Weeks 1–2)
**Modules touched:** 1 (Backend Core), 2 (Pose Estimation)
**Tasks:**
- Scaffold FastAPI app per `01_ARCHITECTURE.md` folder structure
- Set up `.env`-based config, logging, `.gitignore`
- Port senior's MediaPipe pose logic into `backend/pose/`, cleaned up
- Add `/health` and a basic `/measure` stub route
**Exit criteria:**
- [ ] Server boots, `/health` returns 200
- [ ] Pose module passes its unit test on a fixture image
- [ ] Git repo initialized, first commit made, CLAUDE.md + all docs committed

## Phase 2 — 3D Pose Reconstruction (Weeks 3–4)
**Modules touched:** 3
**Tasks:**
- Build landmark normalization into a body-centered 3D coordinate system
- Open3D visualization script for a still test image
- Document the z-estimate limitation honestly
**Exit criteria:**
- [ ] 3D skeleton visibly recognizable in Open3D viewer, screenshot saved for report
- [ ] Limitation note written in module doc / README

## Phase 3 — AR Virtual Try-On (Weeks 5–8, hardest phase — budget extra time)
**Modules touched:** 4
**Tasks (in order — do not start 3b before 3a works):**
- 3a: 2D garment PNG overlay tracking torso landmarks via OpenCV
- 3b: Three.js viewer + WebSocket streaming of 3D skeleton + glTF garment mapping
**Exit criteria:**
- [ ] 3a demoed working on live webcam feed
- [ ] 3b demoed working with at least one glTF garment model
- [ ] Screenshots/short video saved as evidence for report

## Phase 4 — Fabric Classification ML (Weeks 9–10)
**Modules touched:** 5
**Tasks:**
- Source a small public fabric texture dataset (document the source)
- Transfer learning on MobileNetV2, quantize to TFLite
- Evaluation script with a real (not invented) accuracy number
- Wire up `/classify-fabric` endpoint
**Exit criteria:**
- [ ] Real accuracy number recorded in `benchmarks/results/`
- [ ] Endpoint tested with at least 5 sample images across classes

## Phase 5 — Size Recommendation Engine (Weeks 11–12)
**Modules touched:** 6
**Tasks:**
- Rule-based standard size chart baseline (works standalone)
- ML confidence layer on top, trained on labeled/synthetic fit data
- Wire up `/recommend-size` endpoint
**Exit criteria:**
- [ ] Baseline verified against a few hand-checked measurement sets
- [ ] ML layer's training data source documented (real or synthetic — be explicit)

## Phase 6 — Database & User Profiles (Weeks 13–14)
**Modules touched:** 7
**Tasks:**
- MongoDB Atlas free-tier setup, connection from backend
- Collections + basic hashed-password auth
- Wire measurement history to persist per user
**Exit criteria:**
- [ ] Manual test: create user, save measurement, log out/in, data persists
- [ ] Passwords confirmed hashed in DB (not plaintext)

## Phase 7 — Frontend Polish (Weeks 15–16)
**Modules touched:** 8 (integrates all backend modules)
**Tasks:**
- Responsive layout, loading states, garment gallery, results screen
**Exit criteria:**
- [ ] Full flow (camera -> AR try-on -> size result) works end-to-end in browser
- [ ] Mobile viewport check passes (DevTools emulator minimum)

## Phase 8 — Testing, Benchmarking, Documentation (Weeks 17–18)
**Modules touched:** 9 (all)
**Tasks:**
- Unit tests per module
- Accuracy benchmark script vs. senior's ±2cm / 80% baseline, run for real
- README + final report material
**Exit criteria:**
- [ ] All module unit tests passing
- [ ] Benchmark numbers recorded and honest (no fabricated figures)
- [ ] README complete, contribution table below fully filled with real evidence

## Phase 9 — Authentication, Roles & Routing
**Modules touched:** 7 (Database & User Profiles — extends `users` schema), 8 (Frontend — adds login/register/admin screens + real browser routing)
**Tasks:**
- Extend `users` with `name`/`role`/`created_at`; env-seeded admin account
- Backend-enforced role check (`require_admin`) — never trust role from the client
- Login/Register screens gating the existing homepage; minimal admin dashboard (user list)
- Real `pushState`/`popstate` routing so Back/Forward move through the app's own screens instead of leaving the site
- Fix the WebSocket/webcam leak in `viewer.js` when re-selecting a garment
**Exit criteria:**
- [ ] Register → login → homepage works end-to-end against live Atlas, password confirmed hashed
- [ ] Non-admin blocked from `/admin` (backend-enforced, not just hidden), admin can view the user list
- [ ] Browser Back/Forward correctly step through login → home → tryon → result instead of leaving the site
- [ ] Selecting a second garment after going Back does not leak a duplicate WebSocket/webcam stream

---

## Contribution Table (fill in with real evidence as each phase completes)

| Senior's Project | Your Addition | Phase | Evidence |
|---|---|---|---|
| 2D pose only | 3D skeleton reconstruction | 2 | _(screenshot path)_ |
| No AR | 2D + 3D AR garment try-on | 3 | _(video/screenshot path)_ |
| Basic MediaPipe only | Deep learning fabric classifier | 4 | 78.3% accuracy, `benchmarks/results/fabric_classifier_accuracy.json` (DTD-proxy-labeled, see `05_PROGRESS.md` 2026-08-07 entry for the labeling-limitation caveat) |
| Manual sizing | ML-assisted size recommendation | 5 | 5/5 hand-checked measurement sets correct via live `/recommend-size`; 99.6% held-out accuracy on synthetic training data, `05_PROGRESS.md` 2026-08-09 entry (synthetic-label-recovery caveat noted) |
| Local storage only | Cloud DB + user profiles | 6 | Verified live against a real MongoDB Atlas cluster: register → login → save measurement → full server restart → login again → measurement still present; raw `password_hash` field confirmed hashed, not plaintext, `05_PROGRESS.md` 2026-09-03 addendum |
| Console output | Full responsive AR web UI | 7 | _(mobile screenshot)_ |
