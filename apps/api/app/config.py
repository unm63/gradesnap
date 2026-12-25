from pathlib import Path

from dotenv import load_dotenv
from pydantic_settings import BaseSettings, SettingsConfigDict


ROOT = Path(__file__).resolve().parents[3]
load_dotenv(ROOT / ".env", override=True)


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=str(ROOT / ".env"), env_file_encoding="utf-8", extra="ignore")

    app_name: str = "GradeSnap API"
    api_prefix: str = "/api/v1"
    secret_key: str = "dev-change-me-gradesnap"
    access_token_minutes: int = 60
    refresh_token_days: int = 14
    database_url: str = f"sqlite:///{(ROOT / 'data' / 'gradesnap.db').as_posix()}"
    storage_dir: Path = ROOT / "data" / "storage"
    cors_origins: str = "http://localhost:5173,http://127.0.0.1:5173"
    ocr_confidence_threshold: float = 0.85
    pipeline_mode: str = "stub"  # stub | sympy
    openai_api_key: str = ""
    openai_model: str = "gpt-4o-mini"
    openai_base_url: str = "https://api.openai.com/v1"


settings = Settings()
settings.storage_dir.mkdir(parents=True, exist_ok=True)
(ROOT / "data").mkdir(parents=True, exist_ok=True)
