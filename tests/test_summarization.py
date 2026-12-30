import pytest

from agentic_news_watch.models.article import Article
from agentic_news_watch.services.llm import LLMError
from agentic_news_watch.services.summarization import resumer_article
from tests.fake_llm import FakeModele

ARTICLE = Article(titre="IA en banque", url="https://example.com/1", resume="Extrait")


def test_v1_keeps_source_url() -> None:
    resume = resumer_article(ARTICLE, FakeModele({"texte": "Résumé libre."}))

    assert resume.url == ARTICLE.url
    assert resume.points == ["Résumé libre."]


def test_v2_uses_full_text_when_given() -> None:
    modele = FakeModele({"puces": ["Un.", "Deux.", "Trois."]})

    resume = resumer_article(ARTICLE, modele, "v2", texte_complet="Texte complet")

    assert resume.url == ARTICLE.url
    assert resume.points == ["Un.", "Deux.", "Trois."]
    assert "Texte complet" in modele.appels[0]


@pytest.mark.parametrize(
    "puces", [[], ["1", "2", "3", "4"], [" "], ["Voir https://faux.example"]]
)
def test_v2_rejects_invalid_bullets(puces: list[str]) -> None:
    with pytest.raises(LLMError):
        resumer_article(ARTICLE, FakeModele({"puces": puces}), "v2")


def test_article_without_text_is_rejected() -> None:
    article = Article(titre="Vide", url="https://example.com/2")

    with pytest.raises(ValueError, match="aucun texte"):
        resumer_article(article, FakeModele(None))


@pytest.mark.parametrize("version", ["v1", "v2"])
def test_summary_language(version: str) -> None:
    modele = FakeModele({"texte": "a"} if version == "v1" else {"puces": ["a"]})
    article = Article(titre="A", url="https://example.com/a", resume="Texte")

    resumer_article(article, modele, version)
    resumer_article(article, modele, version, langue="anglais")

    assert "en français" in modele.appels[0]
    assert "en anglais" in modele.appels[1]
