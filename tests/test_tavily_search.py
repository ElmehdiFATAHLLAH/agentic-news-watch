import pytest

from agentic_news_watch.tools.tavily_search import (
    NewsSearchError,
    rechercher_actualites,
)


class FakeSearchClient:
    """Renvoie des résultats fixes et mémorise la requête reçue."""

    def __init__(self) -> None:
        self.query = ""
        self.options: dict[str, object] = {}

    def search(self, query: str, **kwargs: object) -> dict[str, object]:
        self.query = query
        self.options = kwargs
        return {
            "results": [
                {
                    "title": "Une banque lance un assistant IA",
                    "url": "https://example.com/assistant-ia",
                    "content": "La banque teste un assistant interne.",
                },
                {"title": "Résultat sans URL"},
            ],
        }


class FailingSearchClient:
    """Simule un délai d’attente dépassé chez Tavily."""

    def search(self, query: str, **kwargs: object) -> dict[str, object]:
        raise TimeoutError("Délai d’attente dépassé")


def test_search_returns_valid_articles() -> None:
    client = FakeSearchClient()

    articles = rechercher_actualites(
        sujet="  IA générative en banque  ",
        api_key="fake-test-key",
        client=client,
    )

    assert client.query == "IA générative en banque"
    assert client.options["topic"] == "news"
    assert client.options["time_range"] == "week"
    assert len(articles) == 1
    assert articles[0].titre == "Une banque lance un assistant IA"
    assert articles[0].url == "https://example.com/assistant-ia"
    assert articles[0].resume == "La banque teste un assistant interne."
    assert articles[0].pertinent is False


def test_search_rejects_blank_subject() -> None:
    with pytest.raises(ValueError, match="Le sujet de recherche"):
        rechercher_actualites(
            sujet="   ",
            api_key="fake-test-key",
            client=FakeSearchClient(),
        )


def test_search_wraps_provider_timeout() -> None:
    with pytest.raises(NewsSearchError, match="La recherche Tavily a échoué"):
        rechercher_actualites(
            sujet="IA générative en banque",
            api_key="fake-test-key",
            client=FailingSearchClient(),
        )


class StaticSearchClient:
    """Renvoie la liste de résultats fournie."""

    def __init__(self, results: list[object]) -> None:
        self.results = results

    def search(self, query: str, **kwargs: object) -> dict[str, object]:
        return {"results": self.results}


def test_search_returns_all_valid_articles() -> None:
    client = StaticSearchClient(
        [
            {"title": "Article 1", "url": "https://example.com/1", "content": "A"},
            {"title": "Résultat sans URL"},
            {"title": "Article 2", "url": "https://example.com/2", "content": "B"},
        ]
    )

    articles = rechercher_actualites(
        sujet="cybersécurité", api_key="fake-test-key", client=client
    )

    assert [article.url for article in articles] == [
        "https://example.com/1",
        "https://example.com/2",
    ]


def test_search_returns_empty_list_without_results() -> None:
    articles = rechercher_actualites(
        sujet="cybersécurité",
        api_key="fake-test-key",
        client=StaticSearchClient([]),
    )

    assert articles == []
