import pytest
from fastapi.testclient import TestClient

from platform_ai.api.main import app
from platform_ai.core.config import Settings
from platform_ai.llm.errors import LLMTimeout, LLMUnavailable, ModelNotFound


class FakeClient:
    """Streams the given items for each model; an exception item is raised."""

    def __init__(self, main, backup=()):
        self.replies = {"main": main, "backup": backup}

    async def stream_chat(self, messages, model):
        for item in self.replies[model]:
            if isinstance(item, Exception):
                raise item
            yield item

    async def close(self):
        pass


def stream(client):
    with TestClient(app) as api:
        app.state.client = client
        app.state.settings = Settings(
            _env_file=None, default_model="main", fallback_model="backup"
        )
        return api.post("/chat/stream", json={"message": "Hi"})


def test_stream_sends_start_tokens_and_done():
    response = stream(FakeClient(["Hel", "lo"]))
    assert response.status_code == 200
    assert response.text == (
        'event: start\ndata: {"model": "main", "fallback_used": false}\n\n'
        'event: token\ndata: {"text": "Hel"}\n\n'
        'event: token\ndata: {"text": "lo"}\n\n'
        "event: done\ndata: {}\n\n"
    )


def test_stream_falls_back_before_the_first_word():
    response = stream(FakeClient([ModelNotFound("missing")], ["Hello"]))
    assert '"model": "backup", "fallback_used": true' in response.text
    assert "Hello" in response.text


def test_stream_never_switches_model_in_the_middle():
    response = stream(FakeClient(["Hel", LLMTimeout("too slow")], ["Other answer"]))
    assert "Other answer" not in response.text
    assert 'event: error\ndata: {"error": "too slow"}' in response.text
    assert "event: done" not in response.text


@pytest.mark.parametrize(
    ("client", "status"),
    [
        (FakeClient([LLMUnavailable("down")]), 503),
        (FakeClient([]), 503),
        (FakeClient([ModelNotFound("a")], [ModelNotFound("b")]), 404),
    ],
)
def test_errors_before_the_first_word_use_a_status_code(client, status):
    assert stream(client).status_code == status
