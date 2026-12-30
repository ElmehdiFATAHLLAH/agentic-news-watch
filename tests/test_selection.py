from pathlib import Path

import pytest

from agentic_news_watch.config import Settings
from agentic_news_watch.tools.article_reader import ArticleReadError
from agentic_news_watch.tools.mock_search import MockSearchError
from agentic_news_watch.tools.selection import creer_lecteur, creer_recherche


def config(**valeurs: object) -> Settings:
    return Settings(_env_file=None, **{"execution_mode": "mock", **valeurs})


def test_mock_search_matches_subject() -> None:
    rechercher = creer_recherche(config())

    assert len(rechercher("ia generative en BANQUE")) == 3
    assert rechercher("sujet inconnu") == []


def test_invalid_mock_file_is_reported(tmp_path: Path) -> None:
    dossier = tmp_path / "search_results"
    dossier.mkdir()
    (dossier / "casse.json").write_text("{", encoding="utf-8")

    with pytest.raises(MockSearchError):
        creer_recherche(config(mocks_dir=tmp_path))("sujet")


def test_mock_reader_finds_article() -> None:
    lire = creer_lecteur(config())

    assert "parc solaire" in lire("https://example.com/parc-solaire")
    with pytest.raises(ArticleReadError):
        lire("https://example.com/absent")


def test_real_search_requires_key() -> None:
    with pytest.raises(ValueError, match="TAVILY_API_KEY"):
        creer_recherche(config(execution_mode="real", tavily_api_key=None))


def test_rss_is_refused() -> None:
    with pytest.raises(ValueError, match="RSS"):
        creer_recherche(config(execution_mode="real", search_provider="rss"))


@pytest.mark.parametrize(
    "url",
    [
        "http://example.com/a",
        "https://[invalide",
        "https://localhost/a",
        "https://169.254.169.254/a",
        "https://[::1]/a",
    ],
)
def test_real_reader_refuses_bad_url(url: str) -> None:
    with pytest.raises(ArticleReadError):
        creer_lecteur(config(execution_mode="real"))(url)


def test_real_reader_respects_allowed_domains() -> None:
    lire = creer_lecteur(
        config(execution_mode="real", allowed_article_domains={"example.com"})
    )

    with pytest.raises(ArticleReadError, match="autorisée"):
        lire("https://autre.com/a")
