from typing import Annotated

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


class ReponseVeille(BaseModel):
    """Note de veille et sources citées."""

    sujet: str
    note: str
    sources: list[Source]
    nombre_reformulations: int
    message_insuffisance: str | None = None
