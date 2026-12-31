# Agentic News Watch

Agentic News Watch est un système intelligent de veille d’actualités développé avec Python, LangChain, LangGraph et FastAPI.

Le projet recherche des articles récents, filtre les doublons et les contenus hors sujet, puis génère une note de veille concise accompagnée de ses sources.

## Fonctionnement

1. Un agent recherche les articles récents avec Tavily et lit en entier ceux dont
   l'extrait est trop court.
2. Les doublons sont retirés, puis Gemini écarte les articles hors sujet.
3. S'il reste moins de trois articles, la requête est reformulée, deux fois au maximum.
4. Chaque article retenu est résumé, puis la note est rédigée avec ses sources.

L'architecture est décrite dans [docs/architecture.md](docs/architecture.md).

## Lancer les tests

Python 3.11 est nécessaire. Sous Windows (PowerShell), depuis le dossier du projet :

```powershell
py -3.11 -m venv .venv
.venv\Scripts\python -m pip install -e ".[dev]"
.venv\Scripts\python -m pytest
```

Sous Linux ou macOS :

```bash
python3.11 -m venv .venv
.venv/bin/python -m pip install -e ".[dev]"
.venv/bin/python -m pytest
```

Pour lancer un seul fichier de tests sous Windows :

```powershell
.venv\Scripts\python -m pytest tests/test_deduplication.py
```

Les tests fonctionnent sans clé API. Internet sert uniquement à l'installation.

## Workflow LangGraph

Depuis la racine, lancer `python -m pytest tests/test_workflow.py` dans
l'environnement activé pour exécuter les scénarios hors ligne. En mode mock,
la recherche lit le fichier JSON de `data/mocks/search_results` dont le sujet
correspond. Les tests fournissent un modèle simulé à `creer_graphe`. Sans lui,
les textes sont générés par Gemini.

En mode réel, configurer `EXECUTION_MODE=real`, `TAVILY_API_KEY`,
`GOOGLE_API_KEY` et `LLM_MODEL_A` dans le fichier local `.env`.
Un agent lance la recherche et choisit les articles à lire en entier, trois au
maximum par recherche.
`ALLOWED_ARTICLE_DOMAINS=["example.com"]` limite la lecture à certains domaines.
Les appels réels consomment les quotas des fournisseurs, et
`LLM_REQUESTS_PER_MINUTE` limite le rythme des appels à Gemini.

```python
from agentic_news_watch.config import get_settings
from agentic_news_watch.graph.workflow import creer_graphe
from agentic_news_watch.models.graph_state import create_initial_state

graphe = creer_graphe(get_settings())
etat = graphe.invoke(create_initial_state("IA générative en banque"))
print(etat["note_finale"])
```

## API

Choisir une clé d'accès et la placer dans `API_ACCESS_KEY` du fichier `.env`, puis
lancer le serveur :

```powershell
.venv\Scripts\python -m uvicorn agentic_news_watch.main:app
```

Demander une note :

```bash
curl -X POST http://localhost:8000/veille \
  -H "X-API-Key: votre-cle" \
  -H "Content-Type: application/json" \
  -d '{"sujet": "cybersécurité"}'
```

La réponse contient la note en Markdown, les sources citées, le nombre de
reformulations et un message si les sources sont insuffisantes. La documentation
interactive est disponible sur `http://localhost:8000/docs`.

`POST /veille` répond quand la note est prête. Pour suivre les étapes, lancer la
veille en arrière-plan :

| Requête | Effet |
|---|---|
| `POST /veilles` | Lance une veille et retourne son `id` |
| `GET /veilles/{id}` | Donne l'étape en cours, puis la note dans `resultat` |
| `DELETE /veilles/{id}` | Arrête la veille |
| `GET /acces` | Vérifie la clé d'accès, répond 204 |

Deux veilles s'exécutent en même temps, les suivantes attendent. L'avancement est
gardé en mémoire et disparaît si le serveur redémarre.

| Code | Signification |
|---|---|
| 401 | Clé d'accès absente ou incorrecte |
| 404 | Veille inconnue ou effacée |
| 422 | Sujet vide ou trop long |
| 429 | Trop de veilles en cours |
| 502 | Échec de la recherche ou du modèle |
| 503 | Configuration du serveur incomplète |

