import logging
import secrets
from functools import lru_cache
from typing import Annotated, Any

from fastapi import Depends, HTTPException, Security, status
from fastapi.security import APIKeyHeader

from agentic_news_watch.config import Settings, get_settings
from agentic_news_watch.graph.workflow import creer_graphe
from agentic_news_watch.services.suivi import SuiviVeilles

logger = logging.getLogger(__name__)

entete_cle = APIKeyHeader(name="X-API-Key", auto_error=False)

Configuration = Annotated[Settings, Depends(get_settings)]


def verifier_cle_api(
    settings: Configuration,
    cle: Annotated[str | None, Security(entete_cle)],
) -> None:
    """Refuse toute requête sans la clé définie dans API_ACCESS_KEY."""
    attendue = settings.api_access_key
    if attendue is None or not attendue.get_secret_value().strip():
        logger.error("API_ACCESS_KEY est absente de la configuration")
        raise HTTPException(
            status.HTTP_503_SERVICE_UNAVAILABLE, "L'API n'est pas configurée."
        )
    if cle is None or not secrets.compare_digest(
        cle.encode(), attendue.get_secret_value().strip().encode()
    ):
        raise HTTPException(
            status.HTTP_401_UNAUTHORIZED, "Clé API absente ou incorrecte."
        )


@lru_cache
def obtenir_suivi() -> SuiviVeilles:
    """Partage le même suivi entre les requêtes."""
    return SuiviVeilles()


def obtenir_graphe(settings: Configuration) -> Any:
    """Construit le workflow avec la configuration du serveur."""
    try:
        return creer_graphe(settings)
    except ValueError as erreur:
        logger.error("Configuration incomplète : %s", erreur)
        raise HTTPException(
            status.HTTP_503_SERVICE_UNAVAILABLE, "L'API n'est pas configurée."
        ) from erreur
