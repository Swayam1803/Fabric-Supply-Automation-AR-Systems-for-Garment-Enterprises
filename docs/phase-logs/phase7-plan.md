# Phase 7 Plan — Frontend Polish (Module 8)

Phase 6 exit criteria confirmed checked off in `05_PROGRESS.md` (both boxes
`[x]`, verified live against Atlas) — clear to start Phase 7.

## Scope question — needs your call before I build

Phase 7's exit criteria (`03_PHASES.md`) are narrow: **camera → AR try-on →
size result**, working end-to-end in a browser, plus a mobile viewport check.
Module 8's DoD adds "garment gallery" and "loading states" but nothing about
login or measurement history.

**Recommended: skip login/measurement-history UI for this phase.** The DB
module (`/users/register`, `/users/login`, `/users/{id}/measurements`) is
built and tested, but wiring it into the frontend means building a
login/register screen, token storage, and a history view — none of that is
in the exit criteria or Module 8's DoD, and it roughly doubles this phase's
surface area. I'd rather ship the flow the exit criteria actually name and
add auth screens as a follow-up if you want them.

Also skipping: a UI step for `/classify-fabric` (Module 5). Nothing in Phase
7's tasks mentions fabric classification, and `/recommend-size-from-image`
already accepts an optional `fabric_type` — I'll leave that field out of the
form rather than build an upload-and-classify step for it.

If you want login or fabric-classification wired in now instead of later,
say so and I'll fold it into this plan before I start.

## Flow being built

One `index.html`, three screens toggled by plain JS (show/hide divs) — no
router library, no React (three screens doesn't earn a framework; stdlib
DOM is enough, per architecture doc's "keep it simple until Phase 7" note,
which this phase itself is):

1. **Gallery** — `GET /garments` on load (loading spinner while it fetches),
   lists garments (today: the one seeded `shirt_placeholder.glb`), pick one
   to continue.
2. **AR Try-On** — reuses the existing `frontend/src/ar/viewer.js` webcam +
   `/ws/tryon` + Three.js flow as-is, loading the garment picked in step 1
   instead of a hardcoded path. "Continue to sizing" button.
3. **Size Result** — form for `height_cm` (the calibration input
   `/recommend-size-from-image` already requires), captures a frame from the
   still-live webcam, `POST /recommend-size-from-image` (loading state while
   it runs), shows size + confidence + method + estimated measurements.

## Files

**New — `frontend/src/ui/`:**
- `app.js` — screen state machine (`showScreen(name)`), wires button clicks,
  calls into `api/client.js` and `ar/viewer.js`.
- `styles.css` — layout for all 3 screens, responsive via flexbox + a
  max-width container + one mobile breakpoint (`@media (max-width: 480px)`),
  visible loading-spinner state.

**New — `frontend/src/api/`:**
- `client.js` — two thin fetch wrappers: `getGarments()`
  (`GET /garments`), `recommendSizeFromImage(blob, heightCm)`
  (`POST /recommend-size-from-image`, multipart). No auth headers needed
  since login is out of scope this phase.

**Touched:**
- `frontend/index.html` — restructure into 3 screen `<div>`s (gallery / ar /
  result), keep the existing `<video>`/`<canvas>`/importmap for the viewer,
  add `<link>` to `styles.css` and `<script>` for `app.js`, add a
  `<meta name="viewport">` tag (missing today — required for the mobile
  check to mean anything).
- `frontend/src/ar/viewer.js` — refactor top-level auto-run
  (`startWebcam().then(connectSocket)`) into an exported `startTryOn(garmentUrl)`
  so `app.js` can start it on demand when the user reaches screen 2, and so
  the garment GLB path comes from the gallery selection instead of being
  hardcoded to `shirt_placeholder.glb`. Webcam-capture/socket logic
  unchanged otherwise.

## Verification

- No new backend logic in this phase, so no new `pytest` tests — this is UI
  wiring over already-tested endpoints. The one piece of non-trivial new JS
  (the screen state machine) doesn't have a test harness in this project
  (no npm/jest in `01_ARCHITECTURE.md`, and adding one would be a new
  dependency for 3 screens) — flagging that explicitly rather than silently
  skipping it, per workflow rule 5.
