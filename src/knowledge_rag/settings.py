from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """App configuration, read from environment variables or a local .env file."""

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    # e.g. postgresql+asyncpg://user:password@localhost:5432/dbname
    database_url: str

    # Optional: raises GitHub rate limits and allows private repos. Never log it.
    github_token: str | None = None
