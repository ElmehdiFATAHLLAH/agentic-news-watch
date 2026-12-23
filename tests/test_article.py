import pytest
from pydantic import ValidationError

from agentic_news_watch.models.article import Article


def test_create_valid_article() -> None:
    article = Article(
        titre="Une actualité sur les agents IA",
        url="https://example.com/article",
    )

    assert article.titre == "Une actualité sur les agents IA"
    assert article.url == "https://example.com/article"
    assert article.resume == ""
    assert article.pertinent is False


def test_reject_empty_title() -> None:
    with pytest.raises(ValidationError):
        Article(
            titre="",
            url="https://example.com/article",
        )


def test_reject_unknown_field() -> None:
    with pytest.raises(ValidationError):
        Article(
            titre="Une actualité sur les agents IA",
            url="https://example.com/article",
            auteur="Auteur inconnu",
        )
