from pathlib import Path

import pytest

from agentic_news_watch.tools.article_reader import ArticleReadError
from agentic_news_watch.tools.mock_reader import lire_article_mock

FICHIER_MOCK = (
    Path(__file__).resolve().parents[1]
    / "data"
    / "mocks"
    / "article_contents"
    / "energies-renouvlables.json"
)


def test_charge_le_texte_associe_a_l_url() -> None:
    texte = lire_article_mock("https://example.com/parc-solaire", FICHIER_MOCK)

    assert texte.startswith("Une commune lance un projet de parc solaire")


def test_limite_la_longueur_du_texte() -> None:
    texte = lire_article_mock(
        "https://example.com/parc-solaire",
        FICHIER_MOCK,
        max_caracteres=12,
    )

    assert texte == "Une commune"


def test_signale_une_url_absente() -> None:
    with pytest.raises(ArticleReadError, match="absente du fichier mock"):
        lire_article_mock("https://example.com/article-inconnu", FICHIER_MOCK)


def test_signale_un_json_invalide(tmp_path: Path) -> None:
    fichier = tmp_path / "invalide.json"
    fichier.write_text("{", encoding="utf-8")

    with pytest.raises(ArticleReadError, match="Impossible de lire le fichier mock"):
        lire_article_mock("https://example.com/parc-solaire", fichier)
