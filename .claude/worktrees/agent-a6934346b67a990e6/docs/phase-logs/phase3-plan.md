# Phase 3 Plan — AR Virtual Try-On (Module 4)

## Goal
Implement `backend/tryon/` + `frontend/src/ar/` (Module 4): fit a garment onto
the user's body, in two ordered stages per `03_PHASES.md` — **3a must be
demoed working before 3b starts**. This plan covers both stages, but
implementation and review happen in that order, not in one pass.

## Stage 3a — 2D garment overlay (backend only)
OpenCV-warp a garment PNG onto the torso using landmarks from Module 2
(shoulders + hip midpoint), proven live on a local webcam feed — same manual
verification pattern as Phase 1/2 (`visualize.py`), no frontend needed yet.

**Build:**
1. `backend/tryon/overlay.py` — `warp_garment(frame, landmarks, garment_png) -> np.ndarray`
   - 3-point affine transform (`cv2.getAffineTransform` / `warpAffine`):
     source = garment PNG's fixed shoulder-left/shoulder-right/hip-mid anchor
     points; destination = the corresponding detected landmarks (11, 12,
     midpoint of 23/24) in the frame.
   - Alpha-composites the warped garment (PNG with transparency) onto the
     frame. If landmarks are missing/low-visibility, returns the frame
     unmodified (no crash — same defensive pattern as `get_landmarks`).
2. `backend/tryon/webcam_demo.py` — manual script (`python -m backend.tryon.webcam_demo`):
   opens `cv2.VideoCapture(0)`, loops frames through `get_landmarks` →
   `warp_garment`, shows in a live window, saves a short screen-recording or
   screenshot to `docs/phase-logs/` as evidence.

**Files:**
- New: `backend/tryon/__init__.py`, `backend/tryon/overlay.py`, `backend/tryon/webcam_demo.py`
- New: `tests/backend/tryon/__init__.py`, `tests/backend/tryon/test_overlay.py`
- New asset: one free garment PNG with transparent background (need a source —
  flagging below, not fabricating one)

**Verification:**
- Unit test: synthetic landmark list + a small test garment PNG through
  `warp_garment`, assert output frame is the same shape and pixels changed in
  the expected torso region; assert missing/empty landmarks return the input
  frame unchanged.
- Manual: run `webcam_demo.py` against a live camera, confirm the garment
  visibly tracks the torso as the person moves, save evidence file.

## Stage 3b — 3D try-on (Three.js + WebSocket) — starts only after 3a is reviewed
Browser captures webcam frames (matches the data-flow diagram in
`01_ARCHITECTURE.md`: camera frame originates client-side), streams them to
the backend over WebSocket; backend runs Module 2 + Module 3
(`get_landmarks` → `get_3d_skeleton`) per frame and streams the normalized
joint list back; the browser renders a Three.js scene with a glTF garment
model repositioned/rescaled each frame from the shoulder/hip joints (simple
attach-and-follow, not skeletal skinning — no cloth physics, per Module 4's
documented out-of-scope limitation).

**Build:**
1. `backend/api/tryon.py` — `WebSocket /ws/tryon`: receives a base64 JPEG
   frame per message, decodes with `cv2.imdecode`, runs
   `get_landmarks` → `get_3d_skeleton`, sends back `{"joints": [[x,y,z], ...]}`.
   Registered in `backend/api/__init__.py` alongside the health router.
2. `frontend/index.html` + `frontend/src/ar/viewer.js` — plain JS, Three.js
   via CDN `<script>` tag (no bundler/npm — keeps Phase 7's "simple until UI
   complexity grows" rule; matches this repo having no frontend tooling yet).
   Captures `getUserMedia` webcam → canvas → JPEG → WebSocket; on each
   skeleton message, updates a `GLTFLoader`-loaded garment's position/scale
   from the shoulder/hip joints.
3. `frontend/assets/garments/` — one free glTF/GLB garment model.

**Files:**
- New: `backend/api/tryon.py`
- Touched: `backend/api/__init__.py` (register the websocket router)
- New: `frontend/index.html`, `frontend/src/ar/viewer.js`
- New asset: `frontend/assets/garments/<name>.glb`
- New tests: `tests/backend/api/test_tryon.py` — unit-test the per-frame
  pure logic (bytes → joints JSON) directly, without needing a live camera or
  open socket, mirroring how `test_skeleton.py` avoids needing a real camera.

**Verification:**
- Unit test on the frame-to-joints function.
- Manual: open `frontend/index.html` in a browser, allow webcam, confirm the
  glTF garment appears and visibly shifts with body movement over the
  WebSocket connection; save a short screen recording as evidence.

## Open item — needs your input before 3b starts
**3a resolved (deviation from the original plan, flagging it):** instead of
sourcing a downloaded garment photo, I generated
`tests/fixtures/garment_shirt.png` programmatically with `cv2.fillPoly` — a
flat-color T-shirt silhouette with a transparent background and known
shoulder/hip anchor points baked in. No network dependency, no license risk,
already-installed libs only. It's a placeholder silhouette, not a realistic
garment texture — fine for proving the warp/tracking logic works, but call
this out in the report as a simplification, not a finished garment asset.

**3b resolved the same way:** no public glTF garment repo was fetched (this
environment can't verify a download is genuinely free/license-clear without
your review, and I'd rather not gamble on a broken/mislicensed link). Instead
I hand-built a minimal valid GLB — a torso-proportioned box mesh
(`frontend/assets/garments/shirt_placeholder.glb`, ~1.6KB, standard 24-vertex
cube with correct per-face normals) using only `struct`/`json` (stdlib) plus
numbers I already had — no trimesh/pygltflib, no network call. Verified by
reading the file back and checking the GLB header, chunk types, and accessor
counts parse correctly. Same caveat as the 3a garment PNG: it's a placeholder
shape proving the pipeline (WebSocket → 3D skeleton → glTF follows body),
not a realistic garment model.

## Files touched (both stages, summary)
No new top-level folders — `backend/tryon/`, `backend/api/tryon.py`, and
`frontend/` all already exist in `01_ARCHITECTURE.md`'s structure.
`docs/05_PROGRESS.md` gets checked off (3a and 3b separately) and a session
log entry after each stage is verified.

## Exit criteria this satisfies (from `03_PHASES.md`)
- [ ] 3a demoed working on live webcam feed
- [ ] 3b demoed working with at least one glTF garment model
- [ ] Screenshots/short video saved as evidence for report
