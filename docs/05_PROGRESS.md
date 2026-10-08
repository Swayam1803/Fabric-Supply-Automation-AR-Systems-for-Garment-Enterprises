# 05 — Progress Tracker

**Update this file at the end of every session.** This is how Claude Code
(and you) know what phase is active and what's already verified — read
`04_WORKFLOW_RULES.md` §1 and §4 before touching anything below.

## Current status
- **Active phase:** Phase 9 — Authentication, Roles & Routing (resumed
  2026-10-07, after the Phase 5 measurement rebuild below closed out).
- **Status:** in progress. Original Phase 9 status, preserved from before
  the Phase 5 detour: backend (user schema, admin seeding, role enforcement)
  and frontend (routing, login/register/admin UI, webcam-leak fix) are
  built and verified against live Atlas / real HTTP / real curl — see
  session log below. Still open: an actual browser+webcam walkthrough
  (this environment has no GUI) to confirm the Back-button and stale-state
  fixes visually, before the last two Phase 9 exit criteria are checked
  off. Phase 7's own two exit criteria (full flow in browser, mobile
  viewport check) also remain unchecked — Phase 9 was opened alongside it
  at the user's explicit request. Note: `backend/tryon/ai_tryon.py`
  (CatVTON) exists in the working tree despite the 2026-09-03 entry below
  saying it was rejected — a later, undocumented session evidently built it
  anyway; flagged here so this file stops contradicting the actual code.

## Phase checklist

### Phase 1 — Backend Skeleton + Pose Module
- [x] Server boots, `/health` returns 200
- [x] Pose module passes unit test on fixture image
- [x] Git repo initialized, first commit made

### Phase 2 — 3D Pose Reconstruction
- [x] 3D skeleton visible in viewer, screenshot saved
- [x] z-estimate limitation documented

### Phase 3 — AR Virtual Try-On
- [x] 3a (2D overlay) demoed on live webcam
- [x] 3b (3D Three.js try-on) demoed with a garment model
- [x] Evidence (screenshots/video) saved

### Phase 4 — Fabric Classification ML
- [x] Real accuracy number recorded
- [x] Endpoint tested on 5+ sample images

### Phase 5 — Size Recommendation Engine
- [x] Rule-based baseline verified
- [x] ML layer training data source documented
- **Reopened 2026-10-06** — additional exit criteria for the dual-view
  measurement rebuild (see `docs/phase-logs/phase5-plan.md` addendum):
- [x] Dual-view (front+side) pipeline produces measurements within a
  documented, calibration-tracked error margin of tape-measured ground
  truth for at least one real person — closed 2026-10-07, see session log
  (n=1 caveat: calibrated against the user's own body/camera/setup, not a
  general multi-person calibration)
- [x] ~~Legacy single-photo path (`measurement_legacy.py`) still passes all
  its original tests, proving no regression~~ — **N/A as of 2026-10-07**:
  the user explicitly requested the entire legacy single-photo flow
  (button, `/result` screen, `/recommend-size-from-image`,
  `measurement_legacy.py`) be deleted now that `/measure` supersedes it.
  Confirmed independent (shared no code beyond the common DB save
  endpoint) before removing; see session log.
- [x] `git diff --stat` confirms zero `backend/db/` files touched (still
  true after the legacy-flow removal and all live-debugging fixes below)

### Phase 6 — Database & User Profiles
- [x] Persistence verified (create/save/logout/login)
- [x] Passwords confirmed hashed

### Phase 7 — Frontend Polish
- [ ] Full end-to-end flow works in browser
- [ ] Mobile viewport check passes

### Phase 8 — Testing, Benchmarking, Documentation
- [ ] All unit tests passing
- [ ] Benchmark numbers recorded (honest, not fabricated)
- [ ] README + contribution table complete

### Phase 9 — Authentication, Roles & Routing
- [x] Register → login → homepage works end-to-end against live Atlas, password confirmed hashed
- [x] Non-admin blocked from `/admin` (backend-enforced, not just hidden), admin can view the user list
- [ ] Browser Back/Forward correctly step through login → home → tryon → result instead of leaving the site
- [ ] Selecting a second garment after going Back does not leak a duplicate WebSocket/webcam stream

## Session log
_(Append one entry per session — newest at top)_

### 2026-10-08 — Phase 7 addendum: 10 more garment catalog photos
- **User asked for ~20-25 more garment images, sourced from Myntra/Amazon.**
  Declined to automate the sourcing: both sites' product photos are
  copyrighted by the seller/brand and automated bulk-downloading violates
  both sites' ToS — same trademark-exposure concern this project already
  acted on in Phase 7 (rejected two earlier photo candidates for visible
  brand tags). User manually saved 10 H&M product photos to
  `ml/raw_garments/` instead; reviewed all 10 and flagged 4 as a stronger
  case (licensed band/artist merch graphics: Ramones, Iron Maiden x2, Nas,
  not just a brand tag) — user chose to include all 10 anyway for this
  non-commercial academic demo.
- Did: Processed all 10 through the same cutout pipeline as the existing 3
  garments (GrabCut + largest-component + crop/resize + bbox-fraction
  anchors), with two real fixes found via actual green-background
  compositing (not assumed correct from a PNG preview, which can't show a
  white-on-white cutout defect): a mask-seeded GrabCut (wide background
  border ring + generous foreground prior) to stop the drop-shadow being
  kept as foreground, and an enclosed-hole fill to stop white
  collars/embroidery near-matching the background from being carved out as
  transparent holes. Added all 10 to `_SEED_GARMENTS` in
  `backend/db/garments.py` (13 garments total). Full write-up and the
  before/after defects in `docs/phase-logs/phase7-plan.md`'s 2026-10-08
  addendum.
- Verified: visually re-inspected all 10 final cutouts composited onto a
  solid color (clean silhouettes, collars/graphics intact, no shadow
  ghosting, no holes). Updated the two test files that had the old
  garment count/name set hardcoded
  (`tests/backend/db/test_garments.py`, `tests/backend/api/test_users.py`)
  to derive from `_SEED_GARMENTS` instead. `pytest tests/` passes 119/119.
  Raw H&M source photos excluded from git (`ml/raw_garments/` added to
  `.gitignore`) — only the processed, background-removed PNGs are
  committed.
- Open/blocked: **Not verified by me** — this sandbox has no network
  access, so `GET /garments` returning all 13 against the live Atlas
  cluster (and the AR screen actually rendering the new garments on a real
  body) needs a human run, same limitation as every other live-Atlas/
  live-webcam check in this project's history.

### 2026-10-07 — Phase 5 closed out: live walkthrough, real bugs found and fixed, legacy flow removed

- **This is the live human verification the previous entry flagged as
  outstanding** — the user ran the actual `/measure` flow on a real
  webcam (then a phone camera via a virtual-webcam tool) against the real
  backend, multiple rounds, each surfacing a genuine bug no synthetic
  test had caught:
  1. **Side view never captured a single frame.** Root-caused via
     real backend logs added for this purpose (not guessed): nose/
     shoulder/hip were consistently ~0.93-1.0 visible, but ankle/heel/
     foot-index were consistently low (0.02-0.36) on **both** sides at
     once — not a left-vs-right occlusion pattern, just MediaPipe
     struggling to confidently place small foot landmarks in profile. An
     earlier same-session fix (require only one side's landmarks, not
     both) was necessary but insufficient; the real fix dropped ankle/
     heel/foot-index from the side view's visibility gate entirely —
     none of the actual measurements need them, and the mask-based
     distance gate already verifies the whole body is framed.
  2. **Capture completed but spoke what sounded like "the result" then
     silently restarted.** Root cause: a `{state: "retake"}` response
     (validation failed or too few frames survived) was being treated as
     ordinary guidance text by the frontend, indistinguishable from a
     real result — the server's auto-reset-and-retry (correct, spec'd
     behavior) had no visible "this failed, retrying" signal. Fixed the
     frontend to say "Please retake: <reason>" distinctly, and added
     logging to both pipeline retake paths.
  3. **First real tape-measurement data point** (from the fix above's
     logging): chest/waist/hip/neck were all substantially
     over-predicted (23-56%) while shoulder was under-predicted (-18%,
     opposite direction) — ruled out a uniform scale error, pointed at
     the mask-based width/depth row-scan (likely picking up part of the
     arms as connected torso width at chest/waist/neck height in the
     A-pose). Computed and applied per-measurement `correction_factors`
     from this data point (same least-squares formula
     `calibrate_measurements.py` uses, which reduces to a plain ratio
     for n=1) — **user confirmed the corrected numbers now land close to
     their tape measurements.** Honestly flagged as a single-person,
     single-setup calibration, not a general one.
  4. Voice guidance kept speaking after navigating away from `/measure`
     mid-capture — `speechSynthesis.speak()` is fire-and-forget and
     wasn't cancelled by the existing cleanup function. One-line fix.
  5. Webcam preview was `hidden` on the capture screen (no way to see
     where to stand) — unhidden it, mirrored via CSS, and fixed a
     follow-up zero-height rendering bug with an explicit `aspect-ratio`.
