from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request

from platform_ai.core.config import Settings
from platform_ai.llm.client import OllamaClient


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    app.state.settings = Settings()
    app.state.client = OllamaClient(app.state.settings)
    yield
    await app.state.client.close()


app = FastAPI(title="Enterprise AI Agent Platform", lifespan=lifespan)


@app.get("/health")
async def health(request: Request) -> dict:
    return {"ollama": await request.app.state.client.health()}