from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):

    app_name: str = "DocuMind"
    app_version: str = "0.2.0"
    app_env: str = "development"

    max_file_size_mb: int = 20
    max_pdf_pages: int = 200

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8"
    )


settings = Settings()