- **Also fixed, from an automated background security review mid-build**
  (not part of this live-testing round, but closed out in the same
  overall effort): a use-after-free in segmentation mask handling that
  segfaulted the process (reproduced directly), `clean_mask()` being
  defined/tested but never actually wired into the production path
  (raw soft masks were being used for gating/geometry, confirmed to
  inflate measurements ~8x), double heavy-model inference per frame, a
  missing lock on the shared model under concurrent threadpool access,
  and an unbounded pipeline-replay loop after a successful result.
- **User then requested removal of the entire legacy single-photo sizing
  flow** (the "Continue to sizing" button, `#screen-result`,
  `/recommend-size-from-image`, `measurement_legacy.py`) now that
  `/measure` supersedes it. Confirmed the two flows shared no code
  (only the common DB save endpoint, which `/measure` already calls
  directly) before deleting. `/recommend-size` (direct cm input) and the
  rule+ML sizing engine were kept — a separate, still-functional piece of
  Module 6, not part of the legacy photo flow.
- **Verified:** every fix above was driven by either a reproduced failure
  (segfault, a hung test proving a missing socket-close, a `grep` proving
  zero call sites) or real data from the user's own device (visibility
  numbers, tape measurements) — never guessed-and-shipped. Full backend
  suite 119/119 passing (down from 122 — the 3 deleted legacy tests, zero
  other regressions). `git diff --stat` against the session-start commit
  confirms zero `backend/db/` files touched across the entire effort,
  including this cleanup round.
- **Open/still not fully verified:** the n=1 calibration is specific to
  one person/camera/lighting setup — a second person's tape measurements
  would be the next real test of whether it generalizes at all, or
  whether the per-measurement correction factors need to become
  per-body-type or otherwise smarter. Phase 7's mobile-viewport check and
  Phase 9's Back-button walkthrough remain separately open (unrelated to
  this work). Active phase stays Phase 9.

### 2026-10-06/07 — Phase 5 reopened: dual-view measurement rebuild

- **User-reported problem:** the Phase 5 single-photo measurement estimate
  (`estimate_measurements_cm()`) was confirmed inaccurate — wrong heights,
  too-small waists, and no real depth concept at all (every circumference
  was just `width_cm × 2.5`, a flat constant). User supplied a detailed
  spec for a real-time, dual-view (front+side) MediaPipe-segmentation +
  OpenCV-geometry rebuild. Brainstormed, designed, and planned before any
  code (see `docs/phase-logs/phase5-plan.md`'s 2026-10-06 addendum + the
  15-task implementation plan appended after it) — Phase 5 formally
  reopened with the user's explicit approval, since Phase 9 was the active
  phase and this targets an already-shipped, checked-off module.
- **Did** (all 15 plan tasks, executed inline/native with TDD throughout —
  every step's failing test watched RED before the matching implementation,
  then GREEN; see the plan file's "Implementation Plan" section and its
  SDD ledger at `.superpowers/sdd/phase5-plan/progress.md` for the full
  per-task record):
  - `backend/sizing/measurement_legacy.py` — the old single-photo
    estimator, moved verbatim (renamed from `measurements.py`); the
    existing `/recommend-size-from-image` endpoint is untouched and still
    passes its original 3 tests unmodified.
  - `backend/sizing/measurement_config.json` — every threshold/ratio/
    factor/range in one file, nothing hardcoded.
  - `backend/sizing/{mask_utils,scale,geometry,aggregate,validate,
    capture_state,pipeline}.py` — segmentation-mask cleanup + largest-
    component + row scanning; top-of-head-to-heel pixel scale; torso-
    ratio "levels" (neck/chest/waist/hip) with mask width/depth scanning
    and Ramanujan ellipse circumference; median+MAD outlier-removal
    aggregation across 30 frames/view; plausibility validation; a
    front-then-side capture gating state machine (visibility, distance,
    centering, pose/arms-away/profile, stillness checks); and the
    orchestrating `run_measurement_pipeline()` entry point, schema-
    compatible with the legacy output `{chest_cm, waist_cm, hip_cm}` plus
    extras (neck/shoulder/sleeve/torso/inseam/height) that never reach the
    DB layer.
  - `backend/pose/estimator.py` — a second, isolated heavy-model
    `PoseLandmarker` (`get_landmarks_heavy`/`get_body_mask_heavy`) for
    measurement capture; the existing lite-model path AR try-on depends on
    is byte-for-byte unchanged (regression-tested directly).
  - `backend/api/sizing.py` — new `WS /ws/measure`, reusing `/ws/tryon`'s
    exact base64-JPEG-per-message protocol; no new dependency.
  - `ml/training/calibrate_measurements.py` — offline tape-measurement
    vs. predicted error/calibration tool (MAE, mean/% error, least-squares
    correction-factor fitting), writes back into `measurement_config.json`
    only after an interactive y/N confirmation.
  - `frontend/src/ui/measurementCapture.js` + `app.js`/`index.html`/
    `client.js` wiring — a new `/measure` screen (height input → front
    capture with on-screen + voice guidance → side capture → result →
    "Save to profile", which posts only `{chest_cm, waist_cm, hip_cm,
    fabric_type}` to the existing, unmodified
    `POST /users/{user_id}/measurements`).
  - **Mid-plan, an automated background security review** flagged 4 real
    issues on the `/ws/measure` commit: the heavy-model inference ran
    synchronously inside the async WS loop (would freeze the whole server
    per frame — fixed with `run_in_threadpool`, matching the existing
    `tryon_ai` precedent); a malformed base64 message raised an unhandled
    `binascii.Error` out of the route (reproduced directly, then fixed with
    a try/except); a connection could be held open forever forcing
    unbounded heavy-model inference (fixed with a new
    `max_attempts_per_view` cap + a `CaptureState.TIMEOUT` that now closes
    the socket); and a missing height-range check on the *legacy* HTTP
    endpoint, which was correctly left alone since the user's hard
    constraint requires that endpoint to stay byte-for-byte unchanged.
  - Several plan-authoring defects were caught and fixed via direct
    numeric verification before trusting them (not blind transcription):
    an inclusive-pixel-range off-by-one in the mask width-scan formula
    (`run[1]-run[0]` → `+1`), two hand-picked test expected-values that
    were themselves arithmetic errors (median-of-even-list miscalculated
    by the plan author), a sign-convention contradiction between a
    docstring and its own test, and a synthetic test fixture (uniform-
    width rectangle mask) that made the neck measurement pick up full
    torso width — all recorded with their reasoning in the SDD ledger.
