from functools import lru_cache

from pydantic import SecretStr
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Read from environment variables. A missing value stops the app at startup."""

    database_url: SecretStr
    redis_url: str
    qdrant_url: str
    servicenow_url: str
    servicenow_username: str
    servicenow_password: SecretStr


@lru_cache
def get_settings() -> Settings:
    return Settings()
