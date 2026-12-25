import json
from collections.abc import AsyncGenerator, AsyncIterator
from contextlib import aclosing

from platform_ai.llm.errors import LLMError
from platform_ai.llm.fallback import StreamPiece


def event(name: str, data: dict) -> str:
    """Format one server-sent event."""
    return f"event: {name}\ndata: {json.dumps(data, ensure_ascii=False)}\n\n"


async def to_events(
    first: StreamPiece, rest: AsyncGenerator[StreamPiece]
) -> AsyncIterator[str]:
    async with aclosing(rest):
        yield event(
            "start", {"model": first.model, "fallback_used": first.fallback_used}
        )
        yield event("token", {"text": first.text})
        try:
            async for piece in rest:
                yield event("token", {"text": piece.text})
        except LLMError as exc:
            # The status code was already sent, so report the error in the stream.
            yield event("error", {"error": str(exc)})
            return
        yield event("done", {})
