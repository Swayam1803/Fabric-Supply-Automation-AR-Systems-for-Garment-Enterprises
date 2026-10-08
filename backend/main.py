from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from backend.api import register_routers
from backend.core.config import settings
from backend.core.logging_config import configure_logging
from backend.db.client import get_database
from backend.db.users import ensure_admin_seeded

configure_logging()

app = FastAPI(title=settings.app_name)


@app.on_event("startup")
def _seed_admin() -> None:
    ensure_admin_seeded(get_database(), settings.admin_email, settings.admin_password)


# frontend/ is served from its own origin (e.g. localhost:5500) via a separate
# static server, so browser fetches to this API (localhost:8000) are
# cross-origin. No cookies/credentials are used (bearer tokens are attached
# manually in JS), so a wildcard origin carries no credential-leak risk here.
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])
register_routers(app)

# Real garment photos (backend/tryon/assets/) so the gallery can show actual
# thumbnails instead of a placeholder icon -- same images used server-side
# by the overlay/AI try-on pipelines, just also exposed for the frontend to fetch.
app.mount("/tryon-assets", StaticFiles(directory=Path(__file__).resolve().parent / "tryon" / "assets"), name="tryon-assets")
