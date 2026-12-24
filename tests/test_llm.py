import pytest
from pydantic import SecretStr

from agentic_news_watch.config import Settings
from agentic_news_watch.services.llm import creer_modele


@pytest.mark.parametrize(
    ("nom", "cle"), [(None, "fausse-cle"), ("gemini-test", None), ("gemini-test", " ")]
)
def test_model_requires_name_and_key(nom: str | None, cle: str | None) -> None:
    settings = Settings(
        _env_file=None,
        llm_model_a=nom,
        google_api_key=SecretStr(cle) if cle is not None else None,
    )

    with pytest.raises(ValueError):
        creer_modele(settings)
