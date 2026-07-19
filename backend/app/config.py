from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    database_url: str = (
        "postgresql+psycopg://postgres:1111@localhost:5432/exhibition_practice"
    )
    secret_key: str = "replace-with-a-long-random-string"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 60
    cache_ttl_seconds: int = 60
    admin_username: str = "admin"
    admin_password: str = "admin"


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
