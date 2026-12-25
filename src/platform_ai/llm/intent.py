from typing import Literal

from pydantic import BaseModel

from platform_ai.llm.client import OllamaClient

PROMPT = """Classify the user's message into one intent.

greeting: hello, thanks, goodbye or other small talk
hr_policy: company rules and benefits that are the same for everyone
own_data: the user's personal records, using words like I, me or my
slack: reading, summarizing or sending Slack messages
other: anything else"""


class Intent(BaseModel):
    intent: Literal["greeting", "hr_policy", "own_data", "slack", "other"]


async def classify(client: OllamaClient, text: str) -> Intent:
    messages = [
        {"role": "system", "content": PROMPT},
        {"role": "user", "content": text},
    ]
    reply = await client.chat(messages, schema=Intent.model_json_schema())
    return Intent.model_validate_json(reply)
