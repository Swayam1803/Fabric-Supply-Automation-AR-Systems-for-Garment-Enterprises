from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    app_name: str = "fabric-ar-fitting-backend"
    log_level: str = "INFO"

    class Config:
        env_file = ".env"


settings = Settings()
