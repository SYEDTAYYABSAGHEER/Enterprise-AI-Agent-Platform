import pytest

from platform_ai.core.config import Settings
from platform_ai.llm.errors import LLMTimeout, LLMUnavailable, ModelNotFound
from platform_ai.llm.fallback import chat_with_fallback

SETTINGS = Settings(_env_file=None, default_model="main", fallback_model="backup")


class FakeClient:
    def __init__(self, error=None):
        self.error = error
        self.models = []

    async def chat(self, messages, model):
        self.models.append(model)
        if model == "main" and self.error:
            raise self.error
        return "Hello!"


async def test_main_model_is_used_when_it_works():
    client = FakeClient()
    result = await chat_with_fallback(client, SETTINGS, [])
    assert client.models == ["main"]
    assert result.fallback_used is False


@pytest.mark.parametrize("error", [ModelNotFound(), LLMTimeout()])
async def test_backup_is_used_when_main_model_fails(error):
    client = FakeClient(error)
    result = await chat_with_fallback(client, SETTINGS, [])
    assert client.models == ["main", "backup"]
    assert result.model == "backup"
    assert result.fallback_used is True


async def test_backup_is_not_tried_when_ollama_is_down():
    client = FakeClient(LLMUnavailable())
    with pytest.raises(LLMUnavailable):
        await chat_with_fallback(client, SETTINGS, [])
    assert client.models == ["main"]
