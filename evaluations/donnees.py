import json
from pathlib import Path
from typing import Any

DOSSIER = Path("data/evaluation")
SUJETS = DOSSIER / "watch_topics.json"
RECHERCHES = DOSSIER / "search_results"
CNN = DOSSIER / "cnn_dailymail_sample.json"
RESULTATS = Path("data/results")


def charger(fichier: Path) -> Any:
    return json.loads(fichier.read_text(encoding="utf-8"))


def charger_sujets() -> list[str]:
    return charger(SUJETS)
