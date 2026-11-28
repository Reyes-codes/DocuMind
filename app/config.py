
from pydantic import Field, SecretStr, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):

    app_name: str = "DocuMind"
    app_version: str = "0.7.0"
    app_env: str = "development"

    max_file_size_mb: int = 20
    max_pdf_pages: int = 200

    tokenizer_model: str = "intfloat/multilingual-e5-small"
    chunk_size: int = Field(default=300, gt=0, le=500)
    chunk_overlap: int = Field(default=50, ge=0)

    vector_store_path: str = "data/chroma"
    vector_collection_name: str = "documind_chunks"

    gemini_api_key: SecretStr | None = None
    gemini_model: str = "gemini-3.6-flash"

    @model_validator(mode="after")
    def validate_chunk_settings(self):

        if self.chunk_overlap >= self.chunk_size:
            raise ValueError(
                "El overlap debe ser menor al tamaño del chunk."
            )

        return self

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8"
    )


settings = Settings()


