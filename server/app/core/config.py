from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

ENV_FILE = Path(__file__).resolve().parents[3] / ".env"


# Each field is filled from the env variable with the same name (database_url <- DATABASE_URL),
# read from the real environment first, then from the root .env file.
class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=ENV_FILE, extra="ignore")

    database_url: str
    auth_secret_key: str


settings = Settings()
