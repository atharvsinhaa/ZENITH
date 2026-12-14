from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Read from environment variables or backend/.env."""

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str = "sqlite:///./zenith.db"
    jwt_secret: str = "change-me-in-production"
    jwt_expiry_days: int = 30

    gemini_api_key: str | None = None
    gemini_model: str = "gemini-3.5-flash"

    # OpenStreetMap services: their usage policies require an identifying User-Agent
    osm_user_agent: str = "ZENITH-mental-wellbeing-app/1.0 (github.com/atharvsinhaa/ZENITH)"
    overpass_url: str = "https://overpass-api.de/api/interpreter"
    nominatim_url: str = "https://nominatim.openstreetmap.org/search"

    cors_origins: str = "http://localhost:5173"
    chat_history_turns: int = 12


@lru_cache
def get_settings() -> Settings:
    return Settings()
