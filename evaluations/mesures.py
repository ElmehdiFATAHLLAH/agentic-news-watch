import json
import time
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Literal

from langchain_core.callbacks import get_usage_metadata_callback
from langchain_core.language_models import BaseChatModel
from langchain_core.rate_limiters import InMemoryRateLimiter

from agentic_news_watch.config import Settings
from agentic_news_watch.services.llm import creer_modele
from evaluations.donnees import RESULTATS, charger


@dataclass(frozen=True)
class Configuration:
    """Une expérience : un modèle et une version du prompt de résumé."""

    modele: str
    prompt: Literal["v1", "v2"]

    @property
    def nom(self) -> str:
        return f"{self.modele}_{self.prompt}"


class LimiteurMesure(InMemoryRateLimiter):
    """Limite les appels et retient le temps d'attente imposé."""

    attente = 0.0

    def acquire(self, *, blocking: bool = True) -> bool:
        debut = time.perf_counter()
        try:
            return super().acquire(blocking=blocking)
        finally:
            self.attente += time.perf_counter() - debut


@dataclass
class Moteur:
    """Modèle et limiteur partagés par les expériences d'un même modèle."""

    modele: BaseChatModel
    limiteur: LimiteurMesure


def creer_moteur(settings: Settings, nom: str, par_minute: int) -> Moteur:
    limiteur = LimiteurMesure(
        requests_per_second=par_minute / 60,
        check_every_n_seconds=0.05,
        max_bucket_size=1,
    )
    modele = creer_modele(settings, nom)
    modele.rate_limiter = limiteur
    return Moteur(modele, limiteur)


@dataclass
class Mesure:
    valeurs: dict[str, Any] = field(default_factory=dict)


@contextmanager
def mesurer(limiteur: LimiteurMesure) -> Iterator[Mesure]:
    """Mesure les tokens et la latence, sans l'attente due au quota."""
    mesure = Mesure()
    attente = limiteur.attente
    debut = time.perf_counter()
    with get_usage_metadata_callback() as usage:
        yield mesure
    duree = time.perf_counter() - debut - (limiteur.attente - attente)
    compteurs = usage.usage_metadata.values()
    mesure.valeurs = {
        "latence": round(duree, 3),
        "tokens_entree": sum(c["input_tokens"] for c in compteurs),
        "tokens_sortie": sum(c["output_tokens"] for c in compteurs),
    }


def completer(
    fichier: Path,
    cles: list[str],
    produire: Callable[[str], dict[str, Any]],
) -> dict[str, dict[str, Any]]:
    """Calcule les résultats manquants ou en erreur et sauvegarde chaque résultat."""
    resultats = charger(fichier) if fichier.exists() else {}
    fichier.parent.mkdir(parents=True, exist_ok=True)
    for cle in cles:
        if cle in resultats and not resultats[cle]["erreur"]:
            continue
        try:
            resultats[cle] = {"erreur": None, **produire(cle)}
        except Exception as erreur:
            cause = erreur.__cause__ or erreur
            resultats[cle] = {"erreur": f"{type(cause).__name__} : {cause}"[:500]}
        etat = resultats[cle]["erreur"] or "ok"
        print(f"{fichier.parent.name} | {fichier.stem} | {cle[:40]} | {etat[:90]}")
        texte = json.dumps(resultats, ensure_ascii=False, indent=2)
        fichier.write_text(texte, encoding="utf-8")
    return {cle: resultats[cle] for cle in cles}


def fichier_resultats(config: Configuration, nom: str) -> Path:
    return RESULTATS / config.nom / f"{nom}.json"
