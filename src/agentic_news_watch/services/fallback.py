import logging
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from contextvars import ContextVar
from dataclasses import dataclass
from typing import TypeVar

import httpx
from google.genai.errors import ServerError
from langchain_core.language_models import BaseChatModel
from langchain_google_genai.chat_models import GoogleRateLimitError
from langsmith import traceable

from agentic_news_watch.config import Settings

logger = logging.getLogger(__name__)
T = TypeVar("T")


class EchecDeuxModeles(RuntimeError):
    """Le modèle de secours a également échoué."""


@dataclass
class _Veille:
    settings: Settings
    secours: BaseChatModel | None = None


_active: ContextVar[_Veille | None] = ContextVar("veille_gemini", default=None)


@contextmanager
def avec_secours(settings: Settings) -> Iterator[None]:
    """Isoler le choix du modèle par veille, y compris en arrière-plan."""
    a = (settings.llm_model_a or "").strip()
    b = (settings.llm_model_b or "").strip()
    actif = settings.execution_mode == "real" and a and b and a != b
    jeton = _active.set(_Veille(settings) if actif else None)
    try:
        yield
    finally:
        _active.reset(jeton)


def _indisponible(erreur: BaseException | None) -> bool:
    vues: set[int] = set()
    while erreur is not None and id(erreur) not in vues:
        vues.add(id(erreur))
        if isinstance(
            erreur,
            (ServerError, GoogleRateLimitError, TimeoutError,
             httpx.TimeoutException, httpx.NetworkError),
        ):
            return True
        if getattr(erreur, "code", None) in (408, 429, 500, 502, 503, 504):
            return True
        erreur = erreur.__cause__ or erreur.__context__
    return False


@traceable(
    name="Tentative Gemini",
    process_inputs=lambda donnees: {"modele": donnees["nom"], "role": donnees["role"]},
    process_outputs=lambda _: {"statut": "ok"},
)
def _essayer(nom: str, role: str, appel: Callable[[], T]) -> T:
    return appel()


def appeler(modele: BaseChatModel, operation: Callable[[BaseChatModel], T]) -> T:
    """Réessayer uniquement l'appel Gemini, jamais les outils déjà exécutés."""
    veille = _active.get()
    if veille is None:
        return operation(modele)
    settings = veille.settings
    if veille.secours is None:
        try:
            return _essayer(str(settings.llm_model_a), "A", lambda: operation(modele))
        except Exception as erreur:
            if not _indisponible(erreur):
                raise
            logger.warning("Gemini A indisponible, passage au modèle B")

    def essayer_b() -> T:
        from agentic_news_watch.services.llm import creer_modele

        if veille.secours is None:
            veille.secours = creer_modele(settings, str(settings.llm_model_b).strip())
        return operation(veille.secours)

    try:
        return _essayer(str(settings.llm_model_b), "B", essayer_b)
    except Exception as erreur:
        raise EchecDeuxModeles("Échec des deux modèles Gemini.") from erreur
