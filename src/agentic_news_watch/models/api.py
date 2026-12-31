from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, StringConstraints

Sujet = Annotated[
    str, StringConstraints(strip_whitespace=True, min_length=1, max_length=200)
]


class DemandeVeille(BaseModel):
    """Sujet envoyé à l'API."""

    model_config = ConfigDict(extra="forbid")

    sujet: Sujet


class Source(BaseModel):
    """Article cité dans la note."""

    titre: str
    url: str
    extrait: str


class Point(BaseModel):
    """Information de la note et URL de ses sources."""

    texte: str
    sources: list[str]


class ReponseVeille(BaseModel):
    """Note de veille et sources citées."""

    sujet: str
    note: str
    points: list[Point]
    sources: list[Source]
    nombre_reformulations: int
    message_insuffisance: str | None = None


class Avancement(BaseModel):
    """État d'une veille lancée en arrière-plan."""

    id: str
    sujet: str
    statut: Literal["en_cours", "terminee", "arretee", "echec"] = "en_cours"
    etape: Literal["recherche", "tri", "resume", "redaction"] = "recherche"
    articles_trouves: int = 0
    articles_retenus: int = 0
    articles_resumes: list[str] = []
    resultat: ReponseVeille | None = None
    erreur: str | None = None
