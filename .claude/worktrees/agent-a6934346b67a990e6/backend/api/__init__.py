from fastapi import FastAPI

from backend.api.fabric import router as fabric_router
from backend.api.health import router as health_router
from backend.api.sizing import router as sizing_router
from backend.api.tryon import router as tryon_router
from backend.api.users import router as users_router


def register_routers(app: FastAPI) -> None:
    app.include_router(health_router)
    app.include_router(tryon_router)
    app.include_router(fabric_router)
    app.include_router(sizing_router)
    app.include_router(users_router)
