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

Les tests fonctionnent sans clé API. Internet sert uniquement à l'installation.
