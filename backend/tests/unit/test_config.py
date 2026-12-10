import pytest
from pydantic import ValidationError

from app.core.config import Settings


def test_production_rejects_wildcard_cors() -> None:
    with pytest.raises(ValidationError):
        Settings(environment="production", cors_origins="*")


def test_production_rejects_localhost_cors() -> None:
    with pytest.raises(ValidationError):
        Settings(
            environment="production",
            cors_origins="http://localhost:3000",
        )


def test_production_accepts_explicit_https_cors() -> None:
    settings = Settings(
        environment="production",
        cors_origins="https://app.example.com",
    )
    assert settings.cors_origins == "https://app.example.com"
