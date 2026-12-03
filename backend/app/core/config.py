"""Application configuration via pydantic-settings."""

from __future__ import annotations

from pathlib import Path
from typing import Literal

from pydantic_settings import BaseSettings, SettingsConfigDict

REPO_ROOT = Path(__file__).resolve().parents[3]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_name: str = "Industry Agent Studio API"
    app_version: str = "0.1.0"
    database_url: str = f"sqlite:///{REPO_ROOT / 'data' / 'atlas.db'}"
    knowledge_dir: Path = REPO_ROOT / "knowledge"
    auth_mode: Literal["local", "oidc"] = "local"
    llm_provider: Literal["none", "ollama", "openai", "anthropic", "gemini"] = "none"
    ollama_base_url: str = "http://localhost:11434"
    ollama_model: str = "qwen2.5:7b-instruct"
    cors_origins: str = "http://localhost:5173,http://127.0.0.1:5173"

    @property
    def cors_origin_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]


settings = Settings()
