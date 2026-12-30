# Agentic News Watch

Agentic News Watch est un système intelligent de veille d’actualités développé avec Python, LangChain, LangGraph et FastAPI.

Le projet recherche des articles récents, filtre les doublons et les contenus hors sujet, puis génère une note de veille concise accompagnée de ses sources.

> Le projet est actuellement en cours de développement.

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

Les tests fonctionnent sans clé API. Internet sert uniquement à l'installation.
