import asyncio
import json
from pathlib import Path

from platform_ai.core.config import Settings
from platform_ai.llm.client import OllamaClient
from platform_ai.llm.intent import classify

LINES = Path("evals/intents.jsonl").read_text(encoding="utf-8").splitlines()


async def main() -> None:
    client = OllamaClient(Settings())
    rows = [json.loads(line) for line in LINES if line]
    correct = 0
    for row in rows:
        answer = (await classify(client, row["text"])).intent
        if answer == row["intent"]:
            correct += 1
        else:
            print(f"WRONG: {row['text']} -> {answer}, expected {row['intent']}")
    print(f"Score: {correct} out of {len(rows)}")
    await client.close()


asyncio.run(main())