# Architecture technique — Agentic News Watch

## 1. Analyse des exigences

### 1.1 Objectif métier

Agentic News Watch a pour objectif d’automatiser la veille hebdomadaire d’une entreprise sur un sujet précis ou sur un concurrent. L’application recherche des articles récents, supprime les doublons et écarte les contenus qui ne sont pas pertinents. Elle synthétise ensuite les informations retenues afin de produire une note de veille concise, professionnelle et rédigée en français. Chaque information importante doit rester associée à sa source afin de garantir la traçabilité et d’éviter l’invention de références.

### 1.2 Fonctionnalités principales

L’application doit assurer les fonctionnalités suivantes :

- recevoir un sujet de veille fourni par l’utilisateur ;
- rechercher des articles récents avec Tavily ou des flux RSS ;
- lire le contenu complet d’un article lorsque son extrait est insuffisant ;
- supprimer les doublons à partir des URL et des titres normalisés ;
- évaluer la pertinence des articles par rapport au sujet initial ;
- reformuler la requête lorsqu’il y a moins de trois articles pertinents ;
- limiter le nombre de reformulations à deux afin d’éviter les boucles infinies ;
- résumer les articles retenus en conservant leurs sources ;
- produire une note de veille concise et professionnelle en français ;
- exposer la génération de la note avec un endpoint FastAPI protégé par une clé API ;
- proposer un mode mock reproductible sans appel aux services externes ;
- tracer et évaluer les exécutions avec LangSmith ;
- comparer deux modèles et deux versions du prompt de résumé ;
- exécuter des tests automatisés avec Pytest ;
- permettre le déploiement de l’application avec Docker.

### 1.3 Contraintes techniques

Le projet doit respecter les contraintes suivantes :

- utiliser Python avec des annotations de types ;
- valider les données avec Pydantic ;
- utiliser LangChain pour les modèles, les prompts et les outils ;
- utiliser LangGraph pour orchestrer le workflow ;
- utiliser LangSmith pour tracer et évaluer les exécutions ;
- proposer un mode réel et un mode mock ;
- rendre les tests indépendants des API externes ;
- ne jamais enregistrer les véritables clés API dans Git ;
- gérer les erreurs des services externes ;
- utiliser le logging pour suivre l’exécution ;
- conserver les articles pertinents entre les recherches successives ;
- limiter le processus à deux reformulations après la recherche initiale ;
- ne jamais inventer une information ou une source ;
- conserver une architecture modulaire, maintenable et documentée.

### 1.4 Éléments hors périmètre

Les éléments suivants ne seront pas ajoutés dans la première version :

- système multi-agent complexe ;
- base de données vectorielle ;
- orchestration avec Airflow ;
- dashboard graphique ;
- système de notifications ;
- détection avancée des tendances ;
- application frontend.

## 2. Choix d’architecture

Le projet suivra une architecture modulaire organisée par responsabilité.

Les principales couches seront :

1. **Configuration**  
   Charge et valide les variables d’environnement.

2. **Modèles de données**  
   Définit les structures Pydantic et l’état partagé du graphe.

3. **Outils**  
   Recherche les actualités et récupère le contenu des articles.

4. **Services métier**  
   Contient la suppression des doublons, le filtrage, le résumé et la rédaction.

5. **Agent**  
   Choisit dynamiquement entre la recherche d’articles et la lecture d’un article.

6. **Workflow**  
   Orchestre les étapes avec LangGraph et contrôle les transitions.

7. **API**  
   Expose le workflow avec FastAPI et protège l’accès avec une clé API.

8. **Évaluation**  
   Exécute les expériences et calcule les métriques.

9. **Tests**  
   Vérifie les fonctions déterministes, le workflow et l’API en mode mock.

Cette séparation permet de tester chaque composant indépendamment et évite de placer toute la logique dans un seul fichier.

## 3. Arborescence du projet