- **Manual, this phase's actual exit criterion:** boot
  `uvicorn backend.main:app`, serve `frontend/` with
  `python -m http.server` (not `file://`, same CORS/fetch constraint as
  Phase 3b), and walk the real flow in a browser: gallery loads → pick
  garment → webcam try-on tracks (reusing Phase 3b's already-verified
  behavior) → enter height → get a real size result. Screenshot saved to
  `docs/phase-logs/`.
- **Mobile viewport check:** Chrome DevTools device emulator (e.g. iPhone SE
  or Pixel width), confirm no horizontal scroll/overlap on all 3 screens,
  screenshot saved.
- Both manual steps need a browser/webcam, which this environment doesn't
  have — same as Phase 3's `**Not verified by me**` pattern. I'll build and
  smoke-check what I can headlessly (e.g. confirm `index.html` loads its
  scripts, no console errors reachable via static inspection), but the
  actual walkthrough and screenshots need to come from you before the exit
  criteria below get checked off.

## Exit criteria this satisfies (from `03_PHASES.md`)
- [ ] Full flow (camera -> AR try-on -> size result) works end-to-end in browser
- [ ] Mobile viewport check passes (DevTools emulator minimum)

---

## Addendum — Visual redesign (post-CORS-fix)

The functional flow above now works (fixed a CORS gap in `backend/main.py`
along the way — the frontend and backend run on different ports/origins,
which needs `CORSMiddleware`; logged separately, not part of this
frontend-only addendum). This addendum covers a visual redesign requested on
top of it: the current UI is a bare dark page with plain text/buttons, and
the ask is a real fashion-retail look. **Frontend-only — no backend files,
routes, or response shapes change.**

### Design decisions

- **Plain CSS, not Tailwind.** The app is 3 screens; `frontend/src/ui/
  styles.css` already exists and plain CSS with custom-property design
  tokens covers everything asked for (grid, hover states, animations)
  without adding a new build step or a second styling system to keep
  consistent with. Tailwind would mean a new CDN script dependency for what
  ~150 lines of CSS already does at this scale. `# ponytail:` revisit if the
  UI grows past a handful of screens and hand-written CSS starts repeating
  itself.
- **One new external resource (flagging per workflow rule 6):** a Google
  Fonts `<link>` for a heading/body font pairing. Free, no auth, same class
  of dependency as the Three.js CDN import already in `index.html` — not a
  new *kind* of risk, but it is a new network call, so flagging it
  explicitly rather than adding it silently.
- **No real product photography exists.** The `garment_catalog` schema
  (`backend/db/garments.py`) only has `name` + `model_path`, no image field,
  and sourcing stock photos would raise the same licensing concern already
  avoided in Phases 3–4 (hand-built/programmatic placeholder assets instead
  of downloaded ones). Garment cards will use a **generated placeholder
  thumbnail** — a CSS gradient tile + a small hand-authored inline SVG
  garment icon + the name — styled to look like a real product card, but
  it's not a photo. Calling this out now so it's not mistaken for real
  product imagery in the report.
- **Theme/palette — your call, three presets below** (see question). Each
  pairs one Google Fonts heading/body combo with one color system so
  they're consistent, not mix-and-matched.

### Files touched (all inside `/frontend`, none elsewhere)

- `frontend/index.html` — add the Google Fonts `<link>`, a minimal sticky
  header/nav (brand wordmark + step indicator: Gallery → Try-On → Result),
  swap the plain `#garment-list` div for a product-grid container + skeleton
  loader markup, add a spinner element for the sizing screen's loading
  state. Screen div structure (gallery/ar/result) unchanged.
- `frontend/src/ui/styles.css` — full rewrite: `:root` design tokens (color
  vars, radius, spacing scale), header styling, responsive product grid
  (`repeat(auto-fill, minmax(...))`, collapsing to fewer columns at tablet/
  mobile breakpoints), card hover (scale + shadow), real button styles
  (hover/active states, rounded corners), CSS-only skeleton shimmer +
  spinner keyframe animations, refined spacing on the AR/result screens.
