from langchain_core.language_models import BaseChatModel
from pydantic import BaseModel

from agentic_news_watch.prompts.reformulation import PROMPT_REFORMULATION
from agentic_news_watch.services.deduplication import normaliser_texte
from agentic_news_watch.services.llm import LLMError, interroger, verifier_texte


class RequeteRepeteeError(LLMError):
    """Le modèle a proposé une requête déjà utilisée."""


class NouvelleRequete(BaseModel):
    """Requête de recherche proposée par le modèle."""

    requete: str


def reformuler_requete(
    sujet: str,
    historique: list[str],
    modele: BaseChatModel,
) -> str:
    """Propose une requête différente de celles déjà utilisées."""
    reponse = interroger(
        modele,
        PROMPT_REFORMULATION,
        NouvelleRequete,
        {"sujet": sujet, "historique": "\n".join(f"- {r}" for r in historique)},
    )
    requete = verifier_texte(reponse.requete)

    if normaliser_texte(requete) in {normaliser_texte(r) for r in historique}:
        raise RequeteRepeteeError("Le modèle a répété une requête déjà utilisée.")
    return requete
