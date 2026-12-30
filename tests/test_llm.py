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


def test_requests_are_paced_across_runs() -> None:
    def creer(nom: str, par_minute: int):
        settings = Settings(
            _env_file=None,
            google_api_key=SecretStr("fausse-cle"),
            llm_requests_per_minute=par_minute,
        )
        return creer_modele(settings, nom).rate_limiter

    limiteur = creer("gemini-a", 5)

    assert limiteur is not None
    assert limiteur.requests_per_second == pytest.approx(5 / 60)
    assert creer("gemini-a", 5) is limiteur
    assert creer("gemini-b", 5) is not limiteur
    assert creer("gemini-a", 0) is None
