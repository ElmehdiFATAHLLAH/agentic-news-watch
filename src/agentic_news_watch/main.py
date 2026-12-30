from fastapi import FastAPI

app = FastAPI(
    title="Agentic News Watch",
    description="API de génération de notes de veille",
    version="0.1.0",
)


@app.get("/health")
def health_check() -> dict[str, str]:
    """Vérifie que l'API est disponible"""
    return {"status": "ok"}
