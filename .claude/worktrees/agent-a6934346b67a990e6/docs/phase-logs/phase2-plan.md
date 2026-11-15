# Phase 2 Plan — 3D Pose Reconstruction (Module 3)

## Goal
Implement `backend/reconstruction_3d/` (Module 3): turn the 33 raw MediaPipe
landmarks from Module 2 into a normalized, body-centered 3D skeleton, prove it
visually with Open3D, and document the z-axis limitation honestly.

## What I'll build
1. **Normalization** — `get_3d_skeleton(landmarks) -> Skeleton3D`
   - Origin: midpoint of hip landmarks (23, 24) → recentered to (0,0,0).
   - Scale: divide all coords by the torso length (distance from hip-midpoint
     to shoulder-midpoint, landmarks 11/12), so skeleton scale is consistent
     regardless of how far the person stands from the camera.
   - Rotation is **not** normalized (no Procrustes alignment) — exit criteria
     only asks for consistent scale/origin, not pose-invariant orientation.
     Flagging this as a known simplification, not a gap to silently fix later.
   - `Skeleton3D` dataclass holds the 33 normalized `(x, y, z)` joints plus the
     standard MediaPipe pose connection list (needed for line-drawing in both
     the Open3D script and, later, the frontend viewer).

2. **3D visualization script** — loads `tests/fixtures/sample_person.jpg`,
   runs `get_landmarks` → `get_3d_skeleton`, plots the joints/connections with
   matplotlib's `mplot3d`, and saves a screenshot as evidence for the report.
   **Swapped from Open3D**: Open3D has no installable wheel for this
   machine's Python 3.14 (confirmed via `pip install open3d` — no matching
   distribution — and no alternate Python 3.11/3.12 install is available to
   fall back to). matplotlib is already resolvable, free, CPU-only. Flagged
   to and approved by the user; `01_ARCHITECTURE.md` updated to reflect this.

3. **Limitation note** — a short "Known Limitations" section in `README.md`
   stating plainly that MediaPipe's z is a relative, camera-frame estimate,
   not true depth (no stereo/ToF hardware), so absolute real-world depth is
   not achievable with this setup.

## Files
**New:**
- `backend/reconstruction_3d/__init__.py`
- `backend/reconstruction_3d/skeleton.py` — `Skeleton3D`, `get_3d_skeleton()`, pose connections constant
- `backend/reconstruction_3d/visualize.py` — standalone script, run manually (`python -m backend.reconstruction_3d.visualize`), saves screenshot to `docs/phase-logs/phase2_screenshot.png` (matplotlib `mplot3d`, not Open3D — see swap note above)
- `tests/backend/reconstruction_3d/__init__.py`
- `tests/backend/reconstruction_3d/test_skeleton.py`

**Touched:**
- `requirements.txt` — add `matplotlib` (pinned version), per the swap above.
- `README.md` — add "Known Limitations" section (z-depth caveat).
- `docs/05_PROGRESS.md` — checked off + session log entry, after verification.

No new top-level folders; everything fits the existing structure in
`01_ARCHITECTURE.md`.

## Verification
- **Unit test** (`pytest`): feed a synthetic 33-point landmark list through
  `get_3d_skeleton` twice — once as-is, once uniformly scaled/translated —
  and assert both produce (near-)identical normalized output, and that the
  hip-midpoint lands at the origin. This directly checks the "consistent
  scale/origin" exit criterion without needing a real camera.
- **Manual/visual**: run `visualize.py` against the existing sample fixture,
  confirm a recognizable stick figure renders in the Open3D window, save the
  screenshot to `docs/phase-logs/phase2_screenshot.png` as report evidence.
- `pytest tests/` still green (existing Phase 1 tests + new ones).

## Exit criteria this satisfies (from `03_PHASES.md`)
- [ ] 3D skeleton visibly recognizable in Open3D viewer, screenshot saved
- [ ] z-estimate limitation documented
