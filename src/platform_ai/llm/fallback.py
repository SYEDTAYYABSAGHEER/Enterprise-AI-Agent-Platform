from collections.abc import AsyncGenerator
from contextlib import aclosing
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


@dataclass(frozen=True)
class StreamPiece:
    text: str
    model: str
    fallback_used: bool


async def stream_with_fallback(
    client: OllamaClient, settings: Settings, messages: list[dict]
) -> AsyncGenerator[StreamPiece]:
    started = False
    try:
        async with aclosing(client.stream_chat(messages, settings.default_model)) as s:
            async for text in s:
                started = True
                yield StreamPiece(text, settings.default_model, fallback_used=False)
        return
    except (ModelNotFound, LLMTimeout) as exc:
        if started:
            raise  # never mix two models in one answer
        log.warning("model_fallback", reason=type(exc).__name__)

    async with aclosing(client.stream_chat(messages, settings.fallback_model)) as s:
        async for text in s:
            yield StreamPiece(text, settings.fallback_model, fallback_used=True)
