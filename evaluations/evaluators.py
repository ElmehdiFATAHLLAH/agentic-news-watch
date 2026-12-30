from statistics import mean, median
from typing import Any

from rouge_score.rouge_scorer import RougeScorer

from agentic_news_watch.services.deduplication import normaliser_url
from agentic_news_watch.services.report_writer import extraire_urls

MIN_SOURCES = 3
ROUGES = ["rouge1", "rouge2", "rougeL"]

# Dollars par million de tokens (entrée, sortie), offre payante standard.
# Source : https://ai.google.dev/gemini-api/docs/pricing, 30 décembre 2026.
TARIFS = {
    "gemini-3.5-flash-lite": (0.30, 2.50),
    "gemini-3.1-flash-lite": (0.25, 1.50),
}


def sources_valides(note: str, urls_recherche: list[str]) -> float | None:
    """Part des sources citées présentes dans les résultats de recherche."""
    citees = extraire_urls(note)
    if not citees:
        return None
    connues = {normaliser_url(url) for url in urls_recherche}
    return mean(normaliser_url(url) in connues for url in citees)


def nombre_sources(note: str) -> int:
    return len({normaliser_url(url) for url in extraire_urls(note)})


def calculer_rouge(reference: str, resume: str) -> dict[str, float]:
    scores = RougeScorer(ROUGES, use_stemmer=True).score(reference, resume)
    return {nom: score.fmeasure for nom, score in scores.items()}


def calculer_cout(modele: str, entree: int, sortie: int) -> float | None:
    if modele not in TARIFS:
        return None
    prix_entree, prix_sortie = TARIFS[modele]
    return (entree * prix_entree + sortie * prix_sortie) / 1_000_000


def noter_veille(resultat: dict[str, Any]) -> dict[str, float | None]:
    """Métriques d'une note de veille."""
    if resultat["erreur"]:
        return {"reussite": 0.0}
    return {
        "reussite": 1.0,
        "sources_valides": sources_valides(
            resultat["note"], resultat["urls_recherche"]
        ),
        "au_moins_3_sources": float(nombre_sources(resultat["note"]) >= MIN_SOURCES),
        **_consommation(resultat),
    }


def noter_resume(resultat: dict[str, Any]) -> dict[str, float | None]:
    """Métriques d'un résumé CNN/DailyMail."""
    if resultat["erreur"]:
        return {"reussite": 0.0}
    return {
        "reussite": 1.0,
        **calculer_rouge(resultat["reference"], resultat["resume"]),
        "mots": float(len(resultat["resume"].split())),
        **_consommation(resultat),
    }


def _consommation(resultat: dict[str, Any]) -> dict[str, float | None]:
    entree, sortie = resultat["tokens_entree"], resultat["tokens_sortie"]
    return {
        "latence": resultat["latence"],
        "tokens": float(entree + sortie),
        "cout": calculer_cout(resultat["modele"], entree, sortie),
    }


def agreger(notes: list[dict[str, float | None]]) -> dict[str, float | None]:
    """Moyenne de chaque métrique, sans les valeurs absentes."""
    noms = dict.fromkeys(nom for note in notes for nom in note)
    valeurs = {
        nom: [v for note in notes if (v := note.get(nom)) is not None] for nom in noms
    }
    resume: dict[str, float | None] = {
        nom: mean(liste) if liste else None for nom, liste in valeurs.items()
    }
    if valeurs.get("latence"):
        resume["latence_mediane"] = median(valeurs["latence"])
    return resume
