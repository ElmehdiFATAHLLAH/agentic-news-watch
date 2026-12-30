import re

from langchain_core.language_models import BaseChatModel
from pydantic import BaseModel, Field

from agentic_news_watch.models.resume import ResumeArticle
from agentic_news_watch.prompts.report import PROMPT_NOTE
from agentic_news_watch.services.llm import LLMError, interroger, verifier_texte

MOTIF_SOURCE = re.compile(r"^\d+\. .* : <([^<>\s]+)>$", re.MULTILINE)


class PointNote(BaseModel):
    """Information de la note et numéros de ses sources."""

    texte: str
    sources: list[int] = Field(min_length=1)


class ContenuNote(BaseModel):
    """Contenu de la note proposé par le modèle."""

    points: list[PointNote] = Field(min_length=1, max_length=8)


def rediger_note(
    sujet: str,
    resumes: list[ResumeArticle],
    modele: BaseChatModel,
    message_insuffisance: str | None = None,
) -> str:
    """Rédige la note en Markdown avec les liens des articles."""
    lignes = [f"# Note de veille : {sujet}", ""]
    if message_insuffisance:
        lignes += [message_insuffisance, ""]
    if not resumes:
        return "\n".join([*lignes, "Aucun article pertinent n'a été trouvé.", ""])

    contenu = interroger(
        modele,
        PROMPT_NOTE,
        ContenuNote,
        {"sujet": sujet, "resumes": _numeroter(resumes)},
    )

    ordre: list[int] = []
    for point in contenu.points:
        texte = verifier_texte(point.texte)
        citations = []
        for numero in dict.fromkeys(point.sources):
            if not 1 <= numero <= len(resumes):
                raise LLMError(f"Le modèle a cité une source inconnue : {numero}.")
            if numero not in ordre:
                ordre.append(numero)
            citations.append(f"[{ordre.index(numero) + 1}]")
        lignes.append(f"- {texte} {' '.join(citations)}")

    lignes += ["", "## Sources", ""]
    for position, numero in enumerate(ordre, start=1):
        source = resumes[numero - 1]
        lignes.append(f"{position}. {source.titre} : <{source.url}>")
    return "\n".join([*lignes, ""])


def extraire_urls(note: str) -> list[str]:
    """Retourne les URL de la liste des sources de la note."""
    return MOTIF_SOURCE.findall(note.partition("\n## Sources\n")[2])


def _numeroter(resumes: list[ResumeArticle]) -> str:
    return "\n\n".join(
        f"Source {numero} : {resume.titre}\n"
        + "\n".join(f"- {point}" for point in resume.points)
        for numero, resume in enumerate(resumes, start=1)
    )
