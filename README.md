<p align="center">
  <img src="docs/images/icone.webp" width="88" alt="Icône de l'application">
</p>

<h1 align="center">Agentic News Watch</h1>

<p align="center">
  Donnez un sujet et recevez une note de veille en français,<br>
  rédigée à partir des articles de la semaine, avec ses sources.
</p>

<p align="center">
  <a href="#application">Application</a> &nbsp;&nbsp;&nbsp;
  <a href="#fonctionnement">Fonctionnement</a> &nbsp;&nbsp;&nbsp;
  <a href="#architecture">Architecture</a> &nbsp;&nbsp;&nbsp;
  <a href="#résultats-mesurés">Résultats</a> &nbsp;&nbsp;&nbsp;
  <a href="#installation">Installation</a> &nbsp;&nbsp;&nbsp;
  <a href="#api">API</a>
</p>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/images/accueil-sombre.webp">
  <img src="docs/images/accueil-clair.webp" alt="Trois écrans de l'application : une note en cours de rédaction, une note terminée et la liste des notes">
</picture>

## Application

L'application fonctionne sur iPhone, Android et dans le navigateur. Elle suit le thème
clair ou sombre de l'appareil.

### Demander une note

Il suffit d'écrire un sujet : un marché, une technologie, un concurrent. L'écran montre
ensuite le nombre d'articles trouvés et retenus, puis les sites déjà résumés. La rédaction
continue sur le serveur si l'application est fermée.

![Choix du sujet et suivi de la rédaction, en thème clair et en thème sombre](docs/images/rediger.webp)

### Lire et vérifier

Chaque paragraphe est suivi des sites qui l'appuient. Toucher un site affiche le titre et
un extrait de l'article, puis ouvre la page d'origine. Une note terminée reste sur
l'appareil et peut être partagée avec la liste de ses sources.

