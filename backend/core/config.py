from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    app_name: str = "fabric-ar-fitting-backend"
    log_level: str = "INFO"
    mongo_uri: str = "mongodb://localhost:27017"
    mongo_db_name: str = "fabric_ar_fitting"
    secret_key: str = "dev-secret-change-me"
    admin_email: str = ""
    admin_password: str = ""

    class Config:
        env_file = ".env"


settings = Settings()
