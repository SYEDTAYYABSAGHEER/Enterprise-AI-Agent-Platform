import asyncio

from platform_ai.core.config import Settings
from platform_ai.llm.client import OllamaClient


async def main() -> None:
    client = OllamaClient(Settings())
    try:
        print(await client.chat([{"role": "user", "content": "Say hello."}]))
    finally:
        await client.close()


asyncio.run(main())