- **Verified:** `pytest tests/` passes **111/111** (108 new + 3 pre-
  existing-file renames unaffected), including every DB test, users test,
  tryon test, and the legacy measurement test, all unchanged in outcome.
  `git diff --stat` against the session-start commit confirms **zero**
  files under `backend/db/` were touched anywhere in this work. The new
  `/ws/measure` route was driven end-to-end over a **real socket** (not
  ASGI-internal `TestClient`) with a real `websockets` client and the
  project's real pose model — confirmed real heavy-model inference, real
  base64 decode, and the gating state machine all work without crashing
  across 35 real round-trips (full `uvicorn backend.main:app` boot wasn't
  possible in this sandbox — its startup hook reaches MongoDB Atlas, which
  this sandbox can't reach, confirmed in isolation; `/ws/measure` itself
  has no DB dependency, so a minimal scratch app mounting the same
  unmodified router was used instead, same class of environment
  limitation as this project's existing "no webcam/GUI here" notes).
- **Open/blocked — not verified by me:** the dual-view pipeline's real-
  world accuracy against an actual tape measurement is **not yet
  established** — needs a human with a webcam, a tape measure, and network
  access to Atlas to walk the live `/measure` screen (voice guidance
  audible, front/side capture completing, a real result, "Save to
  profile" round-tripping) and then run `ml.training.calibrate_measurements`
  against real tape data to produce honest error numbers before this is
  trusted beyond "the mechanics work." The corresponding Phase 5 exit
  criterion is left unchecked above until that happens. Active phase
  flipped back to Phase 9 below.

### 2026-09-10 — AI try-on bugfix (half-sleeve garment rendering as sleeveless)
- **User-reported bug, with photo evidence:** selected a half-sleeve garment
  ("classic tee") for the CatVTON-based AI try-on, but the generated result
  only replaced the area of the original sleeveless shirt the person was
  wearing — no sleeve appeared on the arms.
- Root-caused (systematic-debugging, not a guess-fix) before touching code:
  wrote a standalone diagnostic script (not committed — scratchpad only)
  that calls `_torso_mask()` directly against the existing
  `tests/fixtures/sample_person.jpg` fixture and prints the mask's actual
  per-row pixel x-extent, without running CatVTON's slow pipeline. Confirmed
  numerically: the mask was 145px wide at shoulder height but only 74px by
  mid-torso — the torso band (shoulder-x ± a small margin, shoulder-y to
  hip-y) is intersected with the real body silhouette (`get_body_mask`),
  and in a normal pose that intersection narrows back down to roughly the
  torso's own width well before reaching the elbow. The old code had no
  region at all explicitly reaching down either arm to compensate, so
  whatever a full-length sleeve would need to cover on the arm mostly fell
  outside the mask and stayed as original (unmasked) pixels — i.e. the
  original sleeveless shirt/bare arm, exactly matching the reported symptom.
  Verified this against a second synthetic "arms hanging at sides" pose
  (matching the user's actual photo, unlike the fixture's atypical
  sideways-arm pose) — same narrowing confirmed before the fix.
- Fix: `backend/tryon/ai_tryon.py`'s `_torso_mask()` now draws a thick line
  from each shoulder landmark partway toward the matching elbow landmark
  (MediaPipe indices 13/14, already available from the existing 33-point
  pose output — no new landmark data needed) onto the band before
  intersecting with the silhouette, giving the mask an explicit arm-shaped
  region instead of relying on the torso rectangle's margin alone.
  `# ponytail:`-flagged: the sleeve length/thickness fractions are a
  heuristic, same class of guess as the pre-existing x_margin; upgrade path
  is real fit-photo measurements if this ever needs more precision.
- Verified: re-ran the diagnostic script after the fix — mask width at
  shoulder height grew from 145px to 223px, and the synthetic arms-at-sides
  check confirmed the mask now stays ~195-200px wide all the way down to
  elbow height (previously narrowed to torso-width partway down). Added
  `test_torso_mask_covers_upper_arms_for_a_half_sleeve` (synthetic
  landmarks, asserts the mask covers the elbow x-position at mid-arm
  height) to `tests/backend/tryon/test_ai_tryon.py` as a regression test.
  `pytest tests/` passes (62/62).
- Open/blocked: **Not verified end-to-end** — confirming the actual
  generated garment image now visibly has a half-sleeve requires running
  CatVTON's full pipeline (~15-18 min/image on this CPU, per the Phase 7
  feasibility investigation), which wasn't run this session. The mask
  geometry fix is evidence-based and tested in isolation, but the user
  should re-run the AI try-on on the same photo/garment and confirm the
  rendered result now shows a sleeve before this is considered fully closed.

### 2026-09-09 — Phase 9 (Authentication, Roles & Routing)
- Did: Extended `backend/db/users.py`'s existing user model (no new
  collection) with `name`, `role` (default `"user"`), `created_at`; added
  `get_user_by_id`/`list_users`/`ensure_admin_seeded` (idempotent, seeds one
  admin from new `ADMIN_EMAIL`/`ADMIN_PASSWORD` env vars, no-ops if
  unconfigured — called from a new FastAPI startup hook in `backend/main.py`).
  `backend/api/users.py`: `register` now validates name/email
  format/password length (≥8 chars, stdlib `re`, no new dependency)/
  password-confirmation match via Pydantic v2 validators, all server-side —
  role is never accepted from the client. Refactored the existing bearer-
  token check into a shared `_authenticated_user_id()` helper so the
  existing `require_user` (path-scoped) and new `require_admin` (re-fetches
  role from Mongo by the token's user_id, never trusts a client-supplied
  role) share one code path instead of duplicating token verification. New
  `GET /admin/users` (admin-only) returns `id/name/email/role/created_at`,
  explicitly excluding `password_hash`.
  Frontend: root-caused the browser-Back-leaves-the-site bug (confirmed by
  reading `app.js` — screens were toggled via `.hidden` with zero calls to
  `history.pushState` anywhere in the codebase, so the app never occupied
  more than one browser-history entry). Added `frontend/src/ui/router.js`
  (stdlib `pushState`/`popstate`, no dependency) mapping real paths
  (`/login`, `/register`, `/home`, `/tryon`, `/result`, `/admin`) onto the
  existing `showScreen()` function rather than replacing it. Added
  `frontend/src/ui/auth.js` (`localStorage`-backed session) and three new
  screens in `index.html` (login/register/admin), styled to match the
  existing "editorial dark" theme — no new CSS framework.
  `frontend/serve.py` (new): stdlib `http.server` subclass with SPA
  fallback (serves `index.html` for any path with no matching file), since
  `python -m http.server` 404s on a refresh at `/login` etc.
  **Real bug found and fixed while reading `viewer.js` for this work** (not
  hypothetical — confirmed by reading the code): `startTryOn()` opened a new
  WebSocket + `setInterval` + webcam stream without ever closing the
  previous ones, so re-selecting a garment leaked a duplicate connection.
  Added `stopTryOn()`, called defensively at the top of `startTryOn()` and
  automatically whenever `showScreen()` enters any screen outside the
  `{ar, result}` pair (the AR and result screens deliberately keep sharing
  one live feed — `captureFrameBlob()` on the result screen reuses it, so
  cleanup must NOT fire between those two, only when actually leaving the
  try-on flow).
  Corrected this file's own stale claim (below) that CatVTON was rejected —
  `backend/tryon/ai_tryon.py` shows it was built in a later, undocumented
  session; left untouched per this phase's scope.
- Verified: `pytest tests/` passes (61/61 — extended `tests/backend/db/
  test_users.py` and `tests/backend/api/test_users.py` for name/role/
  created_at, `require_admin` 403-for-user/200-for-admin, register
  validation rejections, and that register/login responses never leak
  `password_hash`). **Real, live verification against Atlas, not just
  `TestClient`:** booted `uvicorn backend.main:app` for real and drove
  register → duplicate-register (409) → wrong-password login (401) →
  correct login (200, returns `role`) → normal user hits `/admin/users`
  (403) → admin login → admin hits `/admin/users` (200, full user list,
  `password_hash` absent) all over real HTTP. Read the new user's raw
  Mongo document directly — `password_hash` confirmed not equal to the
  plaintext password, straight off the live cluster, not mocked. The admin
  user list response also incidentally proved backward-compatibility: an
  old pre-Phase-9 user document (no `name`/`role`/`created_at` fields)
  came back with sane defaults (`name: ""`, `role: "user"`) instead of
  crashing the endpoint.
  Also booted `frontend/serve.py` for real and curled it: `/` (real file)
  → 200, `/login` and `/tryon` (no matching file, SPA fallback) → 200 with
  the actual login/register markup in the body (not a blank 200), a real
  static asset (`/src/ui/styles.css`) → 200 with the correct content-type.
  **Bug found and fixed during this verification, not assumed working:**
  `http.server.test()`'s default bind picked an IPv6-only socket on this
  machine, so the server showed as LISTENING but refused IPv4
  `127.0.0.1` connections — fixed by passing `bind="127.0.0.1"` explicitly,
  matching how the backend already binds.
- Open/blocked: **Not verified by me** — this environment has no
  browser/GUI/webcam (same limitation as Phases 2/3/7), so the actual
  browser-Back-button behavior and the webcam-leak fix haven't been driven
  through a real browser yet, only code-reviewed and reasoned through. Both
  Phase 9 exit criteria below need a human walkthrough (Chrome/Edge, real
  webcam) covering: fresh visit → login gate; register → login → home;
  select a garment → try-on → browser Back → home → select a different
  garment → confirm (via DevTools Network tab) no duplicate WebSocket;
  refresh on a protected route stays logged in; logout then Back can't
  reach a protected screen; typing `/admin` as a normal user redirects
  away. Screenshots should be saved to `docs/phase-logs/` per the existing
  convention once done.

### 2026-09-09 — Phase 7 addendum (3rd garment + real gallery thumbnails)
- **User asked for more garment options, and to actually see photos when
  choosing** (the gallery cards previously all showed the same generic SVG
  icon regardless of which garment they represented).
- Did: Sourced one more free-licensed, unbranded flat-lay/hanging garment
  photo (Pexels License, photographer "Hanna Pad") after exhaustively
  searching Pexels/Unsplash/Pixabay for additional clean options — most
  results were worn-by-model shots, folded shirts, or (one explicitly
  rejected) a folded mint-green shirt with a clearly readable "PANMAX" brand
  tag, same trademark-association concern as an earlier rejected candidate
  this phase. Cropped out the hanger hook, ran it through the same
  established GrabCut + anchor-computation pipeline as the first two
  garments, verified the alpha silhouette and anchor placement visually
  before committing. Added as "Black Tee" to `_SEED_GARMENTS`
  (`backend/db/garments.py`) — the existing upsert/prune seeding logic
  picked it up on the live Atlas cluster with no extra code.
  **Gallery now shows real photos:** added a `/tryon-assets` static file
  mount in `backend/main.py` (Starlette's `StaticFiles`, already part of
  FastAPI, no new dependency) exposing `backend/tryon/assets/` so the
  frontend can fetch the same images already used server-side by the
  overlay/AI-tryon pipelines — no duplicated image files. `frontend/src/ui/
  app.js`'s gallery cards now render an `<img>` pointing at each garment's
  real photo instead of the placeholder SVG icon (removed, now dead code).
