"""Application configuration loaded from environment."""

from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    env: str = "dev"
    database_url: str = "sqlite:///./gametimevault.db"
    redis_url: str = "redis://localhost:6379/0"

    jwt_secret: str = "change-me-in-production"
    jwt_algorithm: str = "HS256"
    jwt_expire_minutes: int = 1440

    # Marketplace creds (all optional — adapters stub out when missing)
    ebay_app_id: str = ""
    ebay_cert_id: str = ""
    ebay_dev_id: str = ""
    ebay_oauth_token: str = ""
    pwcc_api_key: str = ""
    goldin_api_key: str = ""
    heritage_api_key: str = ""
    alt_api_key: str = ""
    fanatics_collect_api_key: str = ""

    clip_model: str = "ViT-L-14"
    clip_pretrained: str = "laion2b_s32b_b82k"
    ocr_engine: str = "paddle"

    s3_bucket: str = "gametimevault-scans"
    s3_region: str = "us-east-1"

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


@lru_cache
def get_settings() -> Settings:
    return Settings()
