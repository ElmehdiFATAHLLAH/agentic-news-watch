from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient

from agentic_news_watch.api.dependencies import obtenir_graphe
from agentic_news_watch.config import Settings, get_settings
from agentic_news_watch.graph.workflow import creer_graphe
from agentic_news_watch.main import app
from agentic_news_watch.services.llm import LLMError
from agentic_news_watch.tools.tavily_search import NewsSearchError
from tests.fake_llm import appel_outil
from tests.test_workflow import Scenario, decisions

SUJET = {"sujet": "  IA générative en banque "}


def config(**valeurs: object) -> Settings:
    options = {"execution_mode": "mock", "api_access_key": "cle-de-test", **valeurs}
    return Settings(_env_file=None, **options)


@pytest.fixture
def client() -> Iterator[TestClient]:
    app.dependency_overrides[get_settings] = lambda: config()
    yield TestClient(app)
    app.dependency_overrides.clear()


def entetes(cle: str) -> dict[str, bytes]:
    return {"X-API-Key": cle.encode()}


def utiliser(graphe: object) -> None:
    app.dependency_overrides[obtenir_graphe] = lambda: graphe


def test_note_from_mock_articles(client: TestClient) -> None:
    modele = Scenario(
        decisions(True, False, True),
        {"texte": "A"},
        {"texte": "B"},
        {"points": [{"texte": "Synthèse", "sources": [2]}]},
        choix=[appel_outil("rechercher_actualites")],
    )
    utiliser(creer_graphe(config(min_relevant_articles=2), modele))

    reponse = client.post("/veille", json=SUJET, headers=entetes("cle-de-test"))

    assert reponse.status_code == 200
    corps = reponse.json()
    assert corps["sujet"] == "IA générative en banque"
    assert corps["message_insuffisance"] is None
    assert [s["url"] for s in corps["sources"]] == [
        "https://example.com/regulation-ia-finance"
    ]
    assert corps["sources"][0]["url"] in corps["note"]


@pytest.mark.parametrize("cle", [None, "", "mauvaise", "clé"])
def test_wrong_key_is_refused(client: TestClient, cle: str | None) -> None:
    utiliser(None)

    reponse = client.post(
        "/veille", json=SUJET, headers=entetes(cle) if cle is not None else {}
    )

    assert reponse.status_code == 401


@pytest.mark.parametrize("cle_serveur", [None, "", "  "])
def test_server_without_key_refuses_everyone(
    client: TestClient, cle_serveur: str | None
) -> None:
    app.dependency_overrides[get_settings] = lambda: config(api_access_key=cle_serveur)

    reponse = client.post("/veille", json=SUJET, headers=entetes(""))

    assert reponse.status_code == 503


@pytest.mark.parametrize(
    "corps", [{}, {"sujet": "   "}, {"sujet": "x" * 201}, {"sujet": "a", "autre": 1}]
)
def test_invalid_subject_is_refused(client: TestClient, corps: dict) -> None:
    utiliser(None)

    reponse = client.post("/veille", json=corps, headers=entetes("cle-de-test"))

    assert reponse.status_code == 422


@pytest.mark.parametrize("erreur", [LLMError("secret"), NewsSearchError("secret")])
def test_external_failure_is_reported(client: TestClient, erreur: Exception) -> None:
    class GrapheEnPanne:
        def invoke(self, etat: object) -> None:
            raise erreur

    utiliser(GrapheEnPanne())

    reponse = client.post("/veille", json=SUJET, headers=entetes("cle-de-test"))

    assert reponse.status_code == 502
    assert "secret" not in reponse.text


def test_missing_model_is_reported(client: TestClient) -> None:
    reponse = client.post("/veille", json=SUJET, headers=entetes("cle-de-test"))

    assert reponse.status_code == 503


def test_health_needs_no_key(client: TestClient) -> None:
    assert client.get("/health").json() == {"status": "ok"}
