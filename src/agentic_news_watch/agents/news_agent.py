import logging
from collections.abc import Callable
from dataclasses import dataclass, field

from langchain.agents import create_agent
from langchain.agents.middleware import wrap_model_call
from langchain_core.language_models import BaseChatModel
from langchain_core.tools import BaseTool, tool
from langgraph.errors import GraphRecursionError

from agentic_news_watch.config import Settings
from agentic_news_watch.models.article import Article
from agentic_news_watch.prompts.agent import PROMPT_AGENT
from agentic_news_watch.services.deduplication import supprimer_doublons
from agentic_news_watch.services.fallback import appeler
from agentic_news_watch.services.llm import LLMError
from agentic_news_watch.tools.article_reader import ArticleReadError
from agentic_news_watch.tools.mock_search import MockSearchError
from agentic_news_watch.tools.selection import creer_lecteur, creer_recherche
from agentic_news_watch.tools.tavily_search import NewsSearchError

logger = logging.getLogger(__name__)

MAX_LECTURES = 3
MAX_ETAPES = 14


@wrap_model_call
def basculer_modele(request, handler):
    return appeler(request.model, lambda m: handler(request.override(model=m)))


@dataclass
class Collecte:
    """Articles trouvés et textes lus en entier, classés par URL."""

    articles: list[Article] = field(default_factory=list)
    textes: dict[str, str] = field(default_factory=dict)
    recherche_faite: bool = False


@dataclass
class NewsAgent:
    """Laisse le modèle choisir entre rechercher et lire un article."""

    recherche: Callable[[str], list[Article]]
    lecture: Callable[[str], str]
    modele: BaseChatModel

    def collecter(self, sujet: str, requete: str) -> Collecte:
        collecte = Collecte()
        outils = self._creer_outils(requete, collecte)
        agent = create_agent(
            self.modele,
            outils,
            system_prompt=PROMPT_AGENT,
            middleware=[basculer_modele],
        )
        demande = f"Sujet : {sujet}\nRequête courante : {requete}"
        try:
            agent.invoke(
                {"messages": [{"role": "user", "content": demande}]},
                {"recursion_limit": MAX_ETAPES},
            )
        except GraphRecursionError:
            logger.warning("Agent arrêté après %d étapes", MAX_ETAPES)
        except (NewsSearchError, MockSearchError):
            raise
        except Exception as erreur:
            raise LLMError("L'agent de collecte a échoué.") from erreur

        if not collecte.recherche_faite:
            self._rechercher(requete, collecte)
        return collecte

    def _rechercher(self, requete: str, collecte: Collecte) -> None:
        collecte.articles = supprimer_doublons(self.recherche(requete))
        collecte.recherche_faite = True

    def _creer_outils(self, requete: str, collecte: Collecte) -> list[BaseTool]:
        lectures: set[str] = set()

        @tool
        def rechercher_actualites() -> str:
            """Recherche des articles récents pour la requête courante."""
            if collecte.recherche_faite:
                return "La recherche a déjà été faite pour cette requête."
            self._rechercher(requete, collecte)
            return _presenter(collecte.articles)

        @tool
        def lire_article(url: str) -> str:
            """Lit le texte complet d'un article trouvé par la recherche."""
            if url not in {article.url for article in collecte.articles}:
                return "Cette URL ne vient pas des résultats de recherche."
            if url in lectures:
                return "Cet article a déjà été demandé."
            if len(lectures) >= MAX_LECTURES:
                return "Le nombre maximal de lectures est atteint."
            lectures.add(url)
            try:
                collecte.textes[url] = self.lecture(url)
            except ArticleReadError as erreur:
                logger.warning("Lecture impossible de %s : %s", url, erreur)
                return "Lecture impossible. L'extrait sera utilisé."
            return collecte.textes[url]

        return [rechercher_actualites, lire_article]


def _presenter(articles: list[Article]) -> str:
    if not articles:
        return "Aucun article trouvé."
    return "\n\n".join(
        f"Titre : {article.titre}\nURL : {article.url}\nExtrait : {article.resume}"
        for article in articles
    )


def creer_agent(settings: Settings, modele: BaseChatModel) -> NewsAgent:
    return NewsAgent(creer_recherche(settings), creer_lecteur(settings), modele)
