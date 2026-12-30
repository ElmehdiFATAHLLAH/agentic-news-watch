import logging
from collections.abc import Iterator
from contextlib import contextmanager
from functools import lru_cache

from langsmith import Client, tracing_context

from agentic_news_watch.config import Settings

logger = logging.getLogger(__name__)


@lru_cache
def _client(cle: str, serveur: str) -> Client:
    """Partage un client entre les exécutions."""
    return Client(api_key=cle, api_url=serveur)


def creer_client_langsmith(settings: Settings) -> Client:
    if settings.langsmith_api_key is None or not (
        cle := settings.langsmith_api_key.get_secret_value().strip()
    ):
        raise ValueError("La clé LANGSMITH_API_KEY est absente de la configuration.")
    return _client(cle, settings.langsmith_endpoint)


@contextmanager
def tracer(settings: Settings) -> Iterator[None]:
    """Envoie les exécutions du bloc à LangSmith si le traçage est activé."""
    client = None
    if settings.langsmith_tracing:
        try:
            client = creer_client_langsmith(settings)
        except ValueError as erreur:
            logger.warning("Traçage désactivé : %s", erreur)

    if client is None:
        with tracing_context(enabled=False):
            yield
        return

    with tracing_context(
        enabled=True,
        client=client,
        project_name=settings.langsmith_project,
        metadata={
            "modele": settings.llm_model_a,
            "prompt": settings.summary_prompt_version,
            "mode": settings.execution_mode,
        },
    ):
        yield
