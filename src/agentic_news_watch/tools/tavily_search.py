from typing import Protocol
from tavily import TavilyClient
from agentic_news_watch.models.article import Article

class NewsSearchError(RuntimeError):
    """Erreur produite pendant une recherche d'actualités réelle."""


class SearchClient(Protocol):
    """Interface minimale attendue d'un client de recherche."""

    def search(self, query: str, **kwargs: object)->dict[str, object]:
        """Execute une recherche et retourne sa réponse."""

def rechercher_actualites(
        sujet: str,
        api_key:str,
        max_results: int=5,
        client: SearchClient | None = None
)->list[Article]:
    """Recherche de vraies actualités avec Tavily"""
    sujet_nettoye=sujet.strip()
    if not sujet_nettoye:
        raise ValueError("Le sujet de recherche ne peut pas être vide.")

    if not api_key.strip():
        raise ValueError("La clé API ne peut pas être vide.")

    if max_results < 1:
        raise ValueError("Le nombre maximum de résultats doit être positif.")

    search_client=client or TavilyClient(api_key=api_key)
    try:
        response=search_client.search(
            query=sujet_nettoye,
            topic="news",
            search_depth="basic",
            time_range="week",
            max_results=max_results,
            include_answer=False,
            include_raw_content=False,
        )
    except Exception as error:
        raise NewsSearchError(
            "La recherche Tavily a échoué."
        ) from error

    resultats=response.get("results")

    if not isinstance(resultats, list):
        raise NewsSearchError(
            "La réponse de Tavily ne contient pas de liste de résultats."
        )

    articles:list[Article]=[]
    for resultat in resultats:
        if not isinstance(resultat, dict):
            continue

        titre=str(resultat.get("title", "")).strip()
        url=str(resultat.get("url", "")).strip()
        extrait=str(resultat.get("content", "")).strip()

        if not titre or not url:
            continue

        articles.append(
            Article(
                titre=titre,
                url=url,
                resume=extrait,
                pertinent=False,
            )
        )

        return articles


