import logging
import threading
import uuid
from collections.abc import Generator
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from typing import Any

from langchain_google_genai.chat_models import GoogleRateLimitError

from agentic_news_watch.config import Settings
from agentic_news_watch.models.api import Avancement, ReponseVeille
from agentic_news_watch.models.graph_state import GraphState, create_initial_state
from agentic_news_watch.services.fallback import EchecDeuxModeles, avec_secours
from agentic_news_watch.services.llm import LLMError
from agentic_news_watch.services.report_writer import composer_reponse
from agentic_news_watch.services.tracing import tracer
from agentic_news_watch.tools.mock_search import MockSearchError
from agentic_news_watch.tools.tavily_search import NewsSearchError

logger = logging.getLogger(__name__)

MAX_SUIVIS = 50
MAX_SIMULTANES = 2


class TropDeVeillesError(RuntimeError):
    """Toutes les places sont prises par des veilles en cours."""


def message_erreur(erreur: Exception) -> str:
    if isinstance(erreur, (NewsSearchError, MockSearchError)):
        return "La recherche d'articles a échoué."
    cause: BaseException | None = erreur
    while cause is not None:
        if isinstance(cause, EchecDeuxModeles):
            return (
                "Le modèle Gemini principal est indisponible et le modèle de secours "
                "a aussi échoué. Relance la rédaction dans quelques minutes."
            )
        cause = cause.__cause__
    if _quota_atteint(erreur):
        return "Le quota de Gemini est atteint. Réessayer plus tard."
    if isinstance(erreur, LLMError):
        return "Le modèle n'a pas pu produire la note."
    return "La note n'a pas pu être produite."


def _quota_atteint(erreur: BaseException | None) -> bool:
    while erreur is not None:
        if isinstance(erreur, GoogleRateLimitError):
            return True
        erreur = erreur.__cause__
    return False


class SuiviVeilles:
    """Exécute les veilles en arrière-plan et garde leur avancement en mémoire."""

    def __init__(self) -> None:
        self._verrou = threading.Lock()
        self._avancements: dict[str, Avancement] = {}
        self._executeur = ThreadPoolExecutor(MAX_SIMULTANES, "veille")

    def lancer(self, sujet: str, graphe: Any, settings: Settings) -> Avancement:
        avancement = Avancement(id=uuid.uuid4().hex, sujet=sujet)
        with self._verrou:
            self._liberer_une_place()
            self._avancements[avancement.id] = avancement
        self._executeur.submit(self._executer, avancement.id, graphe, settings)
        return avancement

    def lire(self, identifiant: str) -> Avancement | None:
        with self._verrou:
            return self._avancements.get(identifiant)

    def arreter(self, identifiant: str) -> Avancement | None:
        """L'exécution s'interrompt après l'appel au modèle en cours."""
        return self._modifier(identifiant, statut="arretee")

    def _liberer_une_place(self) -> None:
        if len(self._avancements) < MAX_SUIVIS:
            return
        for identifiant, avancement in self._avancements.items():
            if avancement.statut != "en_cours":
                del self._avancements[identifiant]
                return
        raise TropDeVeillesError("Trop de notes sont en cours.")

    def _modifier(self, identifiant: str, **valeurs: Any) -> Avancement | None:
        """Une veille finie ou arrêtée ne change plus."""
        with self._verrou:
            avancement = self._avancements.get(identifiant)
            if avancement is None or avancement.statut != "en_cours":
                return avancement
            avancement = avancement.model_copy(update=valeurs)
            self._avancements[identifiant] = avancement
            return avancement

    def _executer(self, identifiant: str, graphe: Any, settings: Settings) -> None:
        try:
            reponse = self._suivre(identifiant, graphe, settings)
        except Exception as erreur:
            logger.exception("Échec de la veille")
            self._modifier(identifiant, statut="echec", erreur=message_erreur(erreur))
            return
        if reponse is not None:
            self._modifier(identifiant, statut="terminee", resultat=reponse)

    def _suivre(
        self, identifiant: str, graphe: Any, settings: Settings
    ) -> ReponseVeille | None:
        avancement = self.lire(identifiant)
        if avancement is None or avancement.statut != "en_cours":
            return None
        etat: GraphState = create_initial_state(avancement.sujet)
        with (
            tracer(settings),
            avec_secours(settings),
            closing(_derouler(graphe, etat)) as evenements,
        ):
            for mode, contenu in evenements:
                if mode == "values":
                    etat = contenu
                    continue
                suivant = self._modifier(identifiant, **contenu)
                if suivant is None or suivant.statut != "en_cours":
                    return None
        return composer_reponse(etat)


def _derouler(graphe: Any, etat: GraphState) -> Generator[tuple[str, Any], None, None]:
    yield from graphe.stream(etat, stream_mode=["values", "custom"])
