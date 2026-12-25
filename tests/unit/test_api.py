import pytest
from fastapi.testclient import TestClient

from platform_ai.api.main import app
from platform_ai.llm.errors import (
    ContextTooLong,
    LLMTimeout,
    LLMUnavailable,
    ModelNotFound,
)


class FakeClient:
    error = None

    async def chat(self, messages, model):
        if self.error:
            raise self.error
        return "Hello!"

    async def health(self):
        return True

    async def list_models(self):
        return ["llama3.2:3b", "qwen3:1.7b"]

    async def close(self):
        pass


@pytest.fixture
def fake():
    return FakeClient()


@pytest.fixture
def api(fake):
    with TestClient(app) as api:
        app.state.client = fake
        yield api


def test_health(api):
    assert api.get("/health").json() == {"ollama": True}


def test_chat_returns_the_answer(api):
    response = api.post("/chat", json={"message": "Hi"})
    assert response.status_code == 200
    assert response.json()["text"] == "Hello!"
    assert response.json()["fallback_used"] is False


@pytest.mark.parametrize("message", ["", "a" * 8001])
def test_invalid_messages_are_refused(api, message):
    assert api.post("/chat", json={"message": message}).status_code == 422


@pytest.mark.parametrize(
    ("error", "status"),
    [
        (ModelNotFound("not installed"), 404),
        (ContextTooLong("too long"), 413),
        (LLMUnavailable("cannot reach"), 503),
        (LLMTimeout("too slow"), 504),
    ],
)
def test_model_errors_become_clear_responses(api, fake, error, status):
    fake.error = error
    response = api.post("/chat", json={"message": "Hi"})
    assert response.status_code == status
    assert response.json() == {"error": str(error)}


def test_models_lists_installed_models(api):
    assert api.get("/models").json() == {"models": ["llama3.2:3b", "qwen3:1.7b"]}
