from collections.abc import Callable
from typing import Any

from langsmith import Client

Notation = Callable[[dict[str, Any]], dict[str, float | None]]


def creer_dataset(client: Client, nom: str, cles: list[str]) -> None:
    if client.has_dataset(dataset_name=nom):
        return
    dataset = client.create_dataset(nom)
    client.create_examples(
        dataset_id=dataset.id, examples=[{"inputs": {"entree": cle}} for cle in cles]
    )


def creer_evaluateur(noter: Notation) -> Callable[..., dict[str, Any]]:
    def metriques(outputs: dict[str, Any]) -> dict[str, Any]:
        notes = noter(outputs)
        return {
            "results": [
                {"key": nom, "score": valeur}
                for nom, valeur in notes.items()
                if valeur is not None
            ]
        }

    return metriques


def publier(
    client: Client,
    dataset: Any,
    experience: str,
    resultats: dict[str, dict[str, Any]],
    noter: Notation,
    envoyer: bool = True,
) -> Any:
    """Crée une expérience LangSmith à partir des résultats déjà calculés."""
    return client.evaluate(
        lambda inputs: resultats[inputs["entree"]],
        data=dataset,
        evaluators=[creer_evaluateur(noter)],
        experiment_prefix=experience,
        upload_runs=envoyer,
    )
