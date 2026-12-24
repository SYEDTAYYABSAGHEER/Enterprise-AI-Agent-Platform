import json

import httpx
import pytest
import respx

from platform_ai.core.config import Settings
from platform_ai.llm.client import OllamaClient
from platform_ai.llm.errors import LLMTimeout, LLMUnavailable, ModelNotFound

CHAT_URL = "http://localhost:11434/api/chat"
MESSAGES = [{"role": "user", "content": "Hi"}]


@pytest.fixture
async def client():
    client = OllamaClient(Settings(_env_file=None))
    yield client
    await client.close()


@respx.mock
async def test_chat_returns_the_reply(client):
    route = respx.post(CHAT_URL).respond(json={"message": {"content": "Hello!"}})

    assert await client.chat(MESSAGES) == "Hello!"

    sent = json.loads(route.calls.last.request.content)
    assert sent["model"] == "llama3.2:3b"
    assert sent["messages"] == MESSAGES


@respx.mock
@pytest.mark.parametrize(
    ("status", "expected"), [(404, ModelNotFound), (500, LLMUnavailable)]
)
async def test_http_errors_become_our_errors(client, status, expected):
    respx.post(CHAT_URL).respond(status)
    with pytest.raises(expected):
        await client.chat(MESSAGES)


@respx.mock
@pytest.mark.parametrize(
    ("failure", "expected"),
    [(httpx.ConnectError, LLMUnavailable), (httpx.ReadTimeout, LLMTimeout)],
)
async def test_network_errors_become_our_errors(client, failure, expected):
    respx.post(CHAT_URL).mock(side_effect=failure)
    with pytest.raises(expected):
        await client.chat(MESSAGES)