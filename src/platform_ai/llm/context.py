def estimate_tokens(text: str) -> int:
    return len(text) // 4 + 1


def estimate_messages(messages: list[dict]) -> int:
    total = 0
    for message in messages:
        total += estimate_tokens(message.get("content", ""))
    return total


def fit_messages(messages: list[dict], limit: int) -> list[dict]:
    kept = list(messages)
    while estimate_messages(kept) > limit:
        kept.pop(0)
    return kept