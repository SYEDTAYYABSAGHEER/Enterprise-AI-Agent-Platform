def estimate_tokens(text: str) -> int:
    return len(text) // 4 + 1


def estimate_messages(messages: list[dict]) -> int:
    total = 0
    for message in messages:
        total += estimate_tokens(message.get("content", ""))
    return total