![Note terminée et fiche d'une source, en thème clair et en thème sombre](docs/images/lire.webp)

## Fonctionnement

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/images/etapes-sombre.webp">
  <img src="docs/images/etapes-clair.webp" alt="Recherche, tri, résumé puis rédaction. Avec moins de trois articles retenus, la recherche recommence deux fois au maximum.">
</picture>

1. **Recherche.** Un agent cherche les articles de la semaine avec Tavily. Il lit en
   entier ceux dont l'extrait est trop court, trois au maximum par recherche.
2. **Tri.** Les doublons sont retirés, puis Gemini écarte les articles hors sujet. S'il en
   reste moins de trois, la requête est reformulée et la recherche recommence, deux fois
   au maximum.
3. **Résumé.** Chaque article retenu est résumé séparément et reste lié à son adresse.
4. **Rédaction.** Gemini rédige la note à partir des résumés. Il cite les sources par
   numéro et le code ajoute les adresses, ce qui empêche d'inventer un lien.

Si les articles manquent, la note le signale.

## Architecture

L'application appelle l'API, qui lance le workflow en arrière-plan. L'agent est la seule
partie qui accède à la recherche et aux sites web. Les choix techniques sont décrits dans
[docs/architecture.md](docs/architecture.md).

![L'application appelle l'API du serveur. Le workflow et l'agent utilisent Gemini, Tavily et les sites web. LangSmith reçoit les traces.](docs/images/architecture.webp)

### Graphe LangGraph

Une requête déjà utilisée ne relance pas la recherche : la note est rédigée avec les
articles trouvés.

![Rechercher, filtrer, résumer puis rédiger. Avec moins de trois articles, le graphe reformule la requête et recommence deux fois au maximum.](docs/images/langgraph.webp)

### Déroulement d'une note

L'application reçoit un numéro de suivi, puis demande l'avancement jusqu'à ce que la note
soit prête.

![Échanges entre l'application, l'API, le workflow, Gemini, Tavily et les sites pendant la rédaction d'une note](docs/images/sequence.webp)

## Résultats mesurés

Quatre configurations, avec deux modèles et deux prompts, ont été comparées sur les mêmes
15 sujets.

| Mesure | Résultat |
|---|---|
| Notes produites | 100 % |
| Sources citées présentes dans la recherche | 100 % |
| Notes avec au moins trois sources | 100 % |
| Sources citées par note | 7 en moyenne |
| Durée médiane, sans l'attente due au quota | 10 à 31 secondes selon la configuration |
| Coût par note | 0,005 à 0,007 $ selon la configuration |

La recherche peut renvoyer des blogs ou des réseaux sociaux : une source réelle n'est pas
toujours une source fiable. Le protocole, les tableaux et les limites sont dans
[docs/resultats.md](docs/resultats.md).

## Technologies

| Partie | Outils |
|---|---|
| Application | React Native, Expo |
| Serveur | Python 3.11, FastAPI, Pydantic |
| Agent et étapes | LangChain, LangGraph |
| Modèles et recherche | Gemini, Tavily |
| Suivi et évaluation | LangSmith, ROUGE |
| Déploiement | Docker, FastAPI Cloud, Render |

## Installation

- [Lancer l'application](#lancer-lapplication)
- [Lancer le serveur](#lancer-le-serveur)
- [API](#api)
- [Tests](#tests)
- [Modèle de secours](#modèle-de-secours)
- [Suivi avec LangSmith](#suivi-avec-langsmith)
- [Évaluation](#évaluation)
- [Docker](#docker)
- [Déploiement sur FastAPI Cloud](#déploiement-sur-fastapi-cloud)
- [Déploiement sur Render](#déploiement-sur-render)

```bash
git clone https://github.com/ElmehdiFATAHLLAH/agentic-news-watch.git
cd agentic-news-watch
```

### Lancer l'application

Node.js 22 est nécessaire, ainsi qu'Expo Go sur le téléphone.

```bash
cd mobile
npm install
cp .env.example .env
npm start
```

Scanner le QR code avec Expo Go, ou ouvrir `http://localhost:8081` dans le navigateur.
Saisir ensuite la clé `API_ACCESS_KEY` du serveur.

Le fichier `.env` contient l'adresse du serveur en ligne. Sans lui, l'application demande
aussi cette adresse. L'utilisation avec un serveur local est expliquée dans
[mobile/README.md](mobile/README.md).

### Lancer le serveur

Python 3.11 est nécessaire. Sous Windows (PowerShell), depuis le dossier du projet :

```powershell
py -3.11 -m venv .venv
.venv\Scripts\python -m pip install -e ".[dev]"
copy .env.example .env
```

Sous Linux ou macOS :

```bash
python3.11 -m venv .venv
.venv/bin/python -m pip install -e ".[dev]"
cp .env.example .env
```

Remplir ensuite `.env` :

| Variable | Valeur |
|---|---|
| `EXECUTION_MODE` | `real` pour de vraies recherches, `mock` pour les données sauvegardées |
| `GOOGLE_API_KEY` | Clé créée dans Google AI Studio |
| `TAVILY_API_KEY` | Clé Tavily, inutile en mode `mock` |
| `LLM_MODEL_A` | Modèle Gemini, par exemple `gemini-3.5-flash-lite` |
| `LLM_REQUESTS_PER_MINUTE` | Limite d'appels du modèle, `0` pour aucune |
| `API_ACCESS_KEY` | Clé d'accès au choix, demandée par l'application et l'API |

Lancer le serveur :

```powershell
.venv\Scripts\python -m uvicorn agentic_news_watch.main:app
```

En mode `mock`, la recherche lit le fichier JSON de `data/mocks/search_results` dont le
sujet correspond. Gemini rédige toujours les textes, sa clé reste donc nécessaire.

Les appels réels consomment les quotas des fournisseurs. Pour limiter la lecture complète
à certains sites, ajouter par exemple `ALLOWED_ARTICLE_DOMAINS=["example.com"]`.

Le graphe peut aussi être appelé sans serveur :

```python
from agentic_news_watch.config import get_settings
from agentic_news_watch.graph.workflow import creer_graphe
from agentic_news_watch.models.graph_state import create_initial_state

graphe = creer_graphe(get_settings())
etat = graphe.invoke(create_initial_state("IA générative en banque"))
print(etat["note_finale"])
```

### API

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

### Tests

Les tests fonctionnent sans clé API ni Internet. Sous Windows :

```powershell
.venv\Scripts\python -m pytest
```

Sous Linux ou macOS :

```bash
.venv/bin/python -m pytest
```

Ajouter un chemin pour lancer un seul fichier, par exemple `tests/test_workflow.py` pour
les scénarios LangGraph avec un modèle simulé.

Pour l'application, depuis le dossier `mobile` :

```bash
npm run typecheck
npm test
```

### Modèle de secours

En mode réel, les routes de veille utilisent `LLM_MODEL_A` en premier. Pour
activer le secours, définir `LLM_MODEL_B` avec un autre modèle Gemini accessible
avec la même clé. Après les tentatives du client Gemini, une indisponibilité
du serveur ou un quota atteint déclenche la reprise de l'appel avec B. La veille continue alors avec B. La veille suivante repart de A.
Les deux modèles peuvent partager un quota.

Si les deux modèles échouent, l'application affiche un message de reprise.
Une recherche sans article pertinent ne déclenche aucun changement de modèle.
Avec `LANGSMITH_TRACING=true` et une clé LangSmith valide, les traces
« Tentative Gemini » indiquent le modèle et son rôle A ou B.
Les évaluations comparatives conservent leur modèle imposé.

### Suivi avec LangSmith

Remplir `LANGSMITH_API_KEY` et mettre `LANGSMITH_TRACING=true` dans `.env`. Chaque
appel à `POST /veille` apparaît alors dans le projet `LANGSMITH_PROJECT`, avec la
durée et les tokens de chaque étape. `LANGSMITH_ENDPOINT` doit correspondre au
serveur du compte, par exemple `https://eu.api.smith.langchain.com` pour l'Europe. Une
clé refusée n'empêche pas la note d'être produite.

### Évaluation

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

### Docker

Copier `.env.example` vers `.env`, remplir les clés, puis :

```bash
docker build -t agentic-news-watch .
docker run --rm -p 8000:8000 --env-file .env agentic-news-watch
```

L'image contient les données mock. Les clés sont lues au démarrage et ne sont pas
copiées dans l'image.

### Déploiement sur FastAPI Cloud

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

### Déploiement sur Render

[render.yaml](render.yaml) décrit le service. Ouvrir
[la page de création](https://render.com/deploy?repo=https://github.com/ElmehdiFATAHLLAH/agentic-news-watch),
coller les clés Gemini, Tavily et LangSmith, puis lancer le déploiement. Render crée
lui-même `API_ACCESS_KEY`, visible dans l'onglet Environment du service.

L'offre gratuite met le service en veille après 15 minutes sans requête. Le premier
appel suivant prend environ une minute. Render peut demander une carte bancaire pour
vérifier le compte, même avec l'offre gratuite.
