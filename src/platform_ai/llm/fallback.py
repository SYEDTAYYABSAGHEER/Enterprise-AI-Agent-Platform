from dataclasses import dataclass

import structlog

from platform_ai.core.config import Settings
from platform_ai.llm.client import OllamaClient
from platform_ai.llm.errors import LLMTimeout, ModelNotFound

log = structlog.get_logger()


@dataclass(frozen=True)
class ChatResult:
    text: str
    model: str
    fallback_used: bool


async def chat_with_fallback(
    client: OllamaClient, settings: Settings, messages: list[dict]
) -> ChatResult:
    try:
        text = await client.chat(messages, model=settings.default_model)
        return ChatResult(text, settings.default_model, fallback_used=False)
    except (ModelNotFound, LLMTimeout) as exc:
        log.warning("model_fallback", reason=type(exc).__name__)

    text = await client.chat(messages, model=settings.fallback_model)
    return ChatResult(text, settings.fallback_model, fallback_used=True)