# Phase 9 Plan — Authentication, Roles & Routing (Modules 7 & 8)

Doesn't map onto any of the original 8 phases — `03_PHASES.md`'s Phase 7
exit criteria never named login/auth (explicitly scoped out at the time,
see `05_PROGRESS.md`'s 2026-09-03 Phase 7 entry) and Phase 8 is
testing/benchmarking/docs only. Adding this as a new phase rather than
folding it into either, per user request. No new top-level folder or module
— this extends Module 7 (`backend/db/`) and Module 8 (`frontend/`) in place.

## Scope (confirmed with user before building)

1. Login/Register gate in front of the existing homepage (gallery screen).
2. Role-based access (`user`/`admin`), enforced on the backend, not just hidden in the UI.
3. Minimal admin dashboard: list registered users.
4. Real browser-history routing so Back/Forward move through the app's own
   screens instead of leaving the site — root cause confirmed by reading
   `frontend/src/ui/app.js`: screens are toggled via `.hidden`, and nothing
   in the codebase ever calls `history.pushState`, so the whole app has only
   ever occupied one browser-history entry.
5. Fix a real stale-state bug found while reading `viewer.js`: `startTryOn()`
   opens a new WebSocket + `setInterval` + webcam stream without closing the
   previous ones, so re-selecting a garment today leaks a duplicate
   connection.

**Explicitly not touched:** CatVTON (`backend/tryon/ai_tryon.py`), the 2D
overlay pipeline (`backend/tryon/overlay.py`), pose/sizing/fabric modules.
Auth wraps around the existing try-on flow; it doesn't change it.

## Design decisions

- **DB:** reuse the existing `users` collection in the same MongoDB Atlas
  cluster (Module 7) — add `name`, `role` (default `"user"`), `created_at`
  fields to the existing schema. No new collection, no new database.
- **Password hashing:** unchanged — existing `hash_password`/`verify_password`
  (stdlib `pbkdf2_hmac`) in `backend/db/auth.py` already does this correctly.
- **Token:** unchanged — existing `sign_user_id`/`verify_token` (HMAC,
  `backend/db/auth.py`). Per user decision: no expiry, logout is
  client-side-only (clears `localStorage`) — consistent with
  `01_ARCHITECTURE.md`'s existing "no OAuth complexity" auth line.
- **Role trust:** the client never supplies `role`. `require_admin` (new,
  alongside the existing `require_user` in `backend/api/users.py`) verifies
  the bearer token, then re-fetches the user's `role` from Mongo by the
  token's `user_id` — role is always read fresh from the DB, never decoded
  from the client-held token or request body.
- **Admin creation:** per user decision, seed one admin from new
  `ADMIN_EMAIL`/`ADMIN_PASSWORD` env vars on startup (same pattern as
  existing `SECRET_KEY`/`MONGO_URI`), idempotent (no-op if that email
  already exists). No admin-registration UI, no self-promotion path.
- **Frontend routing:** per user decision, real paths (`/login`, `/register`,
  `/home`, `/tryon`, `/result`, `/admin`) via a small `pushState`/`popstate`
  router (`frontend/src/ui/router.js`, stdlib History API, no new
  dependency), mapped onto the *existing* `showScreen()` pattern — extends
  it rather than replacing it. `/home` = today's `gallery` screen (garment
  selection), `/tryon` = today's `ar` screen (camera + live try-on are
  already one screen, unchanged), `/result` = today's `result` screen. Two
  new screens join them: `login`, `register`, `admin`.
- **Static serving:** `python -m http.server` has no fallback for unknown
  paths, so a hard refresh on `/tryon` would 404. Per user decision, add
  `frontend/serve.py` — a ~15-line stdlib `http.server.SimpleHTTPRequestHandler`
  subclass that serves `index.html` for any path with no matching file. No
  new dependency. Replaces the `python -m http.server` line in the README's
  run instructions.
