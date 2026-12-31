import threading
import time
from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient
from langchain_google_genai.chat_models import GoogleRateLimitError

from agentic_news_watch.api.dependencies import obtenir_graphe, obtenir_suivi
from agentic_news_watch.config import get_settings
from agentic_news_watch.graph.workflow import creer_graphe
from agentic_news_watch.main import app
from agentic_news_watch.models.article import Article
from agentic_news_watch.services import suivi as module
from agentic_news_watch.services.llm import LLMError
from agentic_news_watch.services.suivi import SuiviVeilles
from tests.test_api import config, entetes
from tests.test_workflow import FakeAgent, Scenario, decisions

ENTETES = entetes("cle-de-test")
ARTICLES = [
    Article(titre=t, url=f"https://example.com/{t}", resume=f"Extrait {t}")
    for t in "abc"
]


class Pause:
    """Bloque la recherche jusqu'au signal du test."""

    def __init__(self) -> None:
        self.commencee = threading.Event()
        self.reprise = threading.Event()

    def __call__(self, requete: str) -> list[Article]:
        self.commencee.set()
        assert self.reprise.wait(5)
        return ARTICLES


@pytest.fixture
def client() -> Iterator[TestClient]:
    suivi = SuiviVeilles()
    app.dependency_overrides[get_settings] = lambda: config()
    app.dependency_overrides[obtenir_suivi] = lambda: suivi
    yield TestClient(app)
    app.dependency_overrides.clear()


def preparer(recherche: object, *reponses: object) -> Scenario:
    modele = Scenario(*reponses)
    graphe = creer_graphe(config(min_relevant_articles=2), modele, FakeAgent(recherche))
    app.dependency_overrides[obtenir_graphe] = lambda: graphe
    return modele


def lancer(client: TestClient) -> str:
    reponse = client.post("/veilles", json={"sujet": "Sujet"}, headers=ENTETES)
    assert reponse.status_code == 202
    return reponse.json()["id"]


def attendre(client: TestClient, identifiant: str) -> dict:
    for _ in range(500):
        corps = client.get(f"/veilles/{identifiant}", headers=ENTETES).json()
        if corps["statut"] != "en_cours":
            return corps
        time.sleep(0.01)
    raise AssertionError("La veille ne se termine pas")


def test_double_panne_visible_dans_le_suivi(client, monkeypatch):
    from tests.fake_llm import FakeModele

    settings = config(execution_mode="real", llm_model_a="a", llm_model_b="b")
    app.dependency_overrides[get_settings] = lambda: settings
    monkeypatch.setattr(
        "agentic_news_watch.services.llm.creer_modele",
        lambda *args: FakeModele(TimeoutError("interne")),
    )
    preparer(lambda q: ARTICLES, TimeoutError())
    corps = attendre(client, lancer(client))
    assert corps["statut"] == "echec"
    assert "modèle de secours" in corps["erreur"]
    assert "interne" not in corps["erreur"]


def test_background_watch_returns_points_and_extracts(client: TestClient) -> None:
    preparer(
        lambda requete: ARTICLES,
        decisions(True, False, True),
        {"texte": "A"},
        {"texte": "C"},
        {
            "points": [
                {"texte": "Un [détail]", "sources": [2, 1]},
                {"texte": "Deux", "sources": [2]},
            ]
        },
    )

    corps = attendre(client, lancer(client))

    assert corps["statut"] == "terminee"
    assert corps["etape"] == "redaction"
    assert corps["articles_trouves"] == 3
    assert corps["articles_retenus"] == 2
    a, c = "https://example.com/a", "https://example.com/c"
    assert corps["articles_resumes"] == [a, c]
    assert corps["resultat"]["points"] == [
        {"texte": "Un [détail]", "sources": [c, a]},
        {"texte": "Deux", "sources": [c]},
    ]
    assert corps["resultat"]["sources"][0] == {
        "titre": "c",
        "url": c,
        "extrait": "Extrait c",
    }


def test_stopped_watch_calls_no_more_model(client: TestClient) -> None:
    pause = Pause()
    modele = preparer(pause, decisions(True, True, True))
    identifiant = lancer(client)
    assert pause.commencee.wait(5)

    reponse = client.delete(f"/veilles/{identifiant}", headers=ENTETES)
    pause.reprise.set()
    app.dependency_overrides[obtenir_suivi]()._executeur.shutdown(wait=True)

    assert reponse.json()["statut"] == "arretee"
    assert attendre(client, identifiant)["resultat"] is None
    assert len(modele.appels) <= 1


def test_failure_hides_details(client: TestClient) -> None:
    preparer(lambda requete: ARTICLES, LLMError("secret"))

    corps = attendre(client, lancer(client))

    assert corps["statut"] == "echec"
    assert "modèle" in corps["erreur"]
    assert "secret" not in str(corps)


def test_exhausted_quota_is_explained(client: TestClient) -> None:
    preparer(lambda requete: ARTICLES, GoogleRateLimitError("429 secret"))

    corps = attendre(client, lancer(client))

    assert corps["statut"] == "echec"
    assert "quota" in corps["erreur"]
    assert "secret" not in str(corps)


def test_no_article_gives_an_empty_note(client: TestClient) -> None:
    preparer(lambda requete: [], {"requete": "deux"}, {"requete": "trois"})

    corps = attendre(client, lancer(client))

    assert corps["resultat"]["points"] == []
    assert corps["resultat"]["message_insuffisance"]


def test_full_server_refuses_then_forgets_finished_watches(
    client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(module, "MAX_SUIVIS", 1)
    pause = Pause()
    preparer(pause, LLMError("panne"))
    premier = lancer(client)

    refus = client.post("/veilles", json={"sujet": "Autre"}, headers=ENTETES)
    pause.reprise.set()
    attendre(client, premier)
    second = lancer(client)
    attendre(client, second)

    assert refus.status_code == 429
    assert client.get(f"/veilles/{premier}", headers=ENTETES).status_code == 404


@pytest.mark.parametrize("methode", ["get", "delete"])
def test_unknown_watch(client: TestClient, methode: str) -> None:
    reponse = client.request(methode, "/veilles/inconnue", headers=ENTETES)

    assert reponse.status_code == 404


@pytest.mark.parametrize(
    ("methode", "chemin"),
    [
        ("get", "/acces"),
        ("post", "/veilles"),
        ("get", "/veilles/x"),
        ("delete", "/veilles/x"),
    ],
)
def test_every_route_needs_the_key(
    client: TestClient, methode: str, chemin: str
) -> None:
    app.dependency_overrides[obtenir_graphe] = lambda: None

    assert client.request(methode, chemin).status_code == 401


def test_access_check(client: TestClient) -> None:
    assert client.get("/acces", headers=ENTETES).status_code == 204
