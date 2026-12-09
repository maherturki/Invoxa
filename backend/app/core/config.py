from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_name: str = "INVOXA"
    environment: str = "development"
    max_upload_bytes: int = 25 * 1024 * 1024
    session_ttl_seconds: int = 1800
    temp_root: str = ""


settings = Settings()
