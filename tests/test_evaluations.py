import json
import time
import uuid
from pathlib import Path

import pytest

pytest.importorskip("rouge_score", reason='pip install -e ".[evaluation]"')

from langsmith import Client  # noqa: E402
from langsmith.schemas import Example  # noqa: E402

from agentic_news_watch.config import Settings  # noqa: E402
from agentic_news_watch.tools.mock_search import (  # noqa: E402
    rechercher_actualites_mock,
)
from evaluations import mesures  # noqa: E402
from evaluations.donnees import CNN, RECHERCHES, charger, charger_sujets  # noqa: E402
from evaluations.evaluate_watch import evaluer_veille  # noqa: E402
from evaluations.evaluators import (  # noqa: E402
    agreger,
    calculer_cout,
    calculer_rouge,
    noter_veille,
    sources_valides,
)
from evaluations.langsmith_export import publier  # noqa: E402
from evaluations.mesures import (  # noqa: E402
    Configuration,
    LimiteurMesure,
    Moteur,
    completer,
    mesurer,
)
from tests.fake_llm import appel_outil  # noqa: E402
from tests.test_workflow import Scenario, decisions  # noqa: E402


def note(*urls: str) -> str:
    sources = "\n".join(f"{i}. Titre : <{url}>" for i, url in enumerate(urls, 1))
    return f"# Note\n\n- Point. [1]\n\n## Sources\n\n{sources}\n"


def resultat(contenu: str, urls: list[str]) -> dict:
    return {
        "erreur": None,
        "modele": "gemini-3.1-flash-lite",
        "note": contenu,
        "urls_recherche": urls,
        "latence": 2.0,
        "tokens_entree": 1000,
        "tokens_sortie": 100,
    }


def test_invented_source_lowers_the_rate() -> None:
    connues = ["https://a.fr/1", "https://a.fr/2"]

    assert sources_valides(note(*connues), connues) == 1.0
    assert sources_valides(note("https://a.fr/1", "https://faux.fr"), connues) == 0.5
    assert sources_valides("# Note\n\nAucun article.", connues) is None


def test_note_needs_three_distinct_sources() -> None:
    urls = [f"https://a.fr/{i}" for i in range(3)]

    assert noter_veille(resultat(note(*urls), urls))["au_moins_3_sources"] == 1.0
    doublon = note(urls[0], urls[0] + "/", urls[1])
    assert noter_veille(resultat(doublon, urls))["au_moins_3_sources"] == 0.0


def test_failed_runs_only_count_in_success_rate() -> None:
    urls = ["https://a.fr/1"]

    moyenne = agreger([noter_veille(resultat(note(*urls), urls)), {"reussite": 0.0}])

    assert moyenne["reussite"] == 0.5
    assert moyenne["sources_valides"] == 1.0
    assert moyenne["latence"] == 2.0


def test_rouge_and_cost() -> None:
    assert calculer_rouge("the cat sat", "the cat sat")["rougeL"] == 1.0
    assert calculer_rouge("the cat sat", "nothing shared")["rouge1"] == 0.0
    assert calculer_cout("gemini-3.1-flash-lite", 1_000_000, 1_000_000) == 1.75
    assert calculer_cout("inconnu", 1, 1) is None


def test_quota_wait_is_not_counted_as_latency() -> None:
    limiteur = LimiteurMesure(
        requests_per_second=5, check_every_n_seconds=0.01, max_bucket_size=1
    )

    with mesurer(limiteur) as mesure:
        limiteur.acquire()
        limiteur.acquire()
        time.sleep(0.05)

    assert limiteur.attente > 0.15
    assert 0.04 < mesure.valeurs["latence"] < 0.15


def test_only_missing_or_failed_items_are_run_again(tmp_path: Path) -> None:
    fichier = tmp_path / "config" / "veille.json"
    appels = []

    def produire(cle: str) -> dict:
        appels.append(cle)
        if cle == "b" and appels.count("b") == 1:
            raise RuntimeError("quota")
        return {"valeur": cle}

    premier = completer(fichier, ["a", "b"], produire)
    second = completer(fichier, ["a", "b"], produire)

    assert "quota" in premier["b"]["erreur"]
    assert second["b"] == {"erreur": None, "valeur": "b"}
    assert appels == ["a", "b", "b"]
    assert json.loads(fichier.read_text(encoding="utf-8")) == second


def test_watch_evaluation_uses_saved_searches(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(mesures, "RESULTATS", tmp_path)
    modele = Scenario(
        decisions(True, True, True, *[False] * 5),
        *[{"puces": ["Point"]}] * 3,
        {"points": [{"texte": "Synthèse", "sources": [1, 2, 3]}]},
        choix=[appel_outil("rechercher_actualites")],
    )
    moteur = Moteur(modele, LimiteurMesure(requests_per_second=1))

    resultats = evaluer_veille(
        Configuration("modele", "v2"),
        Settings(_env_file=None),
        moteur,
        ["cybersécurité"],
    )

    notes = noter_veille(resultats["cybersécurité"])
    assert notes["sources_valides"] == 1.0
    assert notes["au_moins_3_sources"] == 1.0
    assert (tmp_path / "modele_v2" / "veille.json").exists()


@pytest.mark.filterwarnings("ignore:.*upload_runs.*")
def test_langsmith_experiment_receives_metrics() -> None:
    urls = [f"https://a.fr/{i}" for i in range(3)]
    exemple = Example(
        id=uuid.uuid4(), dataset_id=uuid.uuid4(), inputs={"entree": "a"}, outputs={}
    )

    lignes = list(
        publier(
            Client(api_key="fausse-cle"),
            [exemple],
            "experience",
            {"a": resultat(note(*urls), urls)},
            noter_veille,
            envoyer=False,
        )
    )

    metriques = {r.key: r.score for r in lignes[0]["evaluation_results"]["results"]}
    assert metriques["sources_valides"] == 1.0
    assert metriques["au_moins_3_sources"] == 1.0
    assert metriques["tokens"] == 1100


def test_saved_data_is_complete() -> None:
    sujets = charger_sujets()
    fichiers = {charger(f)["sujet"]: f for f in RECHERCHES.glob("*.json")}

    assert len(set(sujets)) == 15
    assert set(fichiers) == set(sujets)
    for sujet, fichier in fichiers.items():
        assert len(rechercher_actualites_mock(sujet, fichier)) >= 3
    exemples = charger(CNN)
    assert len({e["id"] for e in exemples}) == 20
    assert all(e["article"] and e["reference"] for e in exemples)
