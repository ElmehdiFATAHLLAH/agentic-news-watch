import re
from functools import lru_cache
from typing import TypeVar

from langchain_core.language_models import BaseChatModel
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.rate_limiters import InMemoryRateLimiter
from langchain_google_genai import ChatGoogleGenerativeAI
from pydantic import BaseModel

from agentic_news_watch.config import Settings
from agentic_news_watch.services.fallback import appeler

Reponse = TypeVar("Reponse", bound=BaseModel)

MOTIF_LIEN = re.compile(r"https?://|www\.", re.IGNORECASE)


class LLMError(RuntimeError):
    """Le modèle a échoué ou sa réponse est inutilisable."""


@lru_cache
def _limiteur(nom_modele: str, par_minute: int) -> InMemoryRateLimiter | None:
    """Partage un limiteur entre les exécutions d'un même modèle."""
    if par_minute == 0:
        return None
    return InMemoryRateLimiter(requests_per_second=par_minute / 60, max_bucket_size=1)


def creer_modele(settings: Settings, nom: str | None = None) -> BaseChatModel:
    """Crée le modèle Gemini demandé, ou le modèle A par défaut."""
    nom_modele = nom or settings.llm_model_a
    if not nom_modele:
        raise ValueError("Le nom du modèle Gemini est absent de la configuration.")
    if settings.google_api_key is None or not (
        cle := settings.google_api_key.get_secret_value().strip()
    ):
        raise ValueError("La clé GOOGLE_API_KEY est absente de la configuration.")

    return ChatGoogleGenerativeAI(
        model=nom_modele,
        google_api_key=cle,
        temperature=0,
        timeout=30,
        max_retries=5,
        rate_limiter=_limiteur(nom_modele, settings.llm_requests_per_minute),
    )


def interroger(
    modele: BaseChatModel,
    prompt: ChatPromptTemplate,
    schema: type[Reponse],
    variables: dict[str, object],
) -> Reponse:
    """Envoie un prompt et retourne une réponse conforme au schéma."""
    messages = prompt.format_messages(**variables)
    try:
        reponse = appeler(
            modele, lambda m: m.with_structured_output(schema).invoke(messages)
        )
    except Exception as erreur:
        raise LLMError("L'appel au modèle a échoué.") from erreur

    if not isinstance(reponse, schema):
        raise LLMError("La réponse du modèle ne respecte pas le format attendu.")
    return reponse


def verifier_texte(texte: str) -> str:
    """Refuse un texte vide ou contenant un lien écrit par le modèle."""
    texte = texte.strip()
    if not texte:
        raise LLMError("Le modèle a renvoyé un texte vide.")
    if MOTIF_LIEN.search(texte):
        raise LLMError("Le modèle a ajouté un lien dans son texte.")
    return texte
