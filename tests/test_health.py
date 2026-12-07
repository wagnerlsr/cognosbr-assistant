import pytest
from fastapi.testclient import TestClient

from assistant.config import get_settings
from assistant.main import app

client = TestClient(app)


def test_health_deve_retornar_ok():
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.json() == {"status": "ok"}


@pytest.fixture
def sem_llm(monkeypatch):
    """Força o caminho stub (sem chave) para o teste não chamar a OpenAI de verdade."""
    monkeypatch.setenv("OPENAI_API_KEY", "")
    get_settings.cache_clear()
    yield
    get_settings.cache_clear()


def test_chat_deve_transmitir_eventos_sse(sem_llm):
    resp = client.post("/api/chat", json={"message": "Olá"})
    assert resp.status_code == 200
    assert resp.headers["content-type"].startswith("text/event-stream")
    corpo = resp.text
    assert "data:" in corpo
    assert '"type": "done"' in corpo
