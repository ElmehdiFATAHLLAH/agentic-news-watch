import pytest

from agentic_news_watch.models.article import Article
from agentic_news_watch.services.llm import LLMError
from agentic_news_watch.services.relevance import evaluer_pertinence
from tests.fake_llm import FakeModele

ARTICLES = [
    Article(titre="IA en banque", url="https://example.com/1", resume="Assistant"),
    Article(titre="Football", url="https://example.com/2", resume="Match"),
]


def test_relevance_is_set_from_decisions() -> None:
    modele = FakeModele(
        {
            "decisions": [
                {"numero": 2, "pertinent": False},
                {"numero": 1, "pertinent": True},
            ]
        }
    )

    resultat = evaluer_pertinence("IA en banque", ARTICLES, modele)

    assert [a.pertinent for a in resultat] == [True, False]
    assert [a.url for a in resultat] == [a.url for a in ARTICLES]
    assert len(modele.appels) == 1
    assert "Football" in modele.appels[0]


@pytest.mark.parametrize("numeros", [[1], [1, 1], [1, 3], [1, 2, 2]])
def test_incomplete_decisions_are_rejected(numeros: list[int]) -> None:
    modele = FakeModele(
        {"decisions": [{"numero": n, "pertinent": True} for n in numeros]}
    )

    with pytest.raises(LLMError, match="une décision par article"):
        evaluer_pertinence("IA en banque", ARTICLES, modele)


@pytest.mark.parametrize("reponse", [TimeoutError("délai"), None])
def test_model_failure_is_reported(reponse: object) -> None:
    with pytest.raises(LLMError):
        evaluer_pertinence("IA en banque", ARTICLES, FakeModele(reponse))


def test_empty_list_does_not_call_model() -> None:
    modele = FakeModele(None)

    assert evaluer_pertinence("IA en banque", [], modele) == []
    assert modele.appels == []
