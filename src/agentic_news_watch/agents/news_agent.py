import logging
from collections.abc import Callable
from dataclasses import dataclass

import httpx
from langchain_core.runnables import RunnableLambda

from agentic_news_watch.config import Settings
from agentic_news_watch.models.article import Article
from agentic_news_watch.tools.article_reader import ArticleReadError
from agentic_news_watch.tools.selection import creer_lecteur, creer_recherche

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


def creer_agent(settings: Settings) -> NewsAgent:
    return NewsAgent(creer_recherche(settings), creer_lecteur(settings))
