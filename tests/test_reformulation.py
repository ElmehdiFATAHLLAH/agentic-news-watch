import pytest

from agentic_news_watch.services.llm import LLMError
from agentic_news_watch.services.reformulation import reformuler_requete
from tests.fake_llm import FakeModele


def test_new_query_is_returned() -> None:
    modele = FakeModele({"requete": " assistants IA banques "})

    requete = reformuler_requete("IA en banque", ["IA en banque"], modele)

    assert requete == "assistants IA banques"
    assert "- IA en banque" in modele.appels[0]


@pytest.mark.parametrize("requete", ["ia en BANQUE !", " "])
def test_repeated_or_empty_query_is_rejected(requete: str) -> None:
    with pytest.raises(LLMError):
        reformuler_requete(
            "IA en banque", ["IA en banque"], FakeModele({"requete": requete})
        )