## Suivi avec LangSmith

Remplir `LANGSMITH_API_KEY` et mettre `LANGSMITH_TRACING=true` dans `.env`. Chaque
appel à `POST /veille` apparaît alors dans le projet `LANGSMITH_PROJECT`, avec la
durée et les tokens de chaque étape. `LANGSMITH_ENDPOINT` doit correspondre au
serveur du compte, par exemple `https://eu.api.smith.langchain.com` pour l'Europe. Une clé refusée n'empêche pas la note d'être
produite.

## Évaluation

Les expériences comparent deux modèles et deux prompts de résumé, sur 15 sujets
et 20 articles de CNN/DailyMail. Les données sont sauvegardées dans
`data/evaluation`. Les quatre configurations utilisent donc les mêmes articles.
Les résultats sont présentés dans [docs/resultats.md](docs/resultats.md).

```powershell
.venv\Scripts\python -m pip install -e ".[dev,evaluation]"
.venv\Scripts\python -m evaluations.run_experiments --modele-a gemini-3.5-flash-lite --modele-b gemini-3.1-flash-lite --appels-par-minute 14
```

Les résultats sont écrits dans `data/results` après chaque sujet. En cas d'arrêt
ou d'erreur, relancer la commande calcule seulement ce qui manque. Supprimer ce
dossier pour tout recalculer.

- `--sujets 2 --articles 2` fait un essai court.
- `--langsmith` publie les quatre expériences dans LangSmith.

`python -m evaluations.prepare_data recherches cnn` remplace les données
sauvegardées par de nouvelles recherches.

## Modèle de secours

En mode réel, les routes de veille utilisent `LLM_MODEL_A` en premier. Pour
activer le secours, définir `LLM_MODEL_B` avec un autre modèle Gemini accessible
avec la même clé. Après les tentatives du client Gemini, une indisponibilité
du serveur, un quota atteint ou une erreur réseau déclenche la reprise de
l'appel avec B. La veille continue alors avec B. La veille suivante repart de A.
Les deux modèles peuvent partager un quota.

Si les deux modèles échouent, l'application affiche un message de reprise.
Une recherche sans article pertinent ne déclenche aucun changement de modèle.
Avec `LANGSMITH_TRACING=true` et une clé LangSmith valide, les traces
« Tentative Gemini » indiquent le modèle et son rôle A ou B.
Les évaluations comparatives conservent leur modèle imposé.

## Docker

Copier `.env.example` vers `.env`, remplir les clés, puis :

```bash
docker build -t agentic-news-watch .
docker run --rm -p 8000:8000 --env-file .env agentic-news-watch
```

L'image contient les données mock. Les clés sont lues au démarrage et ne sont pas
copiées dans l'image.

## Déploiement sur FastAPI Cloud

L'API est en ligne sur <https://agentic-news-watch.fastapicloud.dev/docs>. L'offre
gratuite ne demande pas de carte bancaire. Le point d'entrée est défini dans
`pyproject.toml` et [.fastapicloudignore](.fastapicloudignore) liste les fichiers à ne
pas envoyer.

```powershell
.venv\Scripts\fastapi login
.venv\Scripts\fastapi deploy
```

Ajouter ensuite `GOOGLE_API_KEY`, `TAVILY_API_KEY` et `API_ACCESS_KEY` comme secrets
dans le tableau de bord, avec `EXECUTION_MODE=real` et les réglages de modèle de
[render.yaml](render.yaml).

L'hébergeur coupe les requêtes trop longues avec une erreur 524. Utiliser
`POST /veilles` plutôt que `POST /veille`.

## Déploiement sur Render

[render.yaml](render.yaml) décrit le service. Ouvrir
[la page de création](https://render.com/deploy?repo=https://github.com/ElmehdiFATAHLLAH/agentic-news-watch),
coller les clés Gemini, Tavily et LangSmith, puis lancer le déploiement. Render crée
lui-même `API_ACCESS_KEY`, visible dans l'onglet Environment du service.

L'offre gratuite met le service en veille après 15 minutes sans requête. Le premier
appel suivant prend environ une minute. Render peut demander une carte bancaire pour
vérifier le compte, même avec l'offre gratuite.