```text
agentic-news-watch/
├── src/
│   └── agentic_news_watch/
│       ├── __init__.py
│       ├── main.py
│       ├── config.py
│       │
│       ├── models/
│       │   ├── __init__.py
│       │   ├── article.py
│       │   ├── graph_state.py
│       │   ├── resume.py
│       │   └── api.py
│       │
│       ├── tools/
│       │   ├── __init__.py
│       │   ├── tavily_search.py
│       │   ├── article_reader.py
│       │   ├── mock_search.py
│       │   ├── mock_reader.py
│       │   └── selection.py
│       │
│       ├── prompts/
│       │   ├── __init__.py
│       │   ├── agent.py
│       │   ├── relevance.py
│       │   ├── reformulation.py
│       │   ├── summary_v1.py
│       │   ├── summary_v2.py
│       │   └── report.py
│       │
│       ├── services/
│       │   ├── __init__.py
│       │   ├── deduplication.py
│       │   ├── llm.py
│       │   ├── relevance.py
│       │   ├── reformulation.py
│       │   ├── summarization.py
│       │   ├── suivi.py
│       │   ├── tracing.py
│       │   └── report_writer.py
│       │
│       ├── agents/
│       │   ├── __init__.py
│       │   └── news_agent.py
│       │
│       ├── graph/
│       │   ├── __init__.py
│       │   ├── nodes.py
│       │   ├── routing.py
│       │   └── workflow.py
│       │
│       └── api/
│           ├── __init__.py
│           ├── dependencies.py
│           └── routes.py
│
├── data/
│   ├── mocks/
│   │   ├── search_results/
│   │   └── article_contents/
│   ├── evaluation/
│   │   ├── watch_topics.json
│   │   ├── search_results/
│   │   └── cnn_dailymail_sample.json
│   └── results/
│
├── evaluations/
│   ├── donnees.py
│   ├── prepare_data.py
│   ├── mesures.py
│   ├── evaluate_watch.py
│   ├── evaluate_summaries.py
│   ├── evaluators.py
│   ├── langsmith_export.py
│   └── run_experiments.py
│
├── tests/
│   ├── __init__.py
│   ├── conftest.py
│   ├── test_mock_search.py
│   ├── test_deduplication.py
│   ├── test_relevance.py
│   ├── test_reformulation_loop.py
│   └── test_api.py
│
├── docs/
│   ├── architecture.md
│   └── resultats.md
│
├── .dockerignore
├── .env.example
├── .gitignore
├── Dockerfile
├── pyproject.toml
├── README.md
└── pytest.ini
```

L’arborescence pourra évoluer si un besoin justifié apparaît pendant le développement.

## 4. Rôle des composants

### 4.1 `config.py`

Ce fichier centralise la configuration de l’application :

- clés des fournisseurs LLM ;
- clé Tavily ;
- configuration LangSmith ;
- clé d’accès à l’API FastAPI ;
- choix du modèle ;
- choix du prompt ;
- activation du mode réel ou mock ;
- limites de taille et nombre maximal de reformulations.

### 4.2 `models/`

Ce package contient les modèles de données.

- `article.py` : modèle Pydantic `Article`.
- `graph_state.py` : structure de l’état partagé entre les nœuds LangGraph.
- `resume.py` : résumé d’un article lié à son URL.
- `api.py` : modèles des requêtes et réponses FastAPI.

Le modèle `Article` contiendra au minimum :

- `titre: str` ;
- `url: str` ;
- `resume: str` ;
- `pertinent: bool`.

L’état du graphe devra conserver :

- le sujet initial ;
- la requête de recherche actuelle ;
- les articles récupérés ;
- les articles pertinents ;
- le nombre de reformulations ;
- les résumés générés ;
- la note finale ;
- un éventuel message d’insuffisance de sources.

### 4.3 `tools/`

Ce package contient les outils utilisables par l’agent.

- `tavily_search.py` : recherche d’articles avec Tavily.
- `article_reader.py` : récupération et nettoyage du contenu d’un article.
- `mock_search.py` et `mock_reader.py` : versions hors ligne utilisant les fichiers JSON sauvegardés.
- `selection.py` : choix des outils réels ou mock selon la configuration.

