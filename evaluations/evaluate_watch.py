from typing import Any

from agentic_news_watch.config import Settings
from agentic_news_watch.graph.workflow import creer_graphe
from agentic_news_watch.models.graph_state import create_initial_state
from agentic_news_watch.services.tracing import tracer
from evaluations.donnees import DOSSIER
from evaluations.mesures import (
    Configuration,
    Moteur,
    completer,
    fichier_resultats,
    mesurer,
)


def evaluer_veille(
    config: Configuration, settings: Settings, moteur: Moteur, sujets: list[str]
) -> dict[str, dict[str, Any]]:
    """Produit une note par sujet à partir des recherches sauvegardées."""
    reglages = settings.model_copy(
        update={
            "execution_mode": "mock",
            "mocks_dir": DOSSIER,
            "llm_model_a": config.modele,
            "summary_prompt_version": config.prompt,
        }
    )
    graphe = creer_graphe(reglages, moteur.modele)

    def produire(sujet: str) -> dict[str, Any]:
        with tracer(reglages), mesurer(moteur.limiteur) as mesure:
            etat = graphe.invoke(create_initial_state(sujet))
        return {
            "modele": config.modele,
            "note": etat["note_finale"],
            "urls_recherche": [a.url for a in etat["articles_recuperes"]],
            "articles_pertinents": len(etat["articles_pertinents"]),
            "reformulations": etat["nombre_reformulations"],
            **mesure.valeurs,
        }

    return completer(fichier_resultats(config, "veille"), sujets, produire)
