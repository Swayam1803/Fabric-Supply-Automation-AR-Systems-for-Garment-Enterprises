from fastapi import FastAPI

from backend.api import register_routers
from backend.core.config import settings
from backend.core.logging_config import configure_logging

configure_logging()

app = FastAPI(title=settings.app_name)
register_routers(app)
