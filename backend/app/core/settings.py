from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    use_dummy_weather: bool = True
    openweather_api_key: str | None = None
    frontend_origin: str = "http://localhost:5173"
    app_env: str = "dev"


@lru_cache
def get_settings() -> Settings:
    return Settings()
