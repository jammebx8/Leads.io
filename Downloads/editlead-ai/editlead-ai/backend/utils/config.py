"""
Centralized application configuration, loaded from environment variables / .env.
"""
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    youtube_api_key: str = ""
    database_url: str = "sqlite:///./editlead.db"
    env: str = "development"
    cors_origins: str = "http://localhost:3000"

    youtube_max_results_per_search: int = 50
    youtube_max_videos_per_channel: int = 20

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    @property
    def cors_origin_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]


settings = Settings()
