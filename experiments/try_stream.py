import asyncio

from platform_ai.core.config import Settings
from platform_ai.llm.client import OllamaClient


async def main() -> None:
    client = OllamaClient(Settings())
    try:
        async for text in client.stream_chat(
            [{"role": "user", "content": "Explain annual leave in two sentences."}]
        ):
            print(text, end="", flush=True)
        print()
    finally:
        await client.close()


asyncio.run(main())