from pydantic import Field, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_name: str = "INVOXA"
    environment: str = "development"
    max_upload_bytes: int = 25 * 1024 * 1024
    session_ttl_seconds: int = 1800
    temp_root: str = ""
    pdf_page_margin_mm: int = Field(default=18, ge=10, le=30)
    pdf_render_timeout_seconds: float = Field(default=30, ge=5, le=120)
    pdf_max_concurrent_jobs: int = Field(default=2, ge=1, le=8)
    verapdf_executable: str = ""
    pdf_verification_timeout_seconds: float = Field(default=60, ge=5, le=300)
    cors_origins: str = "http://localhost:3000,http://127.0.0.1:3000"

    @model_validator(mode="after")
    def validate_environment_config(self) -> "Settings":
        if self.environment.lower() == "production":
            origins = [
                origin.strip()
                for origin in self.cors_origins.split(",")
                if origin.strip()
            ]
            if not origins:
                raise ValueError("CORS_ORIGINS must be set in production.")
            if "*" in origins or any(
                origin.startswith(("http://localhost", "http://127.0.0.1"))
                for origin in origins
            ):
                raise ValueError(
                    "Production CORS_ORIGINS must use explicit HTTPS origins."
                )
        return self


settings = Settings()
