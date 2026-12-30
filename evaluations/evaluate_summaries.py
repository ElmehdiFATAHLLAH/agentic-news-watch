from typing import Any

from agentic_news_watch.config import Settings
from agentic_news_watch.models.article import Article
from agentic_news_watch.services.summarization import resumer_article
from agentic_news_watch.services.tracing import tracer
from evaluations.mesures import (
    Configuration,
    Moteur,
    completer,
    fichier_resultats,
    mesurer,
)


def evaluer_resumes(
    config: Configuration,
    settings: Settings,
    moteur: Moteur,
    echantillon: list[dict[str, str]],
) -> dict[str, dict[str, Any]]:
    """Résume les articles CNN/DailyMail en anglais, la langue des références."""
    exemples = {exemple["id"]: exemple for exemple in echantillon}

    def produire(identifiant: str) -> dict[str, Any]:
        exemple = exemples[identifiant]
        article = Article(titre="CNN/DailyMail", url=identifiant)
        with tracer(settings), mesurer(moteur.limiteur) as mesure:
            resume = resumer_article(
                article,
                moteur.modele,
                config.prompt,
                exemple["article"],
                langue="anglais",
            )
        return {
            "modele": config.modele,
            "reference": exemple["reference"],
            "resume": "\n".join(resume.points),
            **mesure.valeurs,
        }

    return completer(fichier_resultats(config, "resumes"), list(exemples), produire)
