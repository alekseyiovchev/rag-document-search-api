from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "RAG Document Search API"

    postgres_db: str
    postgres_user: str
    postgres_password: str
    postgres_host: str = "localhost"
    postgres_port: int = 5433

    qdrant_url: str = "http://localhost:6333"
    qdrant_collection: str = "document_chunks"

    llm_base_url: str
    llm_api_key: str = "lm-studio"
    llm_model: str
    embedding_model: str

    upload_dir: str = "uploads"

    chunk_size: int = 700
    chunk_overlap: int = 120
    retrieval_limit: int = 5
    score_threshold: float = 0.60

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
    )

    @property
    def database_url(self) -> str:
        return (
            f"postgresql+psycopg://"
            f"{self.postgres_user}:{self.postgres_password}"
            f"@{self.postgres_host}:{self.postgres_port}"
            f"/{self.postgres_db}"
        )


@lru_cache
def get_settings() -> Settings:
    return Settings()