Les outils réels et mock devront retourner des structures compatibles afin que le reste de l’application ne dépende pas du mode choisi.

### 4.4 `prompts/`

Ce package centralise tous les prompts afin d’éviter de les disperser dans la logique métier.

Il contient :

- le prompt de l’agent ;
- le prompt de filtrage de pertinence ;
- le prompt de reformulation ;
- le prompt de résumé libre V1 ;
- le prompt de résumé contraint V2 ;
- le prompt de rédaction de la note finale.

### 4.5 `services/`

Ce package contient la logique métier réutilisable.

- `deduplication.py` : normalisation des titres et suppression des doublons.
- `llm.py` : création du modèle Gemini et contrôle de ses réponses.
- `relevance.py` : classification structurée de la pertinence.
- `reformulation.py` : proposition d’une nouvelle requête.
- `summarization.py` : génération des résumés avec V1 ou V2.
- `report_writer.py` : rédaction de la note finale.
- `tracing.py` : envoi des exécutions à LangSmith.

La déduplication doit rester déterministe et ne doit pas dépendre d’un LLM.

Le modèle cite les sources par numéro. Les URL sont ajoutées par le code.

### 4.6 `agents/`

`news_agent.py` contient l’agent LangChain qui choisit entre :

- rechercher des actualités ;
- lire le contenu complet d’un article.

L’agent prend les décisions liées aux outils. Il ne contrôle pas les étapes générales du workflow.

Il lance une seule recherche par requête et lit trois articles au maximum. Il ne peut lire que les URL trouvées par la recherche.

### 4.7 `graph/`

Ce package contient l’orchestration LangGraph.

- `nodes.py` : fonctions exécutées dans chaque nœud.
- `routing.py` : conditions déterminant la prochaine étape.
- `workflow.py` : construction et compilation du graphe.

Le graphe décide de l’ordre des étapes et du moment où le processus doit s’arrêter.

### 4.8 `api/`

Ce package expose l’application avec FastAPI.

- `routes.py` : endpoint `POST /veille`.
- `dependencies.py` : validation de la clé API.
- `main.py` : création et démarrage de l’application FastAPI.

### 4.9 `evaluations/`

Ce dossier contient les scripts utilisés pour :

- évaluer la validité des sources ;
- calculer le nombre de sources distinctes ;
- calculer les métriques ROUGE ;
- exécuter les quatre configurations expérimentales ;
- comparer la latence, les tokens et le coût.

### 4.10 `tests/`

Les tests utiliseront les données mock et des réponses LLM simulées. Ils ne devront pas dépendre d’Internet ni consommer de quotas d’API.

## 5. Dépendances Python

### 5.1 Dépendances principales

Les dépendances envisagées sont :

- `pydantic` : validation des données ;
- `pydantic-settings` : gestion des variables d’environnement ;
- `langchain` : composants LLM, prompts et outils ;
- `langgraph` : orchestration du workflow ;
- `langsmith` : traçage et évaluation ;
- `langchain-google-genai` : intégration des modèles Gemini ;
- `tavily-python` : recherche d’actualités avec Tavily ;
- `fastapi` : création de l’API REST ;
- `uvicorn` : serveur ASGI ;
- `httpx` : requêtes HTTP et tests FastAPI ;
- `beautifulsoup4` : extraction et nettoyage du contenu HTML ;
- `python-dotenv` : chargement éventuel du fichier `.env`.

### 5.2 Dépendances de développement et d’évaluation

Les dépendances de développement envisagées sont :

- `pytest` : tests automatisés ;
- `pytest-cov` : mesure de la couverture ;
- `ruff` : analyse statique et formatage ;
- `mypy` : vérification des types ;
- `datasets` : chargement de CNN/DailyMail ;
- `rouge-score` : calcul des métriques ROUGE.

Les versions compatibles seront vérifiées avant la création de `pyproject.toml`.

## 6. Workflow LangGraph

