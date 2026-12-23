import json
from pathlib import Path

from agentic_news_watch.tools.article_reader import ArticleReadError


def lire_article_mock(
    url: str,
    fichier: Path,
    max_caracteres: int = 12_000,
) -> str:
    """Charge le texte d’un article depuis un fichier JSON local."""
    if max_caracteres < 1:
        raise ValueError("La limite de caractères doit être positive.")

    try:
        donnees = json.loads(fichier.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as erreur:
        raise ArticleReadError("Impossible de lire le fichier mock.") from erreur

    if not isinstance(donnees, dict):
        raise ArticleReadError("Le fichier mock doit contenir un objet JSON.")

    if url not in donnees:
        raise ArticleReadError("L’URL est absente du fichier mock.")

    texte = donnees[url]
    if not isinstance(texte, str) or not texte.strip():
        raise ArticleReadError("Le texte de l’article mock est vide ou invalide.")

    return texte.strip()[:max_caracteres].rstrip()
