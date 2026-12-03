from pathlib import Path

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_domain: str = Field(default="localhost", alias="APP_DOMAIN")
    app_url: str = Field(default="http://localhost", alias="APP_URL")

    database_url: str = Field(
        default="postgresql+psycopg://informes_user:change_me@db:5432/informes_produccion",
        alias="DATABASE_URL",
    )

    secret_key: str = Field(default="change-me", alias="SECRET_KEY")
    jwt_algorithm: str = Field(default="HS256", alias="JWT_ALGORITHM")
    access_token_expire_minutes: int = Field(default=480, alias="ACCESS_TOKEN_EXPIRE_MINUTES")

    admin_username: str = Field(default="admin", alias="ADMIN_USERNAME")
    admin_password: str = Field(default="admin", alias="ADMIN_PASSWORD")
    admin_full_name: str = Field(default="Administrador", alias="ADMIN_FULL_NAME")

    report_prefix: str = Field(default="PRD-PP", alias="REPORT_PREFIX")
    initial_report_year: int = Field(default=2026, alias="INITIAL_REPORT_YEAR")
    initial_report_last_number: int = Field(default=220, alias="INITIAL_REPORT_LAST_NUMBER")

    tz: str = Field(default="America/Guayaquil", alias="TZ")

    frontend_dir: Path | None = None
    documents_dir: str = "/app/documents"
    templates_dir: str = "/app/templates"

    @field_validator("database_url")
    @classmethod
    def use_psycopg(cls, value: str) -> str:
        scheme, separator, rest = value.partition("://")
        if separator and scheme in {"postgres", "postgresql"}:
            return f"postgresql+psycopg://{rest}"
        return value


settings = Settings()
