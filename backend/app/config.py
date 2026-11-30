from functools import lru_cache
from typing import List
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    APP_NAME: str = "Skip-Conditioned Adaptive Diversity Control Platform"
    DATABASE_URL: str = "sqlite:///./adaptive_recsys.db"

    JWT_SECRET_KEY: str = "dev-only-change-in-production-min-32-bytes-key"
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 1440

    CORS_ORIGINS: str = "http://localhost:5173,http://localhost:3000"

    # Research defaults matching sadproject.ipynb
    DEFAULT_CONTROLLER: str = "multiplicative"  # "multiplicative" or "additive"
    FIXED_GAMMA: float = 0.4
    WINDOW_SIZE: int = 5
    CANDIDATE_POOL_SIZE: int = 500
    TOP_K_RECOMMENDATIONS: int = 5
    SKIP_WATCH_RATIO_THRESHOLD: float = 0.30
    ALGORITHM_VERSION: str = "kwai26-adaptive-v1.0"

    # Optional external storage credentials
    CLOUDINARY_CLOUD_NAME: str = ""
    CLOUDINARY_API_KEY: str = ""
    CLOUDINARY_API_SECRET: str = ""

    @property
    def cors_origin_list(self) -> List[str]:
        return [origin.strip() for origin in self.CORS_ORIGINS.split(",") if origin.strip()]


@lru_cache()
def get_settings() -> Settings:
    return Settings()
