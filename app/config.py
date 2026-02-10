from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    app_name: str = "Flows API"
    debug: bool = False
    # Database
    database_url: str = "sqlite+aiosqlite:///./flows.db"
    # JWT
    secret_key: str = "your-super-secret-key-change-in-production"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 60 * 24 * 7  # 7 gün
    # Upload
    upload_dir: str = "uploads"
    max_upload_size_mb: int = 100
    allowed_video_extensions: list[str] = [".mp4", ".mov", ".webm"]
    allowed_image_extensions: list[str] = [".jpg", ".jpeg", ".png", ".webp"]

    class Config:
        env_file = ".env"
        extra = "ignore"


@lru_cache
def get_settings() -> Settings:
    return Settings()