Le workflow prévu est le suivant :

```text
START
  |
  v
rechercher
  |
  v
filtrer
  |
  v
Nombre d’articles pertinents >= 3 ?
  |
  ├── OUI --> resumer --> rediger --> END
  |
  └── NON
       |
       v
Nombre de reformulations < 2 ?
       |
       ├── OUI --> reformuler --> rechercher
       |
       └── NON --> resumer les sources disponibles
                   et signaler l’insuffisance
                   --> rediger --> END
```

### Rôle des nœuds

#### `rechercher`

- confie à l’agent la recherche et la lecture des articles trop courts ;
- utilise le mode réel ou mock selon la configuration ;
- ajoute les nouveaux résultats à l’état.

#### `filtrer`

- fusionne les nouveaux résultats avec les résultats précédents ;
- supprime les doublons par URL et titre normalisé ;
- évalue la pertinence avec une sortie structurée ;
- conserve les articles pertinents des recherches précédentes.

#### `reformuler`

- produit une nouvelle requête à partir du sujet initial ;
- évite de reproduire exactement une ancienne requête ;
- incrémente le compteur de reformulations ;
- passe directement au résumé si le modèle répète une ancienne requête.

#### `resumer`

- utilise le texte complet si l’agent a lu l’article, sinon l’extrait ;
- applique le prompt V1 ou V2 ;
- conserve l’URL associée à chaque résumé.

#### `rediger`

- produit la note finale en français ;
- utilise uniquement les informations disponibles ;
- conserve les URL des sources ;
- signale clairement une insuffisance de sources.

## 7. Stratégie de tests

Les tests doivent être reproductibles et fonctionner sans appel externe.

Les cinq tests obligatoires seront :

1. vérification de la recherche mock ;
2. vérification de la suppression des doublons ;
3. vérification du filtrage de pertinence ;
4. vérification de la boucle de reformulation et de sa limite ;
5. vérification de l’endpoint FastAPI et de sa réponse.

Des tests supplémentaires pourront vérifier :

- la normalisation des titres ;
- le rejet d’une clé API incorrecte ;
- la conservation des articles entre deux recherches ;
- l’arrêt lorsque trois sources sont disponibles ;
- le signalement d’une insuffisance de sources ;
- la présence exclusive de sources réellement récupérées.

## 8. Stratégie d’évaluation

### 8.1 Évaluation de la veille

Un dataset fixe de 15 sujets sera créé avant les expériences.

Les métriques principales seront :

- taux de sources citées présentes dans les résultats de recherche ;
- taux de sources valides ;
- taux de notes contenant au moins trois sources distinctes ;
- latence moyenne ;
- nombre moyen de tokens ;
- coût moyen par exécution, si les données sont disponibles.

### 8.2 Évaluation des résumés

Un échantillon fixe de 20 articles de CNN/DailyMail sera conservé pour toutes les configurations.

Les résumés générés seront comparés aux résumés de référence avec :

- ROUGE-1 ;
- ROUGE-2 ;
- ROUGE-L.

### 8.3 Configurations comparées

Les quatre expériences seront :

| Expérience | Modèle | Prompt |
|---|---|---|
| 1 | Modèle A | V1 libre |
| 2 | Modèle A | V2 contraint |
| 3 | Modèle B | V1 libre |
| 4 | Modèle B | V2 contraint |

Les quatre configurations utilisent exactement les mêmes sujets et données sauvegardées.

Les résumés de CNN/DailyMail sont générés en anglais, la langue des références. La latence ne compte pas l’attente imposée par le quota de l’API.

## 9. Sécurité et configuration

Les secrets seront chargés depuis les variables d’environnement.

Le fichier `.env` pourra notamment contenir :

- la clé du fournisseur LLM ;
- la clé Tavily ;
- la clé LangSmith ;
- la clé d’accès à l’API ;
- le mode d’exécution ;
- le nom du modèle sélectionné ;
- la version du prompt sélectionnée.

