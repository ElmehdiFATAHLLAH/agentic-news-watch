import json
from json import JSONDecodeError
from pathlib import Path

from pydantic import TypeAdapter, ValidationError

from agentic_news_watch.models.article import Article


class MockSearchError(RuntimeError):
    """Erreur produite pendant le chargement des résultats mock."""


def rechercher_actualites_mock(
    sujet: str,
    fichier: Path,
) -> list[Article]:
    """Charge des articles sauvegardés depuis un fichier JSON."""
    if not sujet.strip():
        raise ValueError("Le sujet de recherche ne peut pas être vide.")

    try:
        contenu = fichier.read_text(encoding="utf-8")
        donnees = json.loads(contenu)
    except FileNotFoundError as error:
        raise MockSearchError(f"Le fichier mock est introuvable : {fichier}") from error
    except (OSError, JSONDecodeError) as error:
        raise MockSearchError(
            f"Impossible de lire le fichier mock : {fichier}"
        ) from error

    if not isinstance(donnees, dict):
        raise MockSearchError("Le fichier mock doit contenir un objet JSON.")

    articles_bruts = donnees.get("articles")

    try:
        adaptateur = TypeAdapter(list[Article])
        return adaptateur.validate_python(articles_bruts)
    except ValidationError as error:
        raise MockSearchError("Les articles du fichier mock sont invalides.") from error
