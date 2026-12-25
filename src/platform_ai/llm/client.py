import json
from collections.abc import AsyncIterator

import httpx
import structlog

from platform_ai.core.config import Settings
from platform_ai.llm.context import fit_messages
from platform_ai.llm.errors import LLMError, LLMTimeout, LLMUnavailable, ModelNotFound

log = structlog.get_logger()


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

    def _fit(self, messages: list[dict]) -> list[dict]:
        limit = self._settings.num_ctx - self._settings.reply_tokens
        kept = fit_messages(messages, limit)
        dropped = len(messages) - len(kept)
        if dropped:
            log.warning("old_messages_dropped", dropped=dropped, kept=len(kept))
        return kept

    def _log_usage(self, model: str, data: dict) -> None:
        """Log speed and token counts, never the message text."""
        log.info(
            "llm_call",
            model=model,
            prompt_tokens=data.get("prompt_eval_count"),
            output_tokens=data.get("eval_count"),
            seconds=round(data.get("total_duration", 0) / 1e9, 3),
        )

    async def _request(self, method: str, path: str, **kwargs) -> dict:
        try:
            response = await self._http.request(method, path, **kwargs)
        except httpx.TimeoutException as exc:
            raise LLMTimeout("Ollama took too long to answer") from exc
        except httpx.TransportError as exc:
            raise LLMUnavailable("Cannot reach Ollama") from exc

        if response.status_code == 404:
            raise ModelNotFound(f"Ollama returned 404: {response.text}")
        if response.is_error:
            raise LLMUnavailable(f"Ollama returned HTTP {response.status_code}")

        return response.json()

    async def chat(
        self,
        messages: list[dict],
        model: str | None = None,
        schema: dict | None = None,
    ) -> str:
        payload = {
            "model": model or self._settings.default_model,
            "messages": self._fit(messages),
            "stream": False,
            "options": {"num_ctx": self._settings.num_ctx},
        }
        if schema:
            payload["format"] = schema
            payload["options"]["temperature"] = 0
        data = await self._request("POST", "/api/chat", json=payload)
        self._log_usage(payload["model"], data)
        return data["message"]["content"]

    async def list_models(self) -> list[str]:
        data = await self._request("GET", "/api/tags")
        return [model["name"] for model in data["models"]]

    async def health(self) -> bool:
        try:
            await self.list_models()
        except LLMError:
            return False
        return True

    async def stream_chat(
        self, messages: list[dict], model: str | None = None
    ) -> AsyncIterator[str]:
        payload = {
            "model": model or self._settings.default_model,
            "messages": self._fit(messages),
            "stream": True,
            "options": {"num_ctx": self._settings.num_ctx},
        }
        try:
            async with self._http.stream("POST", "/api/chat", json=payload) as response:
                if response.status_code == 404:
                    raise ModelNotFound(f"{payload['model']} is not installed")
                if response.is_error:
                    raise LLMUnavailable(f"Ollama returned HTTP {response.status_code}")

                async for line in response.aiter_lines():
                    if not line:
                        continue
                    chunk = json.loads(line)
                    if "error" in chunk:
                        raise LLMUnavailable(chunk["error"])
                    if chunk["message"]["content"]:
                        yield chunk["message"]["content"]
                    if chunk.get("done"):
                        self._log_usage(payload["model"], chunk)
                        return
        except httpx.TimeoutException as exc:
            raise LLMTimeout("Ollama took too long to answer") from exc
        except httpx.TransportError as exc:
            raise LLMUnavailable("Cannot reach Ollama") from exc

        raise LLMUnavailable("The reply stopped before it was finished")