- Verified: `pytest tests/` passes (46/46 — updated 4 existing tests whose
  garment-count/name-set assertions were hardcoded to the old 2-garment
  catalog). Confirmed live against Atlas: `GET /garments` returns all 3
  entries with correct `image_path`/`anchors`; `/tryon-assets/black_tee.png`
  and `/tryon-assets/classic_tee.png` both return 200. Booted the real
  frontend + backend and screenshotted the actual rendered gallery (headless
  Edge) — all 3 cards show their real, visually distinct garment photos
  (two white tees, one black), not identical placeholder icons.
- Open/blocked: None for this addendum. Still open from earlier in Phase 7:
  a full live webcam walkthrough of the whole flow post-fix, and the mobile
  viewport check, needed before Phase 7's two exit criteria are checked off.

### 2026-09-03 — Phase 7: real AI virtual try-on evaluated and rejected (time-boxed)
- **User asked to pursue genuine AI-based virtual try-on** (VITON/CatVTON/
  IDM-VTON-style — a garment visibly warping/draping onto the actual body,
  not a 2D affine warp) instead of the real-photo overlay, after seeing it
  live and still not being satisfied. This directly risks conflicting with
  `00_PROJECT_OVERVIEW.md`'s hard constraints (CPU-only, no extra hardware,
  no paid APIs), so it was investigated with real evidence rather than
  either refused outright or built blind — **user agreed to a time-boxed
  feasibility spike** before any commitment to build it for real.
