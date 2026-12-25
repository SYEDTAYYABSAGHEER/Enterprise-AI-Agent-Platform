import json

import httpx
import pytest
import respx

from platform_ai.core.config import Settings
from platform_ai.llm.client import OllamaClient
from platform_ai.llm.errors import LLMTimeout, LLMUnavailable, ModelNotFound

CHAT_URL = "http://localhost:11434/api/chat"
TAGS_URL = "http://localhost:11434/api/tags"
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


@respx.mock
async def test_list_models_returns_names(client):
    respx.get(TAGS_URL).respond(json={"models": [{"name": "llama3.2:3b"}]})
    assert await client.list_models() == ["llama3.2:3b"]


@respx.mock
async def test_health_is_true_when_ollama_answers(client):
    respx.get(TAGS_URL).respond(json={"models": []})
    assert await client.health() is True


@respx.mock
async def test_health_is_false_when_ollama_is_down(client):
    respx.get(TAGS_URL).mock(side_effect=httpx.ConnectError)
    assert await client.health() is False


HELLO = '{"message": {"content": "Hel"}}\n{"message": {"content": "lo"}}\n'
DONE = '{"message": {"content": ""}, "done": true}\n'


async def collect(client):
    return [text async for text in client.stream_chat(MESSAGES)]


@respx.mock
async def test_stream_yields_text_in_order(client):
    respx.post(CHAT_URL).respond(text=HELLO + DONE)
    assert await collect(client) == ["Hel", "lo"]


@respx.mock
@pytest.mark.parametrize("ending", ['{"error": "out of memory"}\n', ""])
async def test_broken_stream_raises(client, ending):
    respx.post(CHAT_URL).respond(text=HELLO + ending)
    with pytest.raises(LLMUnavailable):
        await collect(client)


@respx.mock
async def test_stream_with_missing_model(client):
    respx.post(CHAT_URL).respond(404)
    with pytest.raises(ModelNotFound):
        await collect(client)


@respx.mock
async def test_long_chats_are_trimmed_before_sending(client):
    route = respx.post(CHAT_URL).respond(text=DONE)
    long_chat = [{"role": "user", "content": "a" * 4000}] * 10

    await client.chat(long_chat)
    async for _ in client.stream_chat(long_chat):
        pass

    assert route.call_count == 2
    for call in route.calls:
        sent = json.loads(call.request.content)
        assert len(sent["messages"]) == 3
