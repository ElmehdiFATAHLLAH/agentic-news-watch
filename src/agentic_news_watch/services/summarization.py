from typing import Literal

from langchain_core.language_models import BaseChatModel
from pydantic import BaseModel, Field

from agentic_news_watch.models.article import Article
from agentic_news_watch.models.resume import ResumeArticle
from agentic_news_watch.prompts.summary_v1 import PROMPT_RESUME_V1
from agentic_news_watch.prompts.summary_v2 import PROMPT_RESUME_V2
from agentic_news_watch.services.llm import interroger, verifier_texte


class ResumeLibre(BaseModel):
    """Réponse du prompt V1."""

    texte: str


class ResumePuces(BaseModel):
    """Réponse du prompt V2."""

    puces: list[str] = Field(min_length=1, max_length=3)


def resumer_article(
    article: Article,
    modele: BaseChatModel,
    version: Literal["v1", "v2"] = "v1",
    texte_complet: str | None = None,
    langue: str = "français",
) -> ResumeArticle:
    """Résume un article en gardant son URL d'origine."""
    texte = (texte_complet or article.resume).strip()
    if not texte:
        raise ValueError("L'article ne contient aucun texte à résumer.")

    variables: dict[str, object] = {
        "titre": article.titre,
        "texte": texte,
        "langue": langue,
    }
    if version == "v1":
        points = [interroger(modele, PROMPT_RESUME_V1, ResumeLibre, variables).texte]
    else:
        points = interroger(modele, PROMPT_RESUME_V2, ResumePuces, variables).puces

    return ResumeArticle(
        titre=article.titre,
        url=article.url,
        points=[verifier_texte(point) for point in points],
    )
