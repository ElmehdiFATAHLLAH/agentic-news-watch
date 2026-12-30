from typing import TypedDict

from agentic_news_watch.models.article import Article
from agentic_news_watch.models.resume import ResumeArticle


class GraphState(TypedDict, total=False):
    """État partagé entre les nœuds du workflow LangGraph."""

    sujet_initial: str
    requete_courante: str
    historique_requetes: list[str]
    articles_recuperes: list[Article]
    nouveaux_articles: list[Article]
    textes_complets: dict[str, str]
    articles_pertinents: list[Article]
    nombre_reformulations: int
    resumes_generes: list[ResumeArticle]
    note_finale: str
    message_insuffisance: str | None


def create_initial_state(sujet: str) -> GraphState:
    """Crée l'état initial du workflow pour un sujet de veille."""
    sujet_nettoye = sujet.strip()

    if not sujet_nettoye:
        raise ValueError("Le sujet de veille ne peut pas être vide.")

    return GraphState(
        sujet_initial=sujet_nettoye,
        requete_courante=sujet_nettoye,
        historique_requetes=[sujet_nettoye],
        articles_recuperes=[],
        textes_complets={},
        articles_pertinents=[],
        nombre_reformulations=0,
        resumes_generes=[],
        note_finale="",
        message_insuffisance=None,
    )
