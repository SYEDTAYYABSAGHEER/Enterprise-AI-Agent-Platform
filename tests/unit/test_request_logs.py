import pytest
import structlog
from fastapi.testclient import TestClient

from platform_ai.api import main
from platform_ai.llm.errors import LLMUnavailable


class FakeClient:
    error = None

    async def chat(self, messages, model):
        structlog.get_logger().info("inside_chat")
        if self.error:
            raise self.error
        return "Hello!"

    async def close(self):
        pass


@pytest.fixture
def fake():
    return FakeClient()


@pytest.fixture
def api(fake):
    with TestClient(main.app) as api:
        main.app.state.client = fake
        yield api
    structlog.reset_defaults()


def send(api, message="my salary is secret"):
    keep_id = structlog.contextvars.merge_contextvars
    with structlog.testing.capture_logs(processors=[keep_id]) as logs:
        response = api.post("/chat", json={"message": message})
    return response, logs


def test_every_log_line_has_the_id_the_user_received(api):
    response, logs = send(api)
    request_id = response.headers["X-Request-ID"]
    assert [entry["event"] for entry in logs] == ["inside_chat", "request"]
    assert all(entry["request_id"] == request_id for entry in logs)


def test_each_request_gets_its_own_id(api):
    first, _ = send(api)
    second, _ = send(api)
    assert first.headers["X-Request-ID"] != second.headers["X-Request-ID"]


def test_the_log_shows_what_happened(api, fake):
    fake.error = LLMUnavailable("down")
    _, logs = send(api)
    assert logs[-1]["path"] == "/chat"
    assert logs[-1]["status"] == 503
    assert logs[-1]["seconds"] >= 0


def test_message_text_is_never_logged(api):
    _, logs = send(api)
    assert "salary" not in str(logs)
