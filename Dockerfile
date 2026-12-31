FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PORT=8000

WORKDIR /app

RUN addgroup --system appgroup \
    && adduser --system --ingroup appgroup appuser

COPY pyproject.toml README.md ./
COPY src/ ./src/
COPY data/mocks/ ./data/mocks/

RUN python -m pip install --upgrade pip \
    && python -m pip install .

USER appuser

EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=5s --start-period=20s \
    CMD ["python", "-c", "import httpx, os; httpx.get(f'http://localhost:{os.environ[\"PORT\"]}/health').raise_for_status()"]

CMD ["sh", "-c", "exec uvicorn agentic_news_watch.main:app --host 0.0.0.0 --port $PORT"]
