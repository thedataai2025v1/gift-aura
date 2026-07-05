from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    env: str = "dev"
    app_name: str = "GiftAura API"

    database_url: str = "postgresql+asyncpg://giftaura:giftaura@localhost:5432/giftaura"

    jwt_secret_key: str = "change-me-in-.env"
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 15
    refresh_token_expire_days: int = 30

    cors_origins: list[str] = [
        "http://localhost:5173",  # customer app
        "http://localhost:5174",  # admin app
    ]

    razorpay_key_id: str = ""
    razorpay_key_secret: str = ""
    razorpay_webhook_secret: str = ""

    media_backend: str = "local"  # "local" | "s3"
    media_local_dir: str = "media"
    s3_bucket: str = ""
    s3_region: str = ""
    s3_access_key_id: str = ""
    s3_secret_access_key: str = ""

    free_shipping_threshold: float = 999.0


@lru_cache
def get_settings() -> Settings:
    return Settings()
