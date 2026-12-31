import logging
from typing import Annotated, Any

from fastapi import APIRouter, Depends, HTTPException, status

from agentic_news_watch.api.dependencies import (
    Configuration,
    obtenir_graphe,
    obtenir_suivi,
    verifier_cle_api,
)
from agentic_news_watch.models.api import Avancement, DemandeVeille, ReponseVeille
from agentic_news_watch.models.graph_state import create_initial_state
from agentic_news_watch.services.fallback import avec_secours
from agentic_news_watch.services.llm import LLMError
from agentic_news_watch.services.report_writer import composer_reponse
from agentic_news_watch.services.suivi import (
    SuiviVeilles,
    TropDeVeillesError,
    message_erreur,
)
from agentic_news_watch.services.tracing import tracer
from agentic_news_watch.tools.mock_search import MockSearchError
from agentic_news_watch.tools.tavily_search import NewsSearchError

logger = logging.getLogger(__name__)

router = APIRouter(dependencies=[Depends(verifier_cle_api)])

Graphe = Annotated[Any, Depends(obtenir_graphe)]
Suivi = Annotated[SuiviVeilles, Depends(obtenir_suivi)]


@router.get("/acces", status_code=status.HTTP_204_NO_CONTENT)
def verifier_acces() -> None:
    """Confirme que la clé d'accès est acceptée."""


@router.post("/veille")
def creer_veille(
    demande: DemandeVeille, settings: Configuration, graphe: Graphe
) -> ReponseVeille:
    """Génère une note de veille et répond quand elle est prête."""
    try:
        with tracer(settings), avec_secours(settings):
            etat = graphe.invoke(create_initial_state(demande.sujet))
    except (NewsSearchError, MockSearchError, LLMError) as erreur:
        logger.exception("Échec de la veille")
        raise HTTPException(
            status.HTTP_502_BAD_GATEWAY, message_erreur(erreur)
        ) from erreur
    return composer_reponse(etat)


@router.post("/veilles", status_code=status.HTTP_202_ACCEPTED)
def lancer_veille(
    demande: DemandeVeille, settings: Configuration, graphe: Graphe, suivi: Suivi
) -> Avancement:
    """Lance une veille en arrière-plan."""
    try:
        return suivi.lancer(demande.sujet, graphe, settings)
    except TropDeVeillesError as erreur:
        raise HTTPException(status.HTTP_429_TOO_MANY_REQUESTS, str(erreur)) from erreur


@router.get("/veilles/{identifiant}")
def lire_veille(identifiant: str, suivi: Suivi) -> Avancement:
    """Retourne l'avancement d'une veille, puis la note."""
    return _trouvee(suivi.lire(identifiant))


@router.delete("/veilles/{identifiant}")
def arreter_veille(identifiant: str, suivi: Suivi) -> Avancement:
    """Arrête une veille en cours."""
    return _trouvee(suivi.arreter(identifiant))


def _trouvee(avancement: Avancement | None) -> Avancement:
    if avancement is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Cette veille n'existe plus.")
    return avancement
