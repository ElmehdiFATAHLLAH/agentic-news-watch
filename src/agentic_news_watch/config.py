from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Configuration de l'application chargée depuis l'environnement."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    execution_mode: Literal["mock", "real"] = "mock"
    search_provider: Literal["tavily", "rss"] = "tavily"
    allowed_article_domains: set[str] = Field(default_factory=set)
    summary_prompt_version: Literal["v1", "v2"] = "v1"

    llm_model_a: str | None = None
    llm_model_b: str | None = None
    llm_requests_per_minute: int = Field(default=5, ge=0)

    google_api_key: SecretStr | None = None
    tavily_api_key: SecretStr | None = None
    langsmith_api_key: SecretStr | None = None
    api_access_key: SecretStr | None = None

    langsmith_tracing: bool = False
    langsmith_project: str = "agentic-news-watch"
    langsmith_endpoint: str = "https://api.smith.langchain.com"

    mocks_dir: Path = Path("data/mocks")

    min_relevant_articles: int = Field(default=3, ge=1)
    max_reformulations: int = Field(default=2, ge=0, le=2)
    max_article_characters: int = Field(default=12_000, ge=1_000)


@lru_cache
def get_settings() -> Settings:
    """Retourne une instance mise en cache de la configuration."""
    return Settings()
