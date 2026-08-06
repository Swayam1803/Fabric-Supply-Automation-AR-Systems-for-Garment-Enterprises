from fastapi import FastAPI

from backend.api.health import router as health_router


def register_routers(app: FastAPI) -> None:
    app.include_router(health_router)
