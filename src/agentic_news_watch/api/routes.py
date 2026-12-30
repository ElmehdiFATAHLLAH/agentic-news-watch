import logging
from typing import Annotated, Any

from fastapi import APIRouter, Depends, HTTPException, status

from agentic_news_watch.api.dependencies import (
    Configuration,
    obtenir_graphe,
    verifier_cle_api,
)
from agentic_news_watch.models.api import DemandeVeille, ReponseVeille, Source
from agentic_news_watch.models.graph_state import create_initial_state
from agentic_news_watch.services.llm import LLMError
from agentic_news_watch.services.report_writer import extraire_urls
from agentic_news_watch.services.tracing import tracer
from agentic_news_watch.tools.mock_search import MockSearchError
from agentic_news_watch.tools.tavily_search import NewsSearchError

logger = logging.getLogger(__name__)

router = APIRouter()


@router.post("/veille", dependencies=[Depends(verifier_cle_api)])
def creer_veille(
    demande: DemandeVeille,
    settings: Configuration,
    graphe: Annotated[Any, Depends(obtenir_graphe)],
) -> ReponseVeille:
    """Génère une note de veille sur le sujet demandé."""
    try:
        with tracer(settings):
            etat = graphe.invoke(create_initial_state(demande.sujet))
    except (NewsSearchError, MockSearchError) as erreur:
        logger.exception("Échec de la recherche")
        raise HTTPException(
            status.HTTP_502_BAD_GATEWAY, "La recherche d'articles a échoué."
        ) from erreur
    except LLMError as erreur:
        logger.exception("Échec du modèle")
        raise HTTPException(
            status.HTTP_502_BAD_GATEWAY, "Le modèle n'a pas pu produire la note."
        ) from erreur

    titres = {article.url: article.titre for article in etat["articles_pertinents"]}
    return ReponseVeille(
        sujet=etat["sujet_initial"],
        note=etat["note_finale"],
        sources=[
            Source(titre=titres[url], url=url)
            for url in extraire_urls(etat["note_finale"])
        ],
        nombre_reformulations=etat["nombre_reformulations"],
        message_insuffisance=etat["message_insuffisance"],
    )
