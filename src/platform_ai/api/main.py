from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse, StreamingResponse
from pydantic import BaseModel, Field

from platform_ai.api.middleware import RequestLogMiddleware
from platform_ai.api.streaming import to_events
from platform_ai.core.config import Settings
from platform_ai.core.logging import configure_logging
from platform_ai.llm.client import OllamaClient
from platform_ai.llm.errors import (
    ContextTooLong,
    LLMError,
    LLMTimeout,
    LLMUnavailable,
    ModelNotFound,
)
from platform_ai.llm.fallback import (
    ChatResult,
    chat_with_fallback,
    stream_with_fallback,
)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    app.state.settings = Settings()
    configure_logging(app.state.settings.log_level)
    app.state.client = OllamaClient(app.state.settings)
    yield
    await app.state.client.close()


app = FastAPI(title="Enterprise AI Agent Platform", lifespan=lifespan)
app.add_middleware(RequestLogMiddleware)


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=8000)


@app.get("/health")
async def health(request: Request) -> dict:
    return {"ollama": await request.app.state.client.health()}


@app.post("/chat")
async def chat(body: ChatRequest, request: Request) -> ChatResult:
    state = request.app.state
    messages = [{"role": "user", "content": body.message}]
    return await chat_with_fallback(state.client, state.settings, messages)


@app.post("/chat/stream")
async def chat_stream(body: ChatRequest, request: Request) -> StreamingResponse:
    state = request.app.state
    messages = [{"role": "user", "content": body.message}]
    pieces = stream_with_fallback(state.client, state.settings, messages)
    # Waiting for the first piece means early errors still get a status code.
    first = await anext(pieces, None)
    if first is None:
        raise LLMUnavailable("The model returned an empty reply")
    return StreamingResponse(to_events(first, pieces), media_type="text/event-stream")


STATUS_CODES = {
    ModelNotFound: 404,
    ContextTooLong: 413,
    LLMUnavailable: 503,
    LLMTimeout: 504,
}


@app.exception_handler(LLMError)
async def handle_llm_error(request: Request, exc: LLMError) -> JSONResponse:
    status = STATUS_CODES.get(type(exc), 500)
    return JSONResponse(status_code=status, content={"error": str(exc)})


@app.get("/models")
async def models(request: Request) -> dict:
    return {"models": await request.app.state.client.list_models()}
