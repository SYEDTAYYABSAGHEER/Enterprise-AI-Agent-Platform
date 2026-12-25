from platform_ai.llm.errors import ContextTooLong


def estimate_tokens(text: str) -> int:
    return len(text) // 4 + 1


def estimate_messages(messages: list[dict]) -> int:
    total = 0
    for message in messages:
        total += estimate_tokens(message.get("content", ""))
    return total


def fit_messages(messages: list[dict], limit: int) -> list[dict]:
    system = [m for m in messages if m["role"] == "system"]
    others = [m for m in messages if m["role"] != "system"]
    while estimate_messages(system + others) > limit:
        if len(others) <= 1:
            raise ContextTooLong("Your message is too long. Please shorten it.")
        others.pop(0)
    return system + others