- `frontend/src/ui/app.js` — update `loadGallery()` to render actual product
  cards (thumbnail + name) instead of plain-text buttons, show/hide the
  skeleton grid while `GET /garments` is in flight, show/hide the spinner
  around the `recommendSizeFromImage()` call instead of a plain "estimating…"
  text swap.
- `frontend/src/ar/viewer.js` — **untouched.** `startTryOn`/`captureFrameBlob`
  and the `#status` text element stay as-is; only their CSS presentation
  changes (via `styles.css`), not their logic.

No changes to `frontend/src/api/client.js` (same two endpoints, same request/
response shapes) or any backend file.

### Verification

- I'll attempt to launch the app and capture real before/after screenshots
  myself this time (desktop / tablet / mobile widths) using the project's
  `run` skill, since you asked to see the result directly. If this
  environment turns out not to support a real browser for that (same GUI gap
  noted in earlier phases), I'll say so explicitly and fall back to asking
  you to capture and share them, same as the functional-flow step above —
  either way you'll get a real before/after, not a description of one.
- No backend/API contract changes, so the existing `pytest tests/` (40/40)
  isn't expected to be affected — I'll rerun it anyway as a regression check
  since that's free.
- `docs/05_PROGRESS.md` gets a session-log entry for this addendum once
  screenshots are in hand (this is styling polish within the already-active
  Phase 7, not a new phase — no new exit criteria to check off beyond the
  two already listed above).

---

## Addendum 2 — Real garment shapes (replacing the orange box)

User confirmed the AR garment was reading as a plain box, not clothing —
correct: `shirt_placeholder.glb` (Phase 3) is a single solid-color
rectangular prism, `baseColorFactor` orange, no sleeves, no shirt silhouette
at all. There was also only ever one entry in `garment_catalog`, so the
gallery had nothing to actually choose between.

**Decision (user's call, given two options):** build better placeholder
shapes ourselves now — free, local, zero licensing risk, ships immediately
— and evaluate sourcing higher-fidelity downloaded glTF models as a
separate follow-up later if the visual bar still isn't high enough. Not
doing the download path in this pass.

### What's built
Three hand-built `.glb` garments, each composed of a torso box + two sleeve
boxes (or none, for the tank top) using the same stdlib `struct`/`json`
GLB-building technique as the original placeholder — just 3 boxes unioned
into one mesh instead of 1, with per-garment proportions and a real color
instead of orange:
- **Crew Neck Tee** — navy, torso + 2 sleeves
- **V-Neck Tee** — cream, torso + 2 sleeves, slightly shorter body
- **Tank Top** — olive, narrower torso, no sleeve boxes

Still simplified/low-poly geometry (boxes, not a tailored mesh) — flagged
explicitly as a placeholder step up, not photoreal, same documented-limitation
pattern as Phase 3's original asset. No cloth physics, no draping — same
known limitation as before, just now shaped and colored like a shirt instead
of a solid block.

### Files
- `frontend/assets/garments/` — 3 new `.glb` files (`crew_neck_tee.glb`,
  `vneck_tee.glb`, `tank_top.glb`), generated via a one-off local script (not
  committed — matches how the original placeholder was made, only the
  binary artifact is a real project asset). Old `shirt_placeholder.glb` left
  in place on disk (not deleted) but dropped from the seed list below.
- `backend/db/garments.py` — `_SEED_GARMENTS` extended to the 3 entries
  above. `seed_garment_catalog()` changed from "insert all, but only if the
  collection is currently empty" to an idempotent per-item upsert (match on
  `name`) — **root-cause fix**: the old "only if empty" check means your
  already-seeded Atlas cluster would silently ignore any new seed entries
  forever, not just this once. Per-item upsert means future catalog changes
  actually reach a live cluster instead of needing a manual DB edit.
- No frontend JS changes — `app.js`'s gallery loop and `viewer.js`'s
  `startTryOn(garmentModelPath)` already work per-garment dynamically; they
  render however many cards the catalog returns.

