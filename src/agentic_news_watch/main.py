import logging

from fastapi import FastAPI

from agentic_news_watch.api.routes import router

logging.basicConfig(level=logging.INFO)
for nom in ("httpx", "httpx2"):
    logging.getLogger(nom).setLevel(logging.WARNING)

app = FastAPI(
    title="Agentic News Watch",
    description="API de génération de notes de veille",
    version="0.1.0",
)
app.include_router(router)


@app.get("/health")
def health_check() -> dict[str, str]:
    """Vérifie que l'API est disponible"""
    return {"status": "ok"}