Le fichier `.env` sera exclu de Git. Seul `.env.example`, sans véritable secret, sera versionné.

L’endpoint `POST /veille` exigera une clé API transmise dans un en-tête HTTP.

## 10. Stratégie Git et GitHub

La branche `main` doit toujours représenter une version stable.

Chaque fonctionnalité sera développée dans une branche dédiée, par exemple :

- `docs/project-architecture` ;
- `chore/project-setup` ;
- `feature/data-models` ;
- `feature/mock-tools` ;
- `feature/article-filtering` ;
- `feature/langgraph-workflow` ;
- `feature/news-agent` ;
- `feature/fastapi-endpoint` ;
- `test/mock-workflow` ;
- `chore/docker` ;
- `docs/readme`.

Les commits suivront une convention claire :

- `feat:` pour une fonctionnalité ;
- `fix:` pour une correction ;
- `test:` pour des tests ;
- `docs:` pour la documentation ;
- `chore:` pour la configuration ou la maintenance ;
- `refactor:` pour une réorganisation sans changement fonctionnel.

Chaque branche sera poussée sur GitHub puis fusionnée dans `main` à travers une Pull Request.

## 11. Roadmap

### Phase 1 — Conception

- analyser les exigences ;
- valider l’architecture ;
- définir l’arborescence ;
- choisir les dépendances ;
- définir la stratégie Git.

### Phase 2 — Initialisation du projet

- créer l’environnement Python ;
- créer `pyproject.toml` ;
- configurer Ruff, Mypy et Pytest ;
- créer `.gitignore` et `.env.example` ;
- créer les packages Python.

### Phase 3 — Modèles et configuration

- créer le modèle `Article` ;
- créer l’état LangGraph ;
- créer les modèles FastAPI ;
- centraliser la configuration.

### Phase 4 — Outils et mode mock

- implémenter la recherche réelle ;
- implémenter la lecture d’article ;
- préparer les données JSON ;
- implémenter les outils mock ;
- tester les outils mock.

### Phase 5 — Filtrage

- normaliser les titres ;
- supprimer les doublons ;
- filtrer la pertinence avec un LLM ;
- tester les mécanismes de filtrage.

### Phase 6 — Prompts et résumé

- créer le prompt V1 ;
- créer le prompt V2 ;
- créer le prompt de reformulation ;
- créer le prompt de rédaction ;
- tester la conservation des sources.

### Phase 7 — Agent et LangGraph

- créer l’agent de sélection des outils ;
- créer les nœuds du graphe ;
- créer les règles de routage ;
- limiter les reformulations ;
- gérer l’insuffisance de sources ;
- tester le workflow complet en mode mock.

### Phase 8 — API FastAPI

- créer `POST /veille` ;
- protéger l’endpoint avec une clé API ;
- créer les modèles d’entrée et de sortie ;
- tester l’API.

### Phase 9 — LangSmith et évaluation

- activer le traçage ;
- préparer les 15 sujets ;
- préparer les 20 articles CNN/DailyMail ;
- créer les évaluateurs ;
- exécuter les quatre configurations ;
- produire les tableaux comparatifs.

### Phase 10 — Docker et documentation

- créer le `Dockerfile` ;
- créer `.dockerignore` ;
- tester le conteneur ;
- rédiger le `README.md` ;
- documenter la reproduction des expériences.

## 12. Critères de réussite

Le projet sera considéré comme fonctionnel lorsque :

- un sujet peut être envoyé à l’API ;
- le workflow recherche et filtre les articles ;
- les doublons sont supprimés ;
- le nombre de reformulations ne dépasse jamais deux ;
- les articles conservés restent disponibles entre les recherches ;
- la note finale est rédigée en français ;
- toutes les sources citées proviennent des résultats récupérés ;
- une insuffisance de sources est signalée sans invention ;
- le mode mock permet d’exécuter les tests sans Internet ;
- au moins cinq tests automatisés réussissent ;
- l’application peut être lancée avec Docker ;
- les quatre configurations expérimentales peuvent être comparées.