### Verification
- `pytest tests/` — existing `tests/backend/db/test_garments.py` gets
  updated for the new upsert behavior (idempotency: seeding twice still
  yields exactly 3 documents, and re-seeding after a manual catalog edit
  doesn't clobber it — matches existing test style, real fake-collection,
  not mocked).
- I'll verify the 3 new `.glb` files parse as valid glTF (same manual
  binary-structure check used in Phase 3) and that the gallery renders 3
  real cards against your live Atlas cluster, same way I self-verified the
  CORS fix.
- Actually seeing a shape on your body in AR still needs your webcam — I'll
  flag once the gallery/catalog side is done and ask you to re-run the
  walkthrough.

## 2026-10-08 addendum — 10 more garment photos

User manually saved 10 H&M product photos (flat-lay, white background) to
`ml/raw_garments/` after I declined to automate scraping Myntra/Amazon
(copyright + ToS). User reviewed and confirmed including all 10, including 4
with licensed band/artist graphics (Ramones, Iron Maiden x2, Nas) — flagged
as a stronger trademark case than Phase 7's earlier rejections, user chose
to proceed anyway (non-commercial academic demo).

Plan: same pipeline as the existing 3 garments —
1. GrabCut background removal on each (`ml/raw_garments/*.png` → transparent
   PNG), cropping the small H&M neck-tag logo out in the same pass.
2. Downscale to 900px max dimension.
3. Compute shoulder/shoulder/hip anchors from each alpha silhouette bounding
   box (same formula as the existing 3).
4. Save processed PNGs to `backend/tryon/assets/`, add entries to
   `_SEED_GARMENTS` in `backend/db/garments.py` (upsert/prune seeding
   already handles new entries with no extra code).

Verify: visually inspect each alpha cutout before committing anchors;
`pytest tests/` for the existing garment-count-assuming tests (same class of
update as the Black Tee addition); confirm `GET /garments` returns 13
entries once seeded against Atlas, if network access allows this session.

**Done, with a real bug found and fixed along the way (not assumed
working):** first cutout pass (plain rect-init GrabCut, same as the
existing 3 garments) left the photos' soft drop-shadow attached to the
garment as part of the same connected blob — confirmed visually by
compositing each cutout onto a solid green background, the standard way to
actually see alpha-channel correctness instead of eyeballing a PNG preview
(which renders transparent pixels as whatever the viewer's backdrop is,
and these source photos have a white backdrop too, so a broken cutout can
look identical to a correct one at a glance). Root-caused: a thin rect
margin doesn't give GrabCut's background color model enough shadow-toned
samples to learn the shadow is background. Fixed by seeding GrabCut with
an explicit mask (a wide definite-background border ring + a generous
central probable-foreground region) instead of a bare rect. That surfaced
a second, worse defect on the varsity rugby polo: its white collar and
white embroidered crest/number — close in color to the white background —
got carved out as transparent holes. Fixed by solid-filling any enclosed
hole inside the largest external contour after segmentation (fabric can't
have a hole in the middle of it; the open V-neck notch is unaffected since
it's part of the outer contour, not an interior hole). Re-verified all 10
on the green-background composite after both fixes — clean silhouettes,
no shadow, no holes, collars/graphics intact.
Updated `tests/backend/db/test_garments.py` and
`tests/backend/api/test_users.py` (both had the old garment count/name set
hardcoded, same class of change as the earlier Black Tee addition) to
derive from `_SEED_GARMENTS` instead of a hardcoded count, so the next
addition doesn't need the same two-file edit. `pytest tests/` passes
119/119.
**Not verified by me:** this sandbox has no network access
(`cluster0.mongodb.net` unreachable, same limitation noted elsewhere in
this file) — `GET /garments` returning all 13 against the live Atlas
cluster needs a human run, same as every other live-Atlas check in this
project's history. Raw source photos kept out of git
(`ml/raw_garments/` added to `.gitignore`) — only the processed,
background-removed PNGs are committed.
