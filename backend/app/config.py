from functools import lru_cache
from typing import List, ClassVar
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    SEED_DEMO: bool = False
    PRODUCTION: bool = False
    SUPABASE_PROJECT_URL: str = ""
    SUPABASE_POOLER_HOST: str = ""
    SUPABASE_DB_PASSWORD: str = ""
    PRIVATE_SCHEMA: bool = False
    ADMIN_USER_ID: int = 0
    REQUIRE_CONSENT: bool = False
    CDN_RECEIPT: str = ""
    MEDIA_ROOT: str = "media181"
    MEDIA_BASE: str = "http://localhost:8000/media"
    APP_NAME: str = "Skip-Conditioned Adaptive Diversity Control Platform"
    DATABASE_URL: str = "sqlite:///./live181.db"

    JWT_SECRET_KEY: str = "dev-only-change-in-production-min-32-bytes-key"
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 1440

    CORS_ORIGINS: str = "http://localhost:5173,http://localhost:3000"

    DEFAULT_CONTROLLER: ClassVar[str] = "qh"
    WINDOW_SIZE: ClassVar[int] = 5
    SKIP_WATCH_RATIO_THRESHOLD: ClassVar[float] = 0.30
    ALGORITHM_VERSION: ClassVar[str] = "phase18-v1"

    # Optional external storage credentials
    CLOUDINARY_CLOUD_NAME: str = ""
    CLOUDINARY_API_KEY: str = ""
    CLOUDINARY_API_SECRET: str = ""

    @property
    def cors_origin_list(self) -> List[str]:
        return [origin.strip() for origin in self.CORS_ORIGINS.split(",") if origin.strip()]


@lru_cache()
def get_settings() -> Settings:
    from app.supa import configure
    return configure(Settings())
