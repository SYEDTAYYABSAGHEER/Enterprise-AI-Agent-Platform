import httpx

from platform_ai.core.config import Settings
from platform_ai.llm.errors import LLMTimeout, LLMUnavailable, ModelNotFound


class OllamaClient:
    def __init__(self, settings: Settings) -> None:
        self._settings = settings
        self._http = httpx.AsyncClient(
            base_url=settings.ollama_url,
            timeout=httpx.Timeout(
                settings.read_timeout, connect=settings.connect_timeout
            ),
        )

    async def close(self) -> None:
        await self._http.aclose()

    async def chat(self, messages: list[dict], model: str | None = None) -> str:
        model = model or self._settings.default_model
        payload = {
            "model": model,
            "messages": messages,
            "stream": False,
            "options": {"num_ctx": self._settings.num_ctx},
        }
        try:
            response = await self._http.post("/api/chat", json=payload)
        except httpx.TimeoutException as exc:
            raise LLMTimeout(f"{model} took too long to answer") from exc
        except httpx.TransportError as exc:
            raise LLMUnavailable(f"{model} is unavailable") from exc

        if response.status_code == 404:
            raise ModelNotFound(f"Model not found: {model}")
        if response.is_error:
            raise LLMUnavailable(f"{model} is unavailable")

        return response.json()["message"]["content"]

        return response.json()["message"]["content"]