- Did (research + a real, isolated hardware test — nothing below touched
  the shipped app):
  - Researched current (2026) open-source try-on models (CatVTON, IDM-VTON,
    OOTDiffusion). Found real published numbers: even on datacenter GPUs
    (A100/L40S) these take 11-46+ seconds per image; no one publishes
    CPU-only benchmarks, which is itself a signal.
  - Checked CatVTON's actual requirements: pins `torch==2.1.2`,
    `xformers==0.0.23.post1`, `transformers==4.27.3` (all old, GPU/CUDA-
    oriented), hardcodes `device='cuda'`, and its automatic masking depends
    on DensePose (Detectron2-based — no reliable Windows/pip wheel, a likely
    repeat of the Open3D installability wall). License is CC BY-NC-SA 4.0
    (non-commercial) — fine for this academic project, but would need
    stating plainly in the report if ever used.
  - **Instead of stopping at secondhand numbers, ran a real, hardware-
    grounded test on this machine:** confirmed `diffusers`/`transformers`/
    `accelerate` (current versions, not CatVTON's old pins) install cleanly
    on this Python 3.14 env — no wheel wall this time. Downloaded the base
    Stable Diffusion inpainting model (4GB, fits easily in 61GB free disk)
    and timed real inference: **~5.8s/denoising-step at 512×512, ~5 min/
    image at the default 50 steps; extrapolated to CatVTON's real 768×1024
    target resolution, ~15-18 min per single try-on image** on this CPU.
  - Asked whether a free-tier GPU (Google Colab, which does fit "free-tier
    cloud services") would help: yes, ~20-50x based on the published GPU
    numbers above — but flagged the real tradeoffs (free-tier GPU
    availability isn't guaranteed, sessions time out, and it would mean a
    second manually-run system with a tunnel URL this backend depends on —
    the only module in this project that wouldn't be self-contained via a
    single `uvicorn` command).
- **User's decision, given the real numbers: stay with the real-photo
  overlay.** 5-18 minutes per image (CPU) isn't workable for a submission
  that needs to run reliably at grading/demo time, and the Colab-GPU
  workaround trades that for a different, still-real reliability risk.
- Verified: `pytest tests/` passes (43/43, unaffected — this was an
  isolated experiment, no application code was touched). Cleaned up
  afterward: `pip uninstall`'d `diffusers`/`transformers`/`accelerate` and
  deleted the 4GB Hugging Face model cache; confirmed `requirements.txt`
  has none of them (the file's other pending diffs are legitimate
  accumulated additions from Phases 2-6, never committed since Phase 1 —
  unrelated to this experiment).
- Open/blocked: None — this line of investigation is closed, not left
  half-done. The real-photo overlay (previous addendum) remains the shipped
  AR try-on implementation. Still need the human webcam walkthrough +
  mobile check to close out Phase 7's exit criteria.

### 2026-09-03 — Phase 7 addendum (real 2D photo overlay, replacing the 3D box)
- **User feedback after seeing the new shirt-shaped GLBs live:** still didn't
  read as "real clothes" — a shaped 3D box is still a box. Asked user to
  choose between three tiers of realism (real garment photos via the
  existing but unused Phase 3a 2D-overlay code / nicer downloaded 3D models
  / a genuine AI virtual-try-on system requiring a dataset). **User chose
  real photos.** This is an architecture swap, not an asset swap: Three.js/
  glTF drop out of the live AR screen entirely, replaced by the backend
  warping a real garment photo onto the frame via OpenCV and sending back
  the finished image.
- **Photo sourcing (user's call, given the options):** I searched
  Pexels for free-licensed garment photos rather than the user supplying
  their own. First candidate had a visible designer brand tag (Comme des
  Garçons) — rejected on trademark-association grounds even though the
  *photo's* license was fine. Settled on two clean, unbranded, purpose-made
  "blank product mockup" photos — Pexels License (free for commercial/
  non-commercial use, no attribution required), photographers "Mr. Mockup"
  and "mockupbee". Could not find a comparable tank-top/colored option after
  a reasonable search; user confirmed proceeding with 2 white tees rather
  than blocking on finding a 3rd.
- **New backend asset location (flagged and confirmed with user, since it
  didn't fit `01_ARCHITECTURE.md`'s existing structure):** added
  `backend/tryon/assets/` for these backend-read images (`frontend/assets/
  garments/` is documented as browser-loaded glTF only) — documented in
  `01_ARCHITECTURE.md`.
- Did: Background-removed both source photos with OpenCV **GrabCut**, not a
  naive corner-color-distance threshold — one source photo turned out to
  have a two-tone studio backdrop seam, which broke the simpler approach
  (corner sampling picked one backdrop tone, so most of the *other* tone got
  misclassified as foreground, corrupting the whole cutout — caught by
  actually inspecting the resulting alpha mask, not assumed correct).
  GrabCut on the full 7600×5066 source was extremely slow, so added a
  900px-max-dimension downscale before processing (plenty of resolution for
  a torso overlay; also keeps the shipped asset small). Anchor points
  (shoulder/shoulder/hip pixel positions the overlay warps from) are now
  **computed automatically** from each photo's alpha-silhouette bounding
  box instead of one hardcoded constant for a single demo image — the old
  `warp_garment()` only supported one global anchor set, which the original
  Phase 3a author explicitly flagged as "out of scope for a single demo
  garment"; now in scope, `anchors` is a parameter (defaults to the old
  constant, so the original demo/tests are untouched).
  Rewrote `backend/api/tryon.py`: `/ws/tryon` now takes a `?garment=<name>`
  query param, looks it up in `garment_catalog` once per connection, and
  replies with `{tracking, composited_frame}` (a real composited JPEG)
  instead of raw landmark/joint coordinates. `backend/db/garments.py`'s seed
  list now holds `image_path`/`anchors` (Classic Tee, Relaxed Tee) instead
  of the glTF `model_path` entries built earlier this same session — those
  `.glb` files and their DB entries are now superseded, left on disk
  unused rather than deleted (matches the existing pattern for retired
  placeholder assets). `frontend/src/ar/viewer.js` rewritten: no more
  Three.js/GLTFLoader/camera-projection math at all — the webcam `<video>`
  is now a hidden capture-only source, and `#viewer` is a plain 2D canvas
  that just draws whatever composited frame the backend sends back. Net
  code reduction, not addition. `index.html`'s Three.js CDN importmap
  removed (no longer used anywhere in the live app).
- Verified: `pytest tests/` passes (43/43 — `test_tryon.py` rewritten
  around the new `composite_frame()`; `test_garments.py` updated for the
  new seed names/fields; `test_overlay.py` untouched and still passing
  since `anchors` defaults to the pre-existing constant).
  **Real end-to-end verification, not just unit tests:** booted a temporary
  backend against live Atlas and drove `/ws/tryon` directly with a real
  Python websocket client and the project's own pose fixture image.
  **First attempt showed no garment at all — investigated rather than
  assumed working:** root cause was my own test script hitting `/ws/tryon`
  directly without first calling `GET /garments` (which is what triggers
  catalog seeding) — ordinary app usage always hits the gallery first, so
  this wasn't reachable from the real UI, but worth catching properly
  rather than shipping unverified. After seeding, re-ran: garment rendered,
  but skewed/hanging off to one side on this specific fixture. **Isolated
  the cause instead of guessing:** re-ran the *original* Phase 3a garment/
  anchors against the same fixture — it rendered upright and correctly
  sized, proving the skew wasn't inherent to narrow/turned poses in
  general. Printed the fixture's actual shoulder landmark pixel positions:
  the photographed person is in a sideways yoga lunge, shoulders only ~86px
  apart in image-space — a genuinely atypical, non-frontal pose for a
  try-on demo. Confirmed by testing against a synthetic **frontal** pose
  (shoulders/hips spread symmetrically, the intended/common case): the
  shirt rendered cleanly, correctly aligned collar/shoulders, natural
  drape, crisp cutout edges — a convincing real-clothes result. The
  fixture's skewed result is an honest, now-documented limitation of the
  affine-warp technique on extreme non-frontal poses (inherent to using a
  3-point 2D affine transform at all, same class of limitation Phase 3a
  always had), not a bug in this session's changes.
- Open/blocked: Still need a human to walk the real flow live (webcam,
  standing normally facing the camera) and confirm the shirt renders as
  well as the synthetic frontal test suggests it should, plus the mobile
  viewport check. Neither of Phase 7's exit criteria are checked off yet.

### 2026-09-03 — Phase 7 addendum (real garment shapes, not a box)
- **User-reported bug, root-caused:** AR try-on still showed a plain orange
  box, and the gallery had nothing to pick between. Root cause:
  `shirt_placeholder.glb` (Phase 3) is a single solid orange rectangular
  prism, not shirt-shaped at all — confirmed by parsing its own glTF JSON
  (`baseColorFactor: [0.957, 0.522, 0.259]`, one box mesh, no sleeves) — and
  `garment_catalog` only ever had that one seeded document.
- **User chose, given two options:** build better placeholder shapes
  ourselves now (free, local, no licensing risk, ships immediately) and
  evaluate sourcing higher-fidelity downloaded glTF models later as a
  separate follow-up, rather than doing the download path now.
- Did: Generated 3 new `.glb` garments (`crew_neck_tee.glb` navy,
  `vneck_tee.glb` cream, `tank_top.glb` olive) in
  `frontend/assets/garments/` — each a torso box + 2 sleeve boxes (or none,
  for the sleeveless tank), same stdlib `struct`/`json` GLB-building
  technique as the original placeholder, torso height fixed to match the
  `GARMENT_BOX_HEIGHT` constant already baked into `viewer.js`'s AR scaling
  so no frontend JS changes were needed for the shapes themselves.
  **Root-cause fix in `backend/db/garments.py`:** the old
  `seed_garment_catalog()` only inserted seed docs if the collection was
  *completely empty* — meaning any future edit to the seed list would
  silently never reach an already-seeded Atlas cluster. Rewrote it to
  upsert each seed entry by name **and** prune any catalog document whose
  name is no longer in the list, so the live catalog always matches
  `_SEED_GARMENTS` exactly, no manual DB cleanup ever needed again.
- Verified: `pytest tests/` passes (42/42 — 2 new tests: seeding twice
  upserts idempotently to exactly 3 documents, and re-seeding after a stale
  "Placeholder Shirt" document is manually inserted correctly removes it).
  Validated all 3 new `.glb` files parse as structurally valid glTF (magic/
  version/chunk-length checks, same as Phase 3's original binary
  verification). Booted a temporary backend against your **live Atlas
  cluster** and confirmed over real HTTP: before the pruning fix, the old
  "Placeholder Shirt" document was still returned alongside the 3 new ones
  (4 cards) — after the fix, `GET /garments` returns exactly the 3 real
  garments, stale entry gone. Screenshotted the live gallery (headless Edge)
  showing all 3 real cards rendering side by side.
- Open/blocked: Still need you to confirm one of the new shapes actually
  renders correctly on your body in the live AR view (needs a real webcam,
  which this environment doesn't have) — they're still simplified box-based
  placeholders, not tailored/draped cloth, which is an explicit, documented
  limitation, not a bug. Sourcing higher-fidelity downloaded models remains
  a possible follow-up if the visual bar still isn't high enough after
  seeing these live.

### 2026-09-03 — Phase 7 (Frontend Polish, Module 8)
- **Scope confirmed with user before building:** Phase 7's exit criteria
  only name camera → AR try-on → size result + a mobile check. Recommended
  skipping login/measurement-history UI (Module 7's endpoints exist but
  wiring a login screen isn't in the exit criteria or Module 8's DoD) and
  skipping a `/classify-fabric` upload step (not named in Phase 7's tasks) —
  user confirmed keeping scope minimal.
- Did: Built the 3-screen flow — `frontend/index.html` restructured into
  gallery / AR try-on / size-result sections; new `frontend/src/ui/app.js`
  (screen state machine) and `frontend/src/api/client.js` (`getGarments()`,
  `recommendSizeFromImage()`); `frontend/src/ar/viewer.js` refactored from
  auto-run-on-load into exported `startTryOn(garmentModelPath)` +
  `captureFrameBlob()` so the gallery selection drives which glTF loads and
  the size screen reuses the live webcam frame instead of asking for a
  second photo.
  **Bug found and fixed during manual walkthrough (user-reported):** the
  gallery showed "failed to load garments: Failed to fetch" — root cause was
  CORS: `frontend/` (served on its own static-server port) and the backend
  (port 8000) are different origins, and `backend/main.py` had no CORS
  headers configured. Fixed once, at the source (`CORSMiddleware` added to
  the FastAPI app in `backend/main.py`), not patched per-endpoint. Wildcard
  origin is safe here since no cookies/credentials are used (bearer tokens
  are attached manually in JS, never auto-sent by the browser).
  **Visual redesign (user-requested follow-up):** replaced the bare dark
  placeholder UI with a designed "editorial dark" theme — Playfair Display
  (headings) + Inter (body) via Google Fonts, a charcoal/warm-gold color
  system defined as CSS custom properties in `frontend/src/ui/styles.css`,
  a sticky header with a 3-step progress indicator, a responsive product
  grid (`auto-fill` columns, collapsing at 1024px/640px/400px breakpoints)
  replacing the old plain-text garment list, CSS-only skeleton-shimmer
  loading cards and a spinner for the sizing request, and real button
  styles (hover/active states). Garment thumbnails are a hand-authored
  inline SVG placeholder icon, not real product photography — the DB schema
  (`backend/db/garments.py`) has no image field, and sourcing stock photos
  would repeat the licensing risk already avoided in Phases 3–4. Plain CSS
  chosen over Tailwind (3 screens didn't justify a new CDN dependency).
  `# ponytail:`-flagged: revisit if the UI grows past a handful of screens.
- Verified: `pytest tests/` passes (40/40, unaffected — no backend logic
  changed beyond the CORS middleware, no new tests needed for that). Booted
  the real backend (`uvicorn`, live Atlas `MONGO_URI`) and a static file
  server for `frontend/`, and — since this session had headless Edge
  available locally (`msedge.exe`, already installed, no new dependency) —
  drove the real page myself instead of only asking the user: screenshots
  captured at desktop (1440px), tablet (768px), and mobile (390px) widths,
  confirming the redesigned gallery renders correctly, the responsive grid
  reflows at each breakpoint, and `GET /garments` round-trips real data from
  the live Atlas cluster (rendered "Placeholder Shirt" card, not a mock).
  Also caught the skeleton-loading state mid-fetch in one shot, confirming
  it actually renders before data arrives, not just in theory.
  **Not verified by me:** webcam-driven AR try-on and the size-result
  submission need a real camera, which a headless browser doesn't have —
  same limitation as Phase 3. The user separately walked the gallery → AR →
  sizing flow live in Chrome and confirmed it worked end-to-end (this is
  what surfaced the CORS bug above, now fixed).
- Open/blocked: Phase 7 exit criteria not checked off yet — still need a
  human mobile-viewport check (Chrome DevTools emulator, on the *current*
  redesigned UI, not the pre-redesign one) and confirmation the full flow
  still works post-redesign, plus screenshots saved to `docs/phase-logs/`
  per the plan. `docs/phase-logs/phase7-plan.md` has the full design
  rationale and file list for both the functional build and the redesign
  addendum.

### 2026-09-02 — Phase 6 (Database & User Profiles)
- **Scope confirmed with user before building:** Module 7's DoD lists 4
  collections (`users`, `measurements_history`, `fitting_sessions`,
  `garment_catalog`), but Phase 6's exit criteria only exercise 2. User chose
  "build all 4, minimal versions" over trimming to just what the exit
  criteria require.
- **DB choice confirmed with user:** considered Supabase/Postgres (built-in
  auth would've meant less hand-rolled code) and SQLite (zero-setup,
  stdlib-only) as alternatives; user chose to stick with MongoDB Atlas as
  already documented in `01_ARCHITECTURE.md` and the contribution table.
- Did: Verified `pymongo==4.17.0` has a clean `cp314` wheel for this machine
  (`pip install --dry-run`) before committing to it — no repeat of the
  Open3D/TFLite gap from earlier phases. Added `mongo_uri`/`mongo_db_name` to
  `backend/core/config.py`'s `Settings` (defaults to `localhost:27017` so the
  app still boots without a real Atlas URI configured — routes that touch
  Mongo will fail until one is set). Added `MONGO_URI`/`MONGO_DB_NAME`
  placeholders to `.env.example`.
  Built `backend/db/`: `client.py` (`get_database()`, lazy `MongoClient`,
  same lazy-init pattern as `fabric_ml/classifier.py`), `auth.py`
  (`hash_password`/`verify_password` — stdlib `hashlib.pbkdf2_hmac` +
  `secrets`, 260k iterations, no new dependency), `users.py`
  (`create_user`/`verify_login`, raises on duplicate email), `measurements.py`
  (`save_measurement`/`get_measurements`, scoped by `user_id`), `garments.py`
  (`seed_garment_catalog` — idempotent, seeds the one existing
  `shirt_placeholder.glb` entry — /`list_garments`), `sessions.py`
  (`save_fitting_session`, manual-save only, not wired into `/ws/tryon`).
  `backend/api/users.py` — `POST /users/register`, `POST /users/login`,
  `POST`/`GET /users/{user_id}/measurements`, `GET /garments`,
  `POST /users/{user_id}/fitting-sessions`, registered in
  `backend/api/__init__.py`.
  **IDOR fix (post-build, caught by automated security review):** the first
  cut of this endpoint set had `{user_id}` as a bare path parameter with no
  check that the caller *was* that user — anyone could pass any user_id and
  read/write someone else's measurements. "No OAuth complexity" in
  `01_ARCHITECTURE.md` means no OAuth *provider* integration, not "skip
  access control entirely" — that was my own over-reading, not something
  the user asked for. Fixed with a stdlib-only signed token (`hmac` +
  `hashlib`, `backend/db/auth.py`'s `sign_user_id`/`verify_token` — no JWT
  library added): `/users/login` now also returns a `token`; a new
  `require_user` FastAPI dependency in `backend/api/users.py` verifies the
  `Authorization: Bearer` token's signature and rejects with 403 if it
  doesn't match the `{user_id}` in the path, applied to both measurement
  routes and the fitting-session route. Still no expiry/refresh — acceptable
  at this project's scope, flagged as the next gap if this ever needs to be
  more than a demo.
- Verified: `pytest tests/` passes (40/40 — new `tests/backend/db/` unit
  tests run against a hand-rolled `FakeDatabase`/`FakeCollection`
  (`tests/backend/db/conftest.py`, real `bson.ObjectId`s, ~40 lines) instead
  of a live Atlas cluster or a new `mongomock` dependency; covers
  password-hash randomness/verification, duplicate-email rejection,
  per-user measurement scoping, idempotent garment-catalog seeding, and
  fitting-session save. New `tests/backend/api/test_users.py` drives the
  same flow through real FastAPI routes via `TestClient` +
  `app.dependency_overrides[get_database]`, confirming register → login →
  save measurement → list measurement works end-to-end at the HTTP layer,
  plus 401-on-wrong-password, 409-on-duplicate-email, 401-on-missing-token,
  and 403-on-another-user's-token). Booted the real app in-process and
  confirmed `/health` still returns 200 — Mongo connection is lazy, so
  routes that don't touch the DB are unaffected.
- Open/blocked: none — closed out below same session, see addendum.

### 2026-09-03 — Phase 6 addendum (live Atlas verification)
- **Credential-handling incident (caught before any commit/push):** while
  setting up their free Atlas cluster, the user pasted the real connection
  string (with real DB username/password) into `.env.example` — the
  *tracked* template file — instead of `.env` (gitignored). `git status`/
  `git log` confirmed it was never committed, so nothing reached GitHub.
  Fixed by moving the real string to `.env` and restoring `.env.example` to
  placeholders; also caught and fixed a copy-paste bug in the string itself
  (the username still had its `<>` template brackets, which would have
  failed to authenticate). Recommended the user rotate the Atlas password
  anyway since it had passed through the chat transcript — they did.
  Generated a real random `SECRET_KEY` (`secrets.token_hex(32)`) for `.env`,
  replacing the `dev-secret-change-me` placeholder.
- Did: booted `uvicorn backend.main:app` against the user's real Atlas
  `MONGO_URI` and drove the exit-criteria flow over real HTTP
  (`curl`, not the in-process `TestClient`): registered a user, logged in
  (got back a signed token), saved a measurement, listed it back — all
  round-tripped through Atlas. Then **fully killed the server process**
  (`taskkill`, not just closing a client) and started a **brand-new
  process** on the same port — the only way stored data could survive that
  is if it's actually in the cloud DB, not in-memory — logged in again with
  the same credentials on the fresh process, and the measurement was still
  there. Also re-verified the IDOR fix live (not just in the test suite):
  no-token request → 401, request for a different user_id with a valid
  token → 403. Hit `/garments` once to confirm `garment_catalog` seeding
  works against the real cluster too (was 0 documents until this).
- Verified (password hashing): queried Atlas directly via
  `backend.db.client.get_database()` for the raw `users` document — stored
  `password_hash` field is `salt:hash` (pbkdf2-sha256) format, confirmed
  **not equal** to the plaintext password used to log in. Not a mock check
  — read straight off the live cluster.
- Exit criteria checked off below: both now genuinely verified against a
  real cloud database, not the fake-collection test double. Ready for
  review before Phase 7 (Frontend Polish).

### 2026-08-09 — Phase 5 (Size Recommendation Engine)
- **Architecture gap flagged and resolved (approved by user before proceeding):**
  Module 6's spec says it depends on Module 2 for "measurements," but no
  module produces real-world cm measurements from pose — Module 2 gives raw
  image-normalized landmarks, Module 3 gives hip/torso-scale-normalized
  *ratios*, and `/measure` is still Phase 1's stub. Deriving real cm from a
  single 2D camera needs a scale-reference calibration step (e.g. user
  height) that doesn't exist in this codebase and isn't any module's
  deliverable. **Scoped `/recommend-size` to accept measurements
  (`chest_cm`/`waist_cm`/`hip_cm`) directly as request input** rather than
  from the pose pipeline — matches the exit criteria's "hand-checked
  measurement sets" wording and keeps Module 6 usable standalone per its own
  DoD. Camera → cm calibration is flagged as open work for Phase 7, not
  silently built into this phase.
- Did: Built `backend/sizing/rules.py` — `recommend_size_rule_based()`, a
  generic XS–XXL chest-circumference chart (a commonly published apparel
  convention, not measured/invented data), with linear confidence falloff
  near band edges and a flat 2cm stretch-fabric shift
  (`# ponytail:`-flagged heuristic, upgrade path noted for when the fabric
  ML module outputs real elasticity data). Works with zero ML dependency.
  Built `ml/training/prepare_sizing_data.py` — generates 1200 synthetic
  (chest/waist/hip) → size samples (Gaussian around each band center with
  boundary overlap noise, chest-to-waist/hip offsets from typical body
  ratios), labeled by the same rule chart. **No real fit-outcome dataset
  exists under this project's constraints (no paid API, no hardware, no
  return data) — this is explicitly synthetic, documented as such, not
  presented as real.** `ml/training/train_sizing_model.py` trains a
  `scikit-learn` `RandomForestClassifier` (first real use of scikit-learn,
  already listed in `01_ARCHITECTURE.md`'s tech table) on the synthetic
  split, saves via stdlib `pickle` to `ml/models/sizing_model.pkl`
  (gitignored). `backend/sizing/ml_layer.py` lazy-loads that pickle (same
  lazy-init pattern as `fabric_ml/classifier.py`) and returns `None` if the
  artifact is missing, so the endpoint gracefully falls back to rule-only
  confidence — added a code comment documenting the pickle load is safe
  (self-generated locally, gitignored, never from a network or user-supplied
  source). `backend/api/sizing.py` — `POST /recommend-size`, combines both
  layers (`method: "rule+ml"` when the ML model is loaded, `"rule-only"`
  otherwise), registered in `backend/api/__init__.py`. Added
  `scikit-learn==1.9.0` to `requirements.txt` — installed cleanly for this
  machine's Python 3.14 (no wheel-availability gap this time, unlike
  Open3D/TensorFlow Lite in earlier phases).
- Verified: `pytest tests/` passes (16/16 — new
  `tests/backend/sizing/test_rules.py` covers 6 hand-checked chest
  measurements against the published chart plus a boundary case and the
  stretch-fabric shift; `test_ml_layer.py` checks the model returns a valid
  probability distribution over the 6 sizes). Ran
  `python -m ml.training.train_sizing_model` for real: **99.6% held-out
  accuracy on the synthetic split** (not fabricated — printed straight from
  `model.score()`; expected to be near-ceiling since the labels were
  generated by the same deterministic rule chart the model is learning to
  approximate, not real-world fit-outcome noise — this measures synthetic
  label-recovery, not real fit accuracy, and must be stated as such in the
  report). Booted the real app (`uvicorn backend.main:app`) and POSTed 5
  hand-picked measurement sets to `/recommend-size` over live HTTP — all 5
  returned the expected size from the published chart, `method: "rule+ml"`
  confirming both layers loaded and agreed.
- Open/blocked (resolved same session, see addendum below): Camera-derived
  (pose → cm) measurement input was not wired up as of the initial Phase 5
  build — closed out below after the user explicitly requested it.

### 2026-08-09 — Phase 5 addendum (camera landmarks → cm measurements)
- Did: User asked for the camera→cm gap (flagged above) to be closed. Built
  `backend/sizing/measurements.py` — `estimate_measurements_cm()` converts
  raw pose landmarks (Module 2) into approximate cm chest/waist/hip
  measurements using **user-entered height as the only available
  calibration reference** (no depth sensor or reference object under this
  project's "no extra hardware" constraint): nose-to-ankle-midpoint pixel
  distance sets a cm-per-pixel scale, shoulder/hip landmark widths convert
  to cm, waist is approximated as the shoulder/hip midpoint (no waist
  landmark exists), and circumference = width × 2.5 (a generic
  anthropometric ratio, `# ponytail:`-flagged for replacement if real
  ground-truth data ever becomes available). New endpoint
  `POST /recommend-size-from-image` (image + `height_cm` + optional
  `fabric_type`) in `backend/api/sizing.py` chains
  `get_landmarks → estimate_measurements_cm → recommend_size_rule_based /
  predict_size_probabilities` — the rule+ML combination logic was factored
  into a shared `_recommend()` helper so both `/recommend-size` and the new
  endpoint reuse it with zero duplication. Existing `/recommend-size`
  (direct cm input) untouched.
- Verified: `pytest tests/` passes (19/19 — new
  `tests/backend/sizing/test_measurements.py` checks real landmarks from
  `tests/fixtures/sample_person.jpg` produce plausible-range measurements,
  plus empty-landmarks/non-positive-height error cases). Booted the real app
  and POSTed the fixture photo + `height_cm=175` to
  `/recommend-size-from-image` over live HTTP — got back real numbers
  (chest≈113cm, waist≈89cm, hip≈65cm, size XL, confidence 0.18). The low ML
  confidence is a genuine, observed signal: this fixture's hip-width
  estimate falls well outside the proportions the ML layer was trained on,
  which is the ML layer correctly flagging an implausible body-shape
  estimate rather than a bug.
- Open/blocked: **Real-world cm accuracy is unverified** — no camera/GUI in
  this environment to check `estimate_measurements_cm()`'s output against an
  actual tape measurement. This must be done by a live human (webcam + tape
  measure) before the numbers from `/recommend-size-from-image` are trusted
  as more than a rough estimate; this is explicitly an approximation, not
  validated ground truth. Phase 5 exit criteria checked off below —
  unaffected, since they only require the rule-based baseline and the ML
  layer's data-source documentation, both still true.

### 2026-08-07 — Phase 4 (Fabric Classification ML)
- Did: Two architecture blockers found and resolved mid-phase (both flagged
  to and approved by the user before proceeding):
  1. **ML framework:** `01_ARCHITECTURE.md` specified TensorFlow Lite, but
     neither `tensorflow`, `tensorflow-cpu`, nor `tflite-runtime` have wheels
     for this machine's Python 3.14 (same class of gap as Phase 2's Open3D
     issue). Swapped to PyTorch (training) → ONNX, quantized, served via
     `onnxruntime` (inference-only, no torch needed at serve time). Updated
     `01_ARCHITECTURE.md`'s tech table and model-artifact naming convention.
  2. **Dataset:** originally planned to use TextileNet (fibre + fabric
     partitions), but its download links reported **14.5GB for a single
     partition** — confirmed via a `Range` HEAD request before committing to
     the download — against only 21GB free disk, and its `.tar.gz` format
     isn't range-extractable for cherry-picking classes. Downloads were
     stopped immediately once this was discovered, before filling the disk.
     Switched to the **Describable Textures Dataset (DTD)**
     (robots.ox.ac.uk/~vgg/data/dtd, Cimpoi et al. CVPR 2014), 625MB, direct
     HTTP, no auth — a size that actually fits "small". **Known limitation,
     documented and flagged, not hidden:** DTD labels by visual texture
     pattern, not fiber content, so there is no dataset with real
     cotton/polyester/silk/denim/stretch labels at this size. Each class was
     mapped to its closest DTD analogue: `stretch`→`knitted` (fabrics with
     stretch are predominantly knit — the strongest mapping), `denim`→
     `crosshatched` (twill weave reads as a crosshatch), `cotton`→`woven`
     (generic but reasonable), `polyester`→`meshed`, `silk`→`smeared` (the
     two weakest mappings — no clean synthetic-sheen or silk-like DTD class
     exists). This is real-image transfer learning, not a fiber-composition
     classifier — the accuracy number below measures texture-pattern
     recognition on the proxy classes, and this must be stated plainly in
     the final report, not glossed over.
  Built: `ml/training/prepare_fabric_data.py` (samples 120 images/class from
  DTD — the DTD max per class — 96/24 train/test split, stratified per
  class), `train_fabric_classifier.py` (frozen-backbone MobileNetV2 transfer
  learning, torchvision pretrained weights, 8 epochs, CPU), `export_onnx.py`
  (dynamo-based `torch.onnx.export` → `onnxruntime.quantization`'s
  `quant_pre_process` → `quantize_dynamic`, QUInt8 weights — the
  pre-processing step was required to work around a shape-inference
  incompatibility between the new dynamo exporter's graph and the quantizer,
  confirmed via a standalone smoke test before wiring it into the real
  script), `evaluate_fabric_classifier.py` (real accuracy + per-class +
  confusion matrix on the held-out test split). `backend/fabric_ml/
  classifier.py` (`classify_fabric()` — ONNX Runtime inference, lazy session
  init since the model file is a gitignored artifact not present on a fresh
  checkout), `backend/api/fabric.py` (`POST /classify-fabric`, registered in
  `backend/api/__init__.py`). Added `torch`, `torchvision`, `onnx`,
  `onnxscript` (needed by the modern `torch.onnx.export` path),
  `onnxruntime`, and `python-multipart` (required by FastAPI's `UploadFile`,
  missed in the original plan) to `requirements.txt`.
- Verified: `pytest tests/` passes (11/11 — new
  `tests/backend/fabric_ml/test_classifier.py` runs the actual quantized ONNX
  model against 5 checked-in fixture images, one per class, from
  `tests/fixtures/fabric/`). Ran `python -m ml.training.evaluate_fabric_classifier`
  for real: **78.3% overall accuracy (94/120 held-out test images)** — saved
  to `benchmarks/results/fabric_classifier_accuracy.json` with full per-class
  and confusion-matrix breakdown. Not fabricated — per-class accuracy ranges
  from 54% (denim) to 100% (silk), consistent with which DTD proxy textures
  are visually distinctive vs. easily confused, not a suspiciously uniform
  number. Booted the real app (`uvicorn backend.main:app`) and POSTed all 5
  fixture images to `/classify-fabric` over a live HTTP connection (not
  ASGI-internal test client) — got back real `{label, confidence}` responses
  for all 5 (2 of 5 matched their nominal class, consistent with the 78%
  aggregate accuracy on a 5-image sample).
- Open/blocked: None. Phase 4 exit criteria checked off below. Report must
  carry the DTD-proxy-labeling limitation explicitly — this is not a fiber
  classifier despite the class names, and `polyester`/`silk` are the weakest
  of the 5 mappings. `ml/models/raw_dtd/` (~618MB, gitignored) can be deleted
  to reclaim disk space; `prepare_fabric_data.py` will need it again if
  someone wants to resample or change `IMAGES_PER_CLASS`.

### 2026-08-07 — Phase 3 (Stage 3b bugfix)
- Did: User reported the garment box wasn't tracking torso position — it
  just sat at screen center regardless of where they stood. Root-caused
  (systematic-debugging, not a guess-fix): `/ws/tryon` was sending only
  `get_3d_skeleton`'s hip-centered, torso-length-normalized joints, and
  `viewer.js` positioned the garment from those. That normalization is
  *designed* to be translation/scale-invariant — proven by Phase 2's own
  `test_scale_and_offset_invariance` — so moving around the frame barely
  changes the values sent, and the box stayed put. 3a never had this bug
  because `overlay.py` positions from raw landmark coordinates, not the
  normalized skeleton — 3b used the wrong data source for an AR-positioning
  task. Fix: `frame_bytes_to_pose()` (renamed from `frame_bytes_to_joints`)
  now sends raw landmarks (`[x,y,z,visibility]`, image-normalized 0..1)
  alongside the existing normalized joints; `viewer.js` now maps the raw
  shoulder/hip landmark midpoint from image space into the 3D scene
  (`imageToWorld()`) for position, and scales the box from the raw
  torso height, instead of reading the normalized skeleton at all.
- Verified: `pytest tests/` passes (10/10, `test_tryon.py` updated for the
  new `{landmarks, joints}` payload shape). Re-ran the live-server round-trip
  check (real `websockets` client against a running `uvicorn` instance) —
  confirms 33 raw landmarks come back per frame. Simulated the new
  `imageToWorld()` math in isolation (Node) with three different on-screen
  positions (centered / shifted left+up / shifted right+down) — output x/y
  now clearly differs per position, unlike the old joints-based approach
  which was proven invariant to exactly that.
  **Not verified by me:** actual live-browser behavior (no GUI here) — needs
  the user to re-run the demo and confirm the box now visibly follows them
  around the frame, and save a fresh screenshot before 3b is re-checked off.
  **User-verified:** re-ran the demo, saved a new
  `docs/phase-logs/phase3b_screenshot.png` — garment box now sits correctly
  over the torso (not screen-center), status reads "tracking", webcam feed
  visible as background. 3b and evidence checked off below.
- Open/blocked: None. Phase 3 exit criteria all checked off — ready for
  review before starting Phase 4 (Fabric Classification ML).

### 2026-08-06 — Phase 3 (Stage 3b)
- Did: Built `backend/api/tryon.py` — `WebSocket /ws/tryon` receives one
  base64-JPEG frame per message, decodes it, runs the existing
  `get_landmarks` → `get_3d_skeleton` pipeline (Modules 2/3, unchanged), and
  replies with `{"joints": [[x,y,z], ...]}`. Registered in
  `backend/api/__init__.py`. Built `frontend/index.html` +
  `frontend/src/ar/viewer.js` — plain JS + Three.js via CDN import map (no
  bundler/npm), captures webcam frames with `getUserMedia`, streams them to
  `/ws/tryon`, and on each reply repositions a `GLTFLoader`-loaded garment
  between the shoulder/hip joints (simple follow, no skinning — see README
  "No cloth physics").
  **New dependency (flagged):** `websockets==15.0.1`, added to
  `requirements.txt`. Needed because uvicorn requires a websocket
  implementation installed to actually serve `ws://` upgrades (Starlette's
  in-process `TestClient` doesn't need it, but a real browser connection
  does) — free/open-source, no paid service, consistent with project
  constraints.
  **Garment asset (flagged, same pattern as 3a):** no network fetch of a
  public glTF model — hand-built a minimal valid GLB
  (`frontend/assets/garments/shirt_placeholder.glb`, a torso-proportioned
  box) using only stdlib `struct`/`json`. Placeholder shape, not a
  realistic garment; documented in README and `phase3-plan.md`.
- Verified: `pytest tests/` passes (10/10, incl. 2 new tests on
  `frame_bytes_to_joints` — 33 joints for the known sample fixture, empty
  list for undecodable bytes). Booted the real app with
  `uvicorn backend.main:app` and drove `/ws/tryon` with a real WebSocket
  client (`websockets` lib) sending the sample fixture — got back 33 joints,
  confirming the route actually serves over a real socket, not just via
  ASGI-internal testing. Hand-verified the GLB's binary structure (header,
  chunk types, accessor counts) by parsing it back.
  **Not verified by me:** this environment has no browser/GUI/webcam, so the
  actual exit criterion — glTF garment visibly following body pose live in a
  browser — is untested. Someone needs to run the backend
  (`uvicorn backend.main:app`) and serve `frontend/` with a local static
  server (e.g. `python -m http.server` from inside `frontend/`, *not* opening
  `index.html` directly via `file://` — Chrome blocks the GLB's relative
  `fetch()` under the `file://` origin), open it, allow the webcam, and
  confirm the garment box moves with body pose. Save a screenshot/clip as
  evidence before the 3b checkbox below gets checked off.
  **User-verified:** ran the backend + a local static server, opened it in a
  browser, allowed the webcam, saved `docs/phase-logs/phase3b_screenshot.png`
  — status text reads "tracking" (live person detection round-tripped
  through `/ws/tryon`) and the glTF garment box renders in-scene. 3b and the
  "evidence saved" exit criteria checked off below.
- Open/blocked: None. Phase 3 exit criteria are all checked off — ready for
  review before starting Phase 4 (Fabric Classification ML).

### 2026-08-06 — Phase 3 (Stage 3a)
- Did: Built `backend/tryon/overlay.py` — `warp_garment()` does a 3-point
  affine warp (`cv2.getAffineTransform`/`warpAffine`) of a BGRA garment PNG
  onto the shoulder/hip-mid landmarks, alpha-composited onto the frame.
  Returns the frame unchanged if torso landmarks are missing or below a
  visibility threshold. Reused `LEFT_SHOULDER`/`RIGHT_SHOULDER`/`LEFT_HIP`/
  `RIGHT_HIP` constants from `reconstruction_3d/skeleton.py` rather than
  redefining them. Built `backend/tryon/webcam_demo.py`, a manual script
  (`python -m backend.tryon.webcam_demo`) for live-camera verification.
  **Plan deviation (flagged):** generated the demo garment
  (`tests/fixtures/garment_shirt.png`, a flat-color T-shirt silhouette with
  known anchor points) programmatically with `cv2.fillPoly` instead of
  sourcing a downloaded photo asset — no network dependency, no license risk,
  no new library. It's a placeholder silhouette, not a realistic garment
  texture; call this out in the report. `docs/phase-logs/phase3-plan.md`
  updated to record this.
- Verified: `pytest tests/` passes (8/8, incl. 3 new tests — garment warps
  onto a visible torso and touches the expected torso pixel while leaving
  the far corner untouched; low-visibility and empty-landmark inputs return
  the frame unchanged). Ran the overlay against the existing
  `tests/fixtures/sample_person.jpg` static fixture (same fallback Phase 2
  used) — garment visibly lands on and shears with the torso, saved to
  `docs/phase-logs/phase3a_static_check.png`.
  **User-verified:** ran `webcam_demo.py` on their own machine, confirmed the
  garment visibly tracks the torso on a live feed, saved
  `docs/phase-logs/phase3a_screenshot.png` as report evidence. 3a exit
  criterion checked off below.
- Open/blocked: Stage 3b (Three.js + WebSocket + glTF) not started yet — per
  `03_PHASES.md`, it waits until 3a is confirmed working (now done). 3b still
  needs a free glTF/GLB garment asset (see open item in
  `docs/phase-logs/phase3-plan.md`).

### 2026-08-06 — Phase 2
- Did: Built `backend/reconstruction_3d/skeleton.py` — `get_3d_skeleton()`
  normalizes the 33 raw landmarks to a hip-centered, torso-length-scaled 3D
  skeleton (no rotation normalization; flagged as a deliberate simplification
  since the exit criteria only require scale/origin consistency). Hardcoded
  the standard MediaPipe 33-point `POSE_CONNECTIONS` topology since the
  legacy `mp.solutions.pose` module isn't available in mediapipe 1.0.0's
  Tasks API. Built `backend/reconstruction_3d/visualize.py`, a manual script
  that renders the normalized skeleton and saves a screenshot.
  **Architecture change:** Open3D (the tech originally specified in
  `01_ARCHITECTURE.md` for this module) has no installable wheel for this
  machine's Python 3.14, and no alternate Python 3.11/3.12 install exists to
  fall back to (confirmed via `pip install open3d` → no matching
  distribution). Flagged to the user, who approved swapping to matplotlib's
  `mplot3d` instead — free, CPU-only, already resolvable. Updated
  `01_ARCHITECTURE.md`'s tech table to reflect this.
- Verified: `pytest tests/` passes (5/5, incl. 3 new tests for hip-midpoint
  origin, scale/offset invariance under an affine-transformed synthetic
  landmark set, and graceful empty-input handling). Ran
  `python -m backend.reconstruction_3d.visualize` against the existing
  `tests/fixtures/sample_person.jpg` fixture — produced a recognizable
  humanoid stick figure (head, shoulder span, torso, splayed legs), saved to
  `docs/phase-logs/phase2_screenshot.png`. Added a "Known Limitations"
  section to `README.md` documenting that MediaPipe's z is a relative,
  single-camera estimate, not true depth.
- Open/blocked: None. Ready for Phase 3 (AR Virtual Try-On) once reviewed.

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

