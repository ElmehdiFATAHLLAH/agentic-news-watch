from pydantic import BaseModel, ConfigDict, Field


class ResumeArticle(BaseModel):
    """Résumé d'un article, lié à sa source."""

    model_config = ConfigDict(extra="forbid")

    titre: str = Field(min_length=1)
    url: str = Field(min_length=1)
    points: list[str] = Field(min_length=1)
