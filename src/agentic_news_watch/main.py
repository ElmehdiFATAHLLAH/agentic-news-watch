import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from agentic_news_watch.api.routes import router

logging.basicConfig(level=logging.INFO)
for nom in ("httpx", "httpx2"):
    logging.getLogger(nom).setLevel(logging.WARNING)

app = FastAPI(
    title="Agentic News Watch",
    description="API de génération de notes de veille",
    version="0.1.0",
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:8081"],
    allow_methods=["GET", "POST", "DELETE"],
    allow_headers=["X-API-Key", "Content-Type"],
)
app.include_router(router)


@app.get("/health")
def health_check() -> dict[str, str]:
    """Vérifie que l'API est disponible"""
    return {"status": "ok"}
