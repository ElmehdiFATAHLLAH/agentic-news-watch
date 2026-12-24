from langchain_core.language_models import BaseChatModel
from pydantic import BaseModel

from agentic_news_watch.models.article import Article
from agentic_news_watch.prompts.relevance import PROMPT_PERTINENCE
from agentic_news_watch.services.llm import LLMError, interroger


class DecisionPertinence(BaseModel):
    """Décision du modèle pour un article."""

    numero: int
    pertinent: bool


class ReponsePertinence(BaseModel):
    """Décisions du modèle pour tous les articles."""

    decisions: list[DecisionPertinence]


def evaluer_pertinence(
    sujet: str,
    articles: list[Article],
    modele: BaseChatModel,
) -> list[Article]:
    """Retourne les articles avec leur champ pertinent mis à jour."""
    if not sujet.strip():
        raise ValueError("Le sujet de veille ne peut pas être vide.")
    if not articles:
        return []

    liste = "\n\n".join(
        f"Article {numero}\nTitre : {article.titre}\nExtrait : {article.resume}"
        for numero, article in enumerate(articles, start=1)
    )
    reponse = interroger(
        modele,
        PROMPT_PERTINENCE,
        ReponsePertinence,
        {"sujet": sujet.strip(), "articles": liste},
    )

    numeros = sorted(decision.numero for decision in reponse.decisions)
    if numeros != list(range(1, len(articles) + 1)):
        raise LLMError("Le modèle n'a pas donné une décision par article.")

    decisions = {d.numero: d.pertinent for d in reponse.decisions}
    return [
        article.model_copy(update={"pertinent": decisions[numero]})
        for numero, article in enumerate(articles, start=1)
    ]
