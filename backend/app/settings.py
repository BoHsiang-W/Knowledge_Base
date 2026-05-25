from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    openai_api_key: str | None = Field(default=None, alias="OPENAI_API_KEY")
    embedding_model: str = Field(default="text-embedding-3-large", alias="EMBEDDING_MODEL")
    embedding_dim: int = Field(default=3072, alias="EMBEDDING_DIM")

    anthropic_api_key: str | None = Field(default=None, alias="ANTHROPIC_API_KEY")
    claude_model: str = Field(default="claude-3-5-sonnet-20241022", alias="CLAUDE_MODEL")

    qdrant_url: str = Field(default="http://qdrant:6333", alias="QDRANT_URL")
    qdrant_api_key: str | None = Field(default=None, alias="QDRANT_API_KEY")

    kb_root_path: str = Field(default=".", alias="KB_ROOT_PATH")
    pdf_inbox_path: str = Field(default="pdfs/inbox", alias="PDF_INBOX_PATH")

    max_upload_mb: int = Field(default=50, alias="MAX_UPLOAD_MB")
    allowed_mime_types: str = Field(default="application/pdf", alias="ALLOWED_MIME_TYPES")

    ocr_enabled: bool = Field(default=True, alias="OCR_ENABLED")
    ocr_langs: str = Field(default="eng", alias="OCR_LANGS")
    ocr_min_chars_per_page: int = Field(default=80, alias="OCR_MIN_CHARS_PER_PAGE")
    ocr_fallback_page_ratio: float = Field(default=0.4, alias="OCR_FALLBACK_PAGE_RATIO")

    ingestion_queue_backend: str = Field(default="inmemory", alias="INGESTION_QUEUE_BACKEND")

    @property
    def allowed_mime_set(self) -> set[str]:
        return {item.strip().lower() for item in self.allowed_mime_types.split(",") if item.strip()}


settings = Settings()