- **Session persistence:** `localStorage` holds `{token, user_id, role,
  name}` after login. Router reads it on every protected-route entry;
  missing/invalid → redirect to `/login`. This is a convenience layer only —
  the actual protection is `require_user`/`require_admin` rejecting the API
  calls server-side, which the client can't bypass by editing `localStorage`
  (a forged role still fails `require_admin` since that re-checks Mongo).
- **No ODM, no new auth library** — same rationale as Phase 6: raw
  `pymongo` dicts, Pydantic only at the route boundary, HMAC token instead
  of JWT. Nothing here justifies a new dependency.

## Files

**Backend — touched:**
- `backend/db/users.py` — `create_user()` gains `name` and `role="user"`
  params, stamps `created_at`; add `get_user_by_id(db, user_id) -> dict |
  None` (used by `require_admin`); add `ensure_admin_seeded(db, email,
  password)` (idempotent).
- `backend/api/users.py` — `Credentials`/register model gains `name`;
  `register()`/`login()` responses include `role`/`name` (never
  `password_hash`); new `require_admin` dependency; new `GET /admin/users`
  route.
- `backend/main.py` — startup hook calls `ensure_admin_seeded()` with the
  new settings.
- `backend/core/config.py` — add `admin_email: str`, `admin_password: str`
  to `Settings`.
- `.env.example` — add `ADMIN_EMAIL=`/`ADMIN_PASSWORD=` placeholders.

**Backend — new:** none (no new module folder needed).

**Frontend — new:**
- `frontend/serve.py` — SPA-fallback static server.
- `frontend/src/ui/router.js` — path table + `pushState`/`popstate` wiring
  onto the existing `showScreen()`.
- `frontend/src/ui/auth.js` — login/register form handling,
  `localStorage` read/write, route-guard helper.

**Frontend — touched:**
- `frontend/index.html` — add `screen-login`, `screen-register`,
  `screen-admin` sections (same markup pattern as the existing three).
- `frontend/src/ui/app.js` — wire new screens' forms; call the router
  instead of `showScreen()` directly for user-initiated navigation; add a
  logout control.
- `frontend/src/ar/viewer.js` — add `stopTryOn()`, called at the top of
  `startTryOn()` and when the router leaves `/tryon`, closing the previous
  WebSocket/interval/webcam stream.
- `frontend/src/api/client.js` — add `registerUser()`, `loginUser()`,
  `fetchAdminUsers()`, and an `authHeader()` helper attaching the stored
  bearer token.
- `frontend/src/ui/styles.css` — extend the existing theme for the 3 new
  screens (forms, admin table). No new CSS framework.
- `README.md` — update run instructions (`frontend/serve.py` instead of
  `python -m http.server`), document `ADMIN_EMAIL`/`ADMIN_PASSWORD`.

**Tests — touched:**
- `tests/backend/db/test_users.py` — `name`/`role`/`created_at` on create,
  `ensure_admin_seeded` idempotency.
- `tests/backend/api/test_users.py` — register requires `name`, response
  never leaks `password_hash`, `/admin/users` 403 for a normal user's token,
  200 for the seeded admin's token, 401 with no token.

## Verification

- `pytest tests/` passes, including the new/extended cases above.
- Manual browser walkthrough of all 10 flows from the original request
  (fresh visit → login gate; register → DB row with hashed password →
  login; wrong password rejected; duplicate email rejected; non-admin
  blocked from `/admin` even by typing the URL; admin login → dashboard;
  full login → home → garment → tryon → AI try-on → Back → Back → home →
  different garment, confirming no duplicate socket/webcam via DevTools;
  refresh on a protected route stays logged in; logout then back-button
  can't reach a protected screen) — screenshots saved to `docs/phase-logs/`,
  same convention as prior phases.

## Exit criteria (new — added to `03_PHASES.md`)
- [ ] Register → login → homepage works end-to-end against live Atlas, password confirmed hashed
- [ ] Non-admin blocked from `/admin` (backend-enforced, not just hidden), admin can view the user list
- [ ] Browser Back/Forward correctly step through login → home → tryon → result instead of leaving the site
- [ ] Selecting a second garment after going Back does not leak a duplicate WebSocket/webcam stream
