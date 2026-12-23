import pytest
from pydantic import ValidationError

from agentic_news_watch.config import Settings


def test_settings_default_values(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.delenv("EXECUTION_MODE", raising=False)
    monkeypatch.delenv("SEARCH_PROVIDER", raising=False)
    monkeypatch.delenv("SUMMARY_PROMPT_VERSION", raising=False)

    settings = Settings(_env_file=None)

    assert settings.execution_mode == "mock"
    assert settings.search_provider == "tavily"
    assert settings.summary_prompt_version == "v1"
    assert settings.min_relevant_articles == 3
    assert settings.max_reformulations == 2
    assert settings.max_article_characters == 12_000


def test_settings_read_environment_variables(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("EXECUTION_MODE", "real")
    monkeypatch.setenv("SEARCH_PROVIDER", "rss")
    monkeypatch.setenv("SUMMARY_PROMPT_VERSION", "v2")
    monkeypatch.setenv("MAX_ARTICLE_CHARACTERS", "15000")

    settings = Settings(_env_file=None)

    assert settings.execution_mode == "real"
    assert settings.search_provider == "rss"
    assert settings.summary_prompt_version == "v2"
    assert settings.max_article_characters == 15_000


def test_settings_reject_invalid_execution_mode(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("EXECUTION_MODE", "invalid")

    with pytest.raises(ValidationError):
        Settings(_env_file=None)


def test_settings_reject_too_many_reformulations(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("MAX_REFORMULATIONS", "3")

    with pytest.raises(ValidationError):
        Settings(_env_file=None)


def test_settings_mask_secrets(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("GOOGLE_API_KEY", "secret-test-key")

    settings = Settings(_env_file=None)

    assert settings.google_api_key is not None
    assert str(settings.google_api_key) == "**********"
    assert settings.google_api_key.get_secret_value() == "secret-test-key"
