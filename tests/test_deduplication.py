import pytest

from agentic_news_watch.models.article import Article
from agentic_news_watch.services.deduplication import supprimer_doublons


@pytest.mark.parametrize(
    "url",
    [
        "https://example.com/a",
        "http://www.example.com/a/",
        "https://EXAMPLE.com/a#suite",
        "https://example.com/a?utm_source=x&fbclid=1",
    ],
)
def test_same_url_is_removed(url: str) -> None:
    premier = Article(titre="Premier", url="https://example.com/a")

    assert supprimer_doublons([premier, Article(titre="Autre", url=url)]) == [premier]


def test_same_title_is_removed() -> None:
    premier = Article(titre="L'IA générative en banque", url="https://a.com/1")
    copie = Article(titre="  l’ia GENERATIVE en banque ! ", url="https://b.com/2")

    assert supprimer_doublons([premier, copie]) == [premier]


def test_different_articles_are_kept() -> None:
    articles = [
        Article(titre="Un", url="https://example.com/lire?id=1"),
        Article(titre="Deux", url="https://example.com/lire?id=2"),
        Article(titre="???", url="https://example.com/3"),
        Article(titre="!!!", url="https://example.com/4"),
    ]

    assert supprimer_doublons(articles) == articles


def test_empty_list() -> None:
    assert supprimer_doublons([]) == []
