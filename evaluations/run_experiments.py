"""Compare deux modèles et deux prompts de résumé sur les mêmes données."""

import argparse
from concurrent.futures import ThreadPoolExecutor
from typing import Any

from agentic_news_watch.config import Settings, get_settings
from agentic_news_watch.services.tracing import creer_client_langsmith
from evaluations.donnees import CNN, RESULTATS, charger, charger_sujets
from evaluations.evaluate_summaries import evaluer_resumes
from evaluations.evaluate_watch import evaluer_veille
from evaluations.evaluators import agreger, noter_resume, noter_veille
from evaluations.langsmith_export import creer_dataset, publier
from evaluations.mesures import Configuration, creer_moteur

Resultats = dict[str, dict[str, Any]]

COLONNES_VEILLE = {
    "reussite": ("Notes produites", "pourcent"),
    "sources_valides": ("Sources valides", "pourcent"),
    "au_moins_3_sources": ("Au moins 3 sources", "pourcent"),
    "latence": ("Latence moyenne (s)", "nombre"),
    "latence_mediane": ("Latence médiane (s)", "nombre"),
    "tokens": ("Tokens", "entier"),
    "cout": ("Coût ($)", "cout"),
}
COLONNES_RESUMES = {
    "reussite": ("Résumés produits", "pourcent"),
    "rouge1": ("ROUGE-1", "score"),
    "rouge2": ("ROUGE-2", "score"),
    "rougeL": ("ROUGE-L", "score"),
    "mots": ("Mots", "entier"),
    "latence": ("Latence moyenne (s)", "nombre"),
    "tokens": ("Tokens", "entier"),
    "cout": ("Coût ($)", "cout"),
}
FORMATS = {
    "pourcent": "{:.0%}",
    "nombre": "{:.1f}",
    "entier": "{:.0f}",
    "score": "{:.3f}",
    "cout": "{:.5f}",
}


def experimenter(
    nom_modele: str,
    settings: Settings,
    par_minute: int,
    sujets: list[str],
    echantillon: list[dict[str, str]],
) -> list[tuple[Configuration, Resultats, Resultats]]:
    """Exécute les deux prompts avec un modèle."""
    moteur = creer_moteur(settings, nom_modele, par_minute)
    return [
        (
            config,
            evaluer_veille(config, settings, moteur, sujets),
            evaluer_resumes(config, settings, moteur, echantillon),
        )
        for config in (Configuration(nom_modele, "v1"), Configuration(nom_modele, "v2"))
    ]


def creer_tableau(
    colonnes: dict[str, tuple[str, str]],
    lignes: list[tuple[Configuration, dict[str, float | None]]],
) -> str:
    entetes = ["Modèle", "Prompt", *(titre for titre, _ in colonnes.values())]
    tableau = [f"| {' | '.join(entetes)} |", "|" + "---|" * len(entetes)]
    for config, valeurs in lignes:
        cellules = [config.modele, config.prompt]
        for nom, (_, forme) in colonnes.items():
            valeur = valeurs.get(nom)
            cellules.append("-" if valeur is None else FORMATS[forme].format(valeur))
        tableau.append(f"| {' | '.join(cellules)} |")
    return "\n".join(tableau)


def main() -> None:
    settings = get_settings()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--modele-a", default=settings.llm_model_a)
    parser.add_argument("--modele-b", default=settings.llm_model_b)
    parser.add_argument(
        "--appels-par-minute", type=int, default=settings.llm_requests_per_minute
    )
    parser.add_argument("--sujets", type=int, help="nombre de sujets à traiter")
    parser.add_argument("--articles", type=int, help="nombre d'articles CNN à traiter")
    parser.add_argument(
        "--langsmith", action="store_true", help="publie les expériences"
    )
    options = parser.parse_args()
    if not options.modele_a or not options.modele_b:
        parser.error("Deux modèles sont nécessaires (LLM_MODEL_A et LLM_MODEL_B).")
    if options.modele_a == options.modele_b:
        parser.error("Les deux modèles doivent être différents.")
    if options.appels_par_minute < 1:
        parser.error("--appels-par-minute doit être positif.")

    client = creer_client_langsmith(settings) if options.langsmith else None
    sujets = charger_sujets()[: options.sujets]
    echantillon = charger(CNN)[: options.articles]

    # Les quotas sont comptés par modèle.
    with ThreadPoolExecutor(max_workers=2) as executeur:
        series = executeur.map(
            lambda nom: experimenter(
                nom, settings, options.appels_par_minute, sujets, echantillon
            ),
            [options.modele_a, options.modele_b],
        )
        experiences = [experience for serie in series for experience in serie]

    veilles = [
        (c, agreger([noter_veille(r) for r in v.values()])) for c, v, _ in experiences
    ]
    resumes = [
        (c, agreger([noter_resume(r) for r in s.values()])) for c, _, s in experiences
    ]
    rapport = (
        f"## Veille ({len(sujets)} sujets)\n\n"
        f"{creer_tableau(COLONNES_VEILLE, veilles)}\n\n"
        f"## Résumés CNN/DailyMail ({len(echantillon)} articles)\n\n"
        f"{creer_tableau(COLONNES_RESUMES, resumes)}\n"
    )
    (RESULTATS / "tableaux.md").write_text(rapport, encoding="utf-8")
    print(f"\n{rapport}")

    if client is not None:
        cles_cnn = [exemple["id"] for exemple in echantillon]
        noms = (f"veille-{len(sujets)}-sujets", f"cnn-{len(cles_cnn)}-articles")
        creer_dataset(client, noms[0], sujets)
        creer_dataset(client, noms[1], cles_cnn)
        for config, veille, resume in experiences:
            publier(client, noms[0], config.nom, veille, noter_veille)
            publier(client, noms[1], config.nom, resume, noter_resume)


if __name__ == "__main__":
    main()
