from typing import Literal

from agentic_news_watch.config import Settings
from agentic_news_watch.models.graph_state import GraphState


def apres_filtrage(
    etat: GraphState, settings: Settings
) -> Literal["reformuler", "resumer"]:
    if (
        len(etat["articles_pertinents"]) < settings.min_relevant_articles
        and etat["nombre_reformulations"] < settings.max_reformulations
    ):
        return "reformuler"
    return "resumer"
