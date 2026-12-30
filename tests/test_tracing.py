import logging

import pytest
from langchain_core.runnables import RunnableLambda
from langsmith import Client
from langsmith.run_helpers import get_tracing_context

from agentic_news_watch.config import Settings
from agentic_news_watch.services import tracing
from agentic_news_watch.services.tracing import creer_client_langsmith, tracer


def config(**valeurs: object) -> Settings:
    return Settings(_env_file=None, **valeurs)


class FakeClient(Client):
    """Garde les exécutions au lieu de les envoyer."""

    def __init__(self) -> None:
        super().__init__(api_key="fausse-cle", auto_batch_tracing=False)
        self.executions: list[tuple[str, str | None]] = []

    def create_run(self, name, inputs, run_type, *, session_name=None, **kwargs):
        self.executions.append((name, session_name))

    def update_run(self, run_id, **kwargs):
        pass


def test_runs_are_sent_to_the_project(monkeypatch: pytest.MonkeyPatch) -> None:
    client = FakeClient()
    monkeypatch.setattr(tracing, "_client", lambda cle, serveur: client)
    settings = config(
        langsmith_tracing=True, langsmith_api_key="cle", langsmith_project="projet"
    )

    with tracer(settings):
        RunnableLambda(lambda x: x, name="etape").invoke(1)

    assert client.executions == [("etape", "projet")]


def test_tracing_is_off_by_default(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("LANGSMITH_TRACING", "true")

    with tracer(config(langsmith_tracing=False)):
        assert get_tracing_context()["enabled"] is False


def test_missing_key_disables_tracing(caplog: pytest.LogCaptureFixture) -> None:
    settings = config(langsmith_tracing=True, langsmith_api_key=None)

    with caplog.at_level(logging.WARNING), tracer(settings):
        assert get_tracing_context()["enabled"] is False

    assert "LANGSMITH_API_KEY" in caplog.text


def test_client_uses_the_configured_server() -> None:
    serveur = "https://aws.api.smith.langchain.com"

    client = creer_client_langsmith(
        config(langsmith_api_key="cle", langsmith_endpoint=serveur)
    )

    assert client.api_url == serveur
