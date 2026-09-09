# Phase 6 Plan — Database & User Profiles (Module 7)

Phase 5 exit criteria confirmed checked off in `05_PROGRESS.md` (both boxes
`[x]`) — clear to start Phase 6.

## Scope question — needs your call before I build

Module 7's DoD (`02_MODULES.md`) lists **four** collections: `users`,
`measurements_history`, `fitting_sessions`, `garment_catalog`. But Phase 6's
actual tasks/exit criteria (`03_PHASES.md`) only exercise two: create a user,
save a measurement, log out/in, confirm it persists, confirm passwords are
hashed. Nothing in the codebase today produces real `fitting_sessions` or
`garment_catalog` data — `/ws/tryon` (Module 4) doesn't save sessions, and
there's no garment catalog beyond the one hand-built placeholder GLB.

**Recommended:** build all four collections now (it's an explicit spec
requirement, not speculation), but keep the two unused-by-Phase-6 ones
minimal:
- `garment_catalog` — seed with the one existing
  `frontend/assets/garments/shirt_placeholder.glb` entry, `GET /garments` to
  list. Trivial, and unblocks Phase 7's garment gallery early.
- `fitting_sessions` — one `POST /users/{user_id}/fitting-sessions` to log
  `{garment_id, timestamp}`. Manual-save only; auto-logging from every
  `/ws/tryon` frame is real Phase 7 wiring work, not this phase's job.

If you'd rather I stick to exactly what Phase 6's exit criteria require
(`users` + `measurements_history` only) and defer the other two collections
until something actually produces that data, say so and I'll cut them from
this plan.

## Design decisions

- **Driver:** `pymongo` (official driver). Confirmed a clean `cp314` wheel
  exists for this machine (`pip install --dry-run pymongo` →
  `pymongo-4.17.0-cp314-cp314-win_amd64.whl`, no repeat of the Open3D/TFLite
  gap). Using it **synchronously** — no `motor`/async client. This project's
  traffic is single-user/demo scale, and a sync call from inside a FastAPI
  `async def` route blocks the event loop for a few ms per query, which is a
  non-issue at this scale. `# ponytail:` flag: swap to `pymongo`'s native
  `AsyncMongoClient` if this ever needs to serve concurrent users for real.
- **Password hashing — no new dependency.** stdlib `hashlib.pbkdf2_hmac`
  (SHA-256, 260k iterations per Django's current default) + `secrets.
  token_hex` for a random per-user salt. Covers "passwords hashed, never
  plaintext" without adding `passlib`/`bcrypt`.
- **Auth — no session/JWT library.** Matches `01_ARCHITECTURE.md`'s own
  line: "Simple email+hashed password... no need for OAuth complexity."
  `POST /users/login` verifies credentials and returns the user's Mongo
  `_id` as a plain string. The client holds onto that id and passes it in
  the URL for subsequent calls (`/users/{user_id}/measurements`). No bearer
  token, no cookie, no expiry. `# ponytail:` flag: this means anyone who
  learns a user_id can read/write that user's data — acceptable for this
  academic-scope project per the architecture doc's own stated simplicity,
  not acceptable if this were ever exposed publicly. Upgrade path: signed
  session token (e.g. `itsdangerous`, stdlib-adjacent) if that ever matters.
- **No ODM.** Raw `pymongo` dicts in, dicts out — Pydantic models are used
  only for FastAPI request/response validation at the route layer, same
  pattern as every other module here. Adding `beanie`/`mongoengine` would be
  an unrequested abstraction for 4 simple collections.

## Files

**New — connection + data access (`backend/db/`):**
- `__init__.py`
- `client.py` — `get_database()`, lazy `pymongo.MongoClient(settings.
  mongo_uri)` cached at module level (same lazy-init pattern as
  `fabric_ml/classifier.py`'s ONNX session).
- `auth.py` — `hash_password(password) -> str`, `verify_password(password,
  stored) -> bool`. Pure functions, no DB, no FastAPI import.
- `users.py` — `create_user(db, email, password) -> user_id`,
  `verify_login(db, email, password) -> user_id | None`. Raises on
  duplicate email.
- `measurements.py` — `save_measurement(db, user_id, measurement: dict) ->
  id`, `get_measurements(db, user_id) -> list[dict]`.
- `garments.py` — `seed_garment_catalog(db)` (idempotent — no-op if already
  seeded), `list_garments(db) -> list[dict]`.
- `sessions.py` — `save_fitting_session(db, user_id, garment_id) -> id`.

*(`garments.py`/`sessions.py` only built if you confirm the "build all four"
option above.)*

**New — routes:**
- `backend/api/users.py` — `POST /users/register`, `POST /users/login`,
  `POST /users/{user_id}/measurements`, `GET /users/{user_id}/measurements`,
  `GET /garments`, `POST /users/{user_id}/fitting-sessions`.

**Touched:**
- `backend/api/__init__.py` — register the new router.
- `backend/core/config.py` — add `mongo_uri: str` and `mongo_db_name: str =
  "fabric_ar_fitting"` to `Settings`.
- `.env.example` — add `MONGO_URI=` (placeholder, e.g.
  `mongodb+srv://user:pass@cluster.mongodb.net/`) and `MONGO_DB_NAME=`.
- `requirements.txt` — add `pymongo==4.17.0`.

**New tests (`tests/backend/db/`):**
- `test_auth.py` — real unit tests, no DB needed: same password hashes
  differently each time (random salt), `verify_password` accepts the
  correct password and rejects a wrong one.
- `test_users.py`, `test_measurements.py`, (`test_garments.py`,
  `test_sessions.py` if scope confirmed) — exercised against a small
  hand-rolled fake collection (a `dict`-backed stand-in implementing just
  `insert_one`/`find_one`/`find`, defined once in `tests/backend/db/
  conftest.py`) so these run in CI/locally without a live Atlas cluster.
  This is a fake, not `mongomock` — no new test dependency for ~25 lines.

## What needs you, specifically

Phase 6 needs a **MongoDB Atlas free-tier cluster** — I can't create a cloud
account on your behalf. Before the live/manual verification step (see
below), you'll need to:
1. Create a free Atlas cluster at mongodb.com (free tier, no card required
   for the M0 tier).
2. Get its connection string, put it in your local `.env` as `MONGO_URI=...`
   (never committed — already covered by `.gitignore`).

Everything else (code, unit tests against the fake collection) doesn't need
this and I'll build/verify it regardless.

## Verification

- `pytest tests/` passes, including new `test_auth.py` (real hashing
  behavior, not mocked) and the fake-collection-backed repository tests.
- **Manual test (this phase's actual exit criterion, per `03_PHASES.md`):**
  once you've supplied a real `MONGO_URI`, boot `uvicorn backend.main:app`
  and I'll walk through, over real HTTP: register a user → log in → save a
  measurement → confirm it's retrievable → "log out" (discard the id
  client-side) → log back in with the same email/password → fetch
  measurements again → confirm the same data comes back. I'll also read the
  raw `users` document back (via a quick script or `mongosh`) to confirm the
  stored field is a hash, not the plaintext password, and log the evidence
  in `05_PROGRESS.md`.

## Exit criteria this satisfies (from `03_PHASES.md`)
- [ ] Manual test: create user, save measurement, log out/in, data persists
- [ ] Passwords confirmed hashed in DB (not plaintext)
