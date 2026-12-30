import ipaddress
import json
import logging
from collections.abc import Callable
from pathlib import Path

import httpx

from agentic_news_watch.config import Settings
from agentic_news_watch.models.article import Article
from agentic_news_watch.services.deduplication import normaliser_texte
from agentic_news_watch.tools.article_reader import ArticleReadError, lire_article
from agentic_news_watch.tools.mock_reader import lire_article_mock
from agentic_news_watch.tools.mock_search import (
    MockSearchError,
    rechercher_actualites_mock,
)
from agentic_news_watch.tools.tavily_search import rechercher_actualites

logger = logging.getLogger(__name__)


def creer_recherche(settings: Settings) -> Callable[[str], list[Article]]:
    """Retourne la recherche correspondant au mode d'exécution."""
    if settings.execution_mode == "mock":
        dossier = settings.mocks_dir / "search_results"
        return lambda requete: _rechercher_mock(requete, dossier)

    if settings.search_provider != "tavily":
        raise ValueError("La recherche RSS n'est pas disponible.")
    if settings.tavily_api_key is None or not (
        cle := settings.tavily_api_key.get_secret_value().strip()
    ):
        raise ValueError("La clé TAVILY_API_KEY est absente de la configuration.")
    return lambda requete: rechercher_actualites(requete, cle)


def creer_lecteur(settings: Settings) -> Callable[[str], str]:
    """Retourne le lecteur d'articles correspondant au mode d'exécution."""
    limite = settings.max_article_characters
    if settings.execution_mode == "mock":
        dossier = settings.mocks_dir / "article_contents"
        return lambda url: _lire_mock(url, dossier, limite)
    domaines = settings.allowed_article_domains
    return lambda url: _lire_reel(url, domaines, limite)


def _rechercher_mock(requete: str, dossier: Path) -> list[Article]:
    """Charge le fichier dont le sujet correspond à la requête."""
    for fichier in sorted(dossier.glob("*.json")):
        try:
            donnees = json.loads(fichier.read_text(encoding="utf-8"))
        except (OSError, ValueError) as erreur:
            raise MockSearchError(
                f"Impossible de lire le fichier mock : {fichier}"
            ) from erreur
        sujet = donnees.get("sujet") if isinstance(donnees, dict) else None
        if isinstance(sujet, str) and normaliser_texte(sujet) == normaliser_texte(
            requete
        ):
            return rechercher_actualites_mock(requete, fichier)

    logger.warning("Aucun résultat mock pour « %s »", requete)
    return []


def _lire_mock(url: str, dossier: Path, limite: int) -> str:
    for fichier in sorted(dossier.glob("*.json")):
        try:
            return lire_article_mock(url, fichier, limite)
        except ArticleReadError:
            continue
    raise ArticleReadError("L’article est absent des fichiers mock.")


def _est_public(domaine: str) -> bool:
    """Refuse les adresses IP et les noms de machines locales."""
    try:
        ipaddress.ip_address(domaine)
    except ValueError:
        return "." in domaine and not domaine.endswith((".local", ".internal"))
    return False


def _lire_reel(url: str, domaines: set[str], limite: int) -> str:
    """Lit un article. Sans liste de domaines, tout site public est accepté."""
    try:
        domaine = httpx.URL(url).host
    except httpx.InvalidURL as erreur:
        raise ArticleReadError("L’URL de l’article est invalide.") from erreur
    if not _est_public(domaine):
        raise ArticleReadError("L’URL de l’article n’est pas autorisée.")
    with httpx.Client() as client:
        return lire_article(
            url,
            client=client,
            domaines_autorises=domaines or {domaine},
            max_caracteres=limite,
        )
