from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    DATABASE_URL: str = "postgresql+asyncpg://postgres:postgres@localhost:5432/url_shortener"
    BASE_URL: str = "http://localhost:8000"
    SHORT_CODE_LENGTH: int = 7
    DB_POOL_SIZE: int = 20
    DB_MAX_OVERFLOW: int = 50

    REDIS_URL: str = "redis://localhost:6379"
    REDIS_DB: int = 0
    REDIS_SHORT_TTL: int = 3600

    class Config:
        env_file = ".env"


@lru_cache()
def get_settings() -> Settings:
    return Settings()
