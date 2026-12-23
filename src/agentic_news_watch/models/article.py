from pydantic import BaseModel, ConfigDict, Field


class Article(BaseModel):
    """Représente un article récupéré pendant la veille."""

    model_config = ConfigDict(extra="forbid")

    titre: str = Field(min_length=1)
    url: str = Field(min_length=1)
    resume: str = ""
    pertinent: bool = False
