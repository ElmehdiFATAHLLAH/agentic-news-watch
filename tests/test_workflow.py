import pytest

from agentic_news_watch.agents.news_agent import Collecte
from agentic_news_watch.config import Settings
from agentic_news_watch.graph.workflow import creer_graphe
from agentic_news_watch.models.article import Article
from agentic_news_watch.models.graph_state import create_initial_state
from tests.fake_llm import FakeModele, FakeModeleAgent, appel_outil


class FakeAgent:
    """Remplace l'agent par des articles fixes."""

    def __init__(self, recherche, textes=None):
        self.recherche = recherche
        self.textes = textes or {}

    def collecter(self, sujet, requete):
        return Collecte(self.recherche(requete), self.textes)


class Scenario(FakeModeleAgent):
    def __init__(self, *reponses, choix=()):
        super().__init__(*choix)
        self.reponses = iter(reponses)
        self.appels = []

    def with_structured_output(self, schema):
        modele = FakeModele(next(self.reponses))
        self.appels.append(modele.appels)
        return modele.with_structured_output(schema)


def decisions(*valeurs):
    return {
        "decisions": [{"numero": i, "pertinent": v} for i, v in enumerate(valeurs, 1)]
    }


def config(**options):
    return Settings(_env_file=None, execution_mode="mock", **options)


def test_graphe_mock_v2():
    modele = Scenario(
        decisions(True, True, True),
        {"puces": ["Assistant interne"]},
        {"puces": ["Tests bancaires"]},
        {"puces": ["Gouvernance"]},
        {"points": [{"texte": "Expérimentations", "sources": [1, 2, 3]}]},
        choix=[
            appel_outil("rechercher_actualites"),
            appel_outil("lire_article", url="https://example.com/banque-assistant-ia"),
        ],
    )
    graphe = creer_graphe(config(summary_prompt_version="v2"), modele)
    resultat = graphe.invoke(create_initial_state("IA générative en banque"))
    assert resultat["nombre_reformulations"] == 0
    assert resultat["message_insuffisance"] is None
    assert "usage interne" in modele.appels[1][0]
    assert len(resultat["resumes_generes"]) == 3
    for article in resultat["articles_pertinents"]:
        assert article.url in resultat["note_finale"]


def test_cumul_et_doublons():
    a, b, c = [
        Article(titre=t, url=f"https://example.com/{t}", resume=t * 250) for t in "abc"
    ]
    lots = {"sujet": [a, a, c], "suite": [a, b]}
    agent = FakeAgent(lots.__getitem__)
    modele = Scenario(
        decisions(True, False),
        {"requete": "suite"},
        decisions(True),
        {"texte": "A"},
        {"texte": "B"},
        {"points": [{"texte": "Synthèse", "sources": [1, 2]}]},
    )
    graphe = creer_graphe(config(min_relevant_articles=2), modele, agent)
    resultat = graphe.invoke(create_initial_state("sujet"))
    assert resultat["historique_requetes"] == ["sujet", "suite"]
    assert resultat["articles_recuperes"] == [a, c, b]
    assert [r.url for r in resultat["resumes_generes"]] == [a.url, b.url]


@pytest.mark.parametrize("limite", [0, 1, 2])
def test_limite_sans_resultat(limite):
    requetes = []

    def chercher(q):
        requetes.append(q)
        return []

    modele = Scenario({"requete": "suite"}, {"requete": "fin"})
    graphe = creer_graphe(
        config(max_reformulations=limite), modele, FakeAgent(chercher)
    )
    resultat = graphe.invoke(create_initial_state("sujet"))
    assert requetes == ["sujet", "suite", "fin"][: limite + 1]
    assert resultat["nombre_reformulations"] == limite
    assert "Sources insuffisantes" in resultat["note_finale"]
    assert "Aucun article" in resultat["note_finale"]


@pytest.mark.parametrize(
    ("textes", "attendu"),
    [
        ({}, "extrait court"),
        ({"https://example.com/a": "Texte complet lu"}, "Texte complet lu"),
    ],
)
def test_texte_utilise_et_note_partielle(textes, attendu):
    article = Article(titre="A", url="https://example.com/a", resume="extrait court")
    agent = FakeAgent(lambda q: [article], textes)
    modele = Scenario(
        decisions(True),
        {"texte": "Résumé"},
        {"points": [{"texte": "Note", "sources": [1]}]},
    )
    graphe = creer_graphe(config(max_reformulations=0), modele, agent)
    resultat = graphe.invoke(create_initial_state("sujet"))
    assert attendu in modele.appels[1][0]
    assert "Sources insuffisantes" in resultat["note_finale"]
    assert article.url in resultat["note_finale"]


def test_requete_repetee_arrete_la_recherche():
    requetes = []

    def chercher(q):
        requetes.append(q)
        return []

    graphe = creer_graphe(
        config(), Scenario({"requete": "Sujet !"}), FakeAgent(chercher)
    )
    resultat = graphe.invoke(create_initial_state("sujet"))
    assert requetes == ["sujet"]
    assert resultat["nombre_reformulations"] == 1
    assert "Sources insuffisantes" in resultat["note_finale"]
