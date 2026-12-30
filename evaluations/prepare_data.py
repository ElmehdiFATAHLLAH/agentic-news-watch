"""Sauvegarde les données utilisées par toutes les expériences."""

import argparse
import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from agentic_news_watch.config import Settings, get_settings
from agentic_news_watch.services.deduplication import normaliser_texte
from agentic_news_watch.tools.tavily_search import rechercher_actualites
from evaluations.donnees import CNN, DOSSIER, RECHERCHES, charger_sujets

RESULTATS_PAR_SUJET = 8
NOMBRE_ARTICLES_CNN = 20
GRAINE = 42


def ecrire(fichier: Path, contenu: object) -> None:
    fichier.parent.mkdir(parents=True, exist_ok=True)
    texte = json.dumps(contenu, ensure_ascii=False, indent=2)
    fichier.write_text(texte + "\n", encoding="utf-8", newline="\n")


def sauvegarder_recherches(settings: Settings) -> None:
    if settings.tavily_api_key is None:
        raise ValueError("La clé TAVILY_API_KEY est absente de la configuration.")
    cle = settings.tavily_api_key.get_secret_value()

    def sauvegarder(sujet: str) -> str:
        articles = rechercher_actualites(sujet, cle, RESULTATS_PAR_SUJET)
        nom = normaliser_texte(sujet).replace(" ", "-")
        contenu = {"sujet": sujet, "articles": [a.model_dump() for a in articles]}
        ecrire(RECHERCHES / f"{nom}.json", contenu)
        return f"{sujet} : {len(articles)} articles"

    with ThreadPoolExecutor(max_workers=4) as executeur:
        for ligne in executeur.map(sauvegarder, charger_sujets()):
            print(ligne)


def sauvegarder_cnn() -> None:
    from datasets import load_dataset

    flux = load_dataset(
        "abisee/cnn_dailymail", "3.0.0", split="test", streaming=True
    ).shuffle(seed=GRAINE, buffer_size=1000)
    echantillon = [
        {"id": x["id"], "article": x["article"], "reference": x["highlights"]}
        for x in flux.take(NOMBRE_ARTICLES_CNN)
    ]
    ecrire(CNN, echantillon)
    print(f"CNN/DailyMail : {len(echantillon)} articles")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("donnees", choices=["recherches", "cnn"], nargs="+")
    choix = parser.parse_args().donnees
    print(f"Dossier : {DOSSIER}")
    if "recherches" in choix:
        sauvegarder_recherches(get_settings())
    if "cnn" in choix:
        sauvegarder_cnn()
