from unittest.mock import Mock

import pytest
from google.genai.errors import ServerError

from agentic_news_watch.agents.news_agent import NewsAgent
from agentic_news_watch.services import llm, tracing
from agentic_news_watch.services.fallback import EchecDeuxModeles, appeler, avec_secours
from agentic_news_watch.services.reformulation import reformuler_requete
from agentic_news_watch.services.tracing import tracer
from tests.fake_llm import FakeModele, FakeModeleAgent, appel_outil
from tests.test_api import config
from tests.test_tracing import FakeClient


def panne():
    erreur = RuntimeError("Gemini indisponible")
    erreur.__cause__ = ServerError(503, {"error": {"message": "UNAVAILABLE"}})
    return erreur


def reglages(b="b", **options):
    return config(execution_mode="real", llm_model_a="a", llm_model_b=b, **options)


def test_agent_reprend_apres_outil_et_garde_b(monkeypatch):
    a = FakeModeleAgent(appel_outil("rechercher_actualites"), panne())
    b = FakeModeleAgent()
    fabrique = Mock(return_value=b)
    monkeypatch.setattr(llm, "creer_modele", fabrique)
    recherche = Mock(return_value=[])
    settings = reglages()
    with avec_secours(settings):
        NewsAgent(recherche, str, a).collecter("sujet", "requête")
        assert appeler(a, lambda modele: modele) is b
    assert appeler(a, lambda modele: modele) is a
    recherche.assert_called_once_with("requête")
    fabrique.assert_called_once_with(settings, "b")
    assert b.retours


def test_reponse_structuree_et_nouvelle_veille(monkeypatch):
    a = FakeModele(panne())
    b = FakeModele({"requete": "nouvelle requête"})
    monkeypatch.setattr(llm, "creer_modele", lambda *args: b)
    with avec_secours(reglages()):
        assert reformuler_requete("sujet", [], a) == "nouvelle requête"
    with avec_secours(reglages()):
        assert appeler(a, lambda modele: modele) is a


@pytest.mark.parametrize("b", [None, "a", " "])
def test_sans_secours_distinct(b):
    with avec_secours(reglages(b)), pytest.raises(TimeoutError):
        appeler("a", Mock(side_effect=TimeoutError()))


def test_erreur_validation_pas_de_secours():
    with avec_secours(reglages()), pytest.raises(ValueError):
        appeler("a", Mock(side_effect=ValueError()))


def test_traces_des_deux_tentatives(monkeypatch):
    client = FakeClient()
    erreurs = []
    monkeypatch.setattr(
        client, "update_run", lambda run_id, **kw: erreurs.append(kw.get("error"))
    )
    monkeypatch.setattr(tracing, "_client", lambda *args: client)
    monkeypatch.setattr(llm, "creer_modele", lambda *args: "b")
    settings = reglages(langsmith_tracing=True, langsmith_api_key="test")
    with tracer(settings), avec_secours(settings), pytest.raises(EchecDeuxModeles):
        appeler("a", Mock(side_effect=[panne(), TimeoutError()]))
    assert [nom for nom, _ in client.executions] == ["Tentative Gemini"] * 2
    assert len(erreurs) == 2 and all(erreurs)
