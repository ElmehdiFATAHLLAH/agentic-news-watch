import json
from pathlib import Path

import pytest

from agentic_news_watch.tools.mock_search import (
    MockSearchError,
    rechercher_actualites_mock,
)


def test_mock_search_returns_articles() -> None:
    fichier = Path("data/mocks/search_results/ia-generative-banque.json")

    articles = rechercher_actualites_mock(
        sujet="IA générative en banque",
        fichier=fichier,
    )

    assert len(articles) == 3
    assert articles[0].titre == ("Une banque déploie un assistant IA interne")
    assert articles[0].url == ("https://example.com/banque-assistant-ia")
    assert articles[0].pertinent is False


def test_mock_search_rejects_empty_subject() -> None:
    with pytest.raises(
        ValueError,
        match="Le sujet de recherche ne peut pas être vide",
    ):
        rechercher_actualites_mock(
            sujet="   ",
            fichier=Path("fichier-inutile.json"),
        )


def test_mock_search_rejects_missing_file(
    tmp_path: Path,
) -> None:
    fichier = tmp_path / "absent.json"

    with pytest.raises(
        MockSearchError,
        match="Le fichier mock est introuvable",
    ):
        rechercher_actualites_mock(
            sujet="Cybersécurité",
            fichier=fichier,
        )


def test_mock_search_rejects_invalid_json(
    tmp_path: Path,
) -> None:
    fichier = tmp_path / "invalid.json"
    fichier.write_text("{invalid", encoding="utf-8")

    with pytest.raises(
        MockSearchError,
        match="Impossible de lire le fichier mock",
    ):
        rechercher_actualites_mock(
            sujet="Cybersécurité",
            fichier=fichier,
        )


def test_mock_search_rejects_invalid_article(
    tmp_path: Path,
) -> None:
    fichier = tmp_path / "invalid-article.json"
    donnees = {
        "articles": [
            {
                "titre": "",
                "url": "https://example.com/article",
                "resume": "",
                "pertinent": False,
            }
        ]
    }
    fichier.write_text(
        json.dumps(donnees),
        encoding="utf-8",
    )

    with pytest.raises(
        MockSearchError,
        match="Les articles du fichier mock sont invalides",
    ):
        rechercher_actualites_mock(
            sujet="Cybersécurité",
            fichier=fichier,
        )
