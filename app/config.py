"""Application configuration loaded from environment variables."""

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Runtime settings for the Smart Factory Platform API."""

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_name: str = "Smart Factory Platform"
    app_version: str = "1.0.0"
    service_name: str = "factory-api"
    fastapi_env: str = "development"
    log_level: str = "INFO"

    database_url: str = "postgresql://factory_user:factory_pass@database:5432/factory_db"

    initial_machine_count: int = 50
    simulation_enabled: bool = True
    simulation_mode: str = "normal"


settings = Settings()
