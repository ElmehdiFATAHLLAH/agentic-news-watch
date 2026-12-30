from langchain_core.language_models import BaseChatModel
from langgraph.graph import END, START, StateGraph
from langgraph.graph.state import CompiledStateGraph

from agentic_news_watch.agents.news_agent import NewsAgent, creer_agent
from agentic_news_watch.config import Settings
from agentic_news_watch.graph.nodes import Noeuds
from agentic_news_watch.graph.routing import apres_filtrage
from agentic_news_watch.models.graph_state import GraphState
from agentic_news_watch.services.llm import creer_modele


def creer_graphe(
    settings: Settings,
    modele: BaseChatModel | None = None,
    agent: NewsAgent | None = None,
) -> CompiledStateGraph[GraphState]:
    """Compiler le workflow. En mode mock, fournir un modèle simulé."""
    if modele is None:
        if settings.execution_mode == "mock":
            raise ValueError("Le mode mock nécessite un modèle simulé.")
        modele = creer_modele(settings)
    noeuds = Noeuds(settings, agent or creer_agent(settings), modele)
    graphe = StateGraph(GraphState)
    graphe.add_node("rechercher", noeuds.rechercher)
    graphe.add_node("filtrer", noeuds.filtrer)
    graphe.add_node("reformuler", noeuds.reformuler)
    graphe.add_node("resumer", noeuds.resumer)
    graphe.add_node("rediger", noeuds.rediger)
    graphe.add_edge(START, "rechercher")
    graphe.add_edge("rechercher", "filtrer")
    graphe.add_conditional_edges(
        "filtrer",
        lambda etat: apres_filtrage(etat, settings),
        ["resumer", "reformuler"],
    )
    graphe.add_edge("reformuler", "rechercher")
    graphe.add_edge("resumer", "rediger")
    graphe.add_edge("rediger", END)
    return graphe.compile()
