import logging
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

import httpx
from langchain_core.runnables import RunnableLambda

from agentic_news_watch.config import Settings
from agentic_news_watch.models.article import Article
from agentic_news_watch.tools.article_reader import ArticleReadError, lire_article
from agentic_news_watch.tools.mock_reader import lire_article_mock
from agentic_news_watch.tools.mock_search import rechercher_actualites_mock
from agentic_news_watch.tools.tavily_search import rechercher_actualites

logger = logging.getLogger(__name__)
SEUIL_EXTRAIT = 200


@dataclass
class NewsAgent:
    """Une requête déclenche la recherche, un extrait court appelle le lecteur."""

    recherche: Callable[[str], list[Article]]
    lecture: Callable[[str], str]

    def rechercher(self, requete: str) -> list[Article]:
        return RunnableLambda(self.recherche, name="recherche").invoke(requete)

    def texte(self, article: Article) -> str:
        extrait = article.resume.strip()
        if len(extrait) >= SEUIL_EXTRAIT:
            return extrait
        try:
            texte = RunnableLambda(self.lecture, name="lecture").invoke(article.url)
        except (ArticleReadError, httpx.InvalidURL):
            logger.warning("Lecture impossible, utilisation de l'extrait disponible")
            return extrait
        return texte if len(texte) > len(extrait) else extrait


def creer_agent(settings: Settings, mocks: Path = Path("data/mocks")) -> NewsAgent:
    limite = settings.max_article_characters
    if settings.execution_mode == "mock":
        fichier = "ia-generative-banque.json"
        return NewsAgent(
            lambda q: rechercher_actualites_mock(q, mocks / "search_results" / fichier),
            lambda url: lire_article_mock(
                url, mocks / "article_contents" / fichier, limite
            ),
        )

    if settings.search_provider != "tavily" or not settings.tavily_api_key:
        raise ValueError("La recherche réelle nécessite Tavily et sa clé API.")
    cle = settings.tavily_api_key.get_secret_value()

    def lire(url: str) -> str:
        with httpx.Client() as client:
            return lire_article(
                url,
                client=client,
                domaines_autorises=settings.allowed_article_domains,
                max_caracteres=limite,
            )

    return NewsAgent(lambda q: rechercher_actualites(q, cle), lire)
