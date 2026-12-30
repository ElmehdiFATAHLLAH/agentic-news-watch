import pytest

from agentic_news_watch.models.graph_state import create_initial_state


def test_create_initial_state() -> None:
    state = create_initial_state("IA générative en banque")

    assert state["sujet_initial"] == "IA générative en banque"
    assert state["requete_courante"] == "IA générative en banque"
    assert state["historique_requetes"] == ["IA générative en banque"]
    assert state["articles_recuperes"] == []
    assert state["textes_complets"] == {}
    assert state["articles_pertinents"] == []
    assert state["nombre_reformulations"] == 0
    assert state["resumes_generes"] == []
    assert state["note_finale"] == ""
    assert state["message_insuffisance"] is None


def test_create_initial_state_strips_subject() -> None:
    state = create_initial_state("   IA générative en banque   ")

    assert state["sujet_initial"] == "IA générative en banque"
    assert state["requete_courante"] == "IA générative en banque"
    assert state["historique_requetes"] == ["IA générative en banque"]


@pytest.mark.parametrize("invalid_subject", ["", " ", "   "])
def test_create_initial_state_rejects_empty_subject(
    invalid_subject: str,
) -> None:
    with pytest.raises(
        ValueError,
        match="Le sujet de veille ne peut pas être vide",
    ):
        create_initial_state(invalid_subject)
