from platform_ai.llm.context import estimate_messages, estimate_tokens, fit_messages


def test_estimate_tokens():
    assert estimate_tokens("") == 1
    assert estimate_tokens("a" * 40) == 11


def test_fit_messages():
    message = {"role": "user", "content": "a" * 40}
    assert fit_messages([], 100) == []
    assert fit_messages([message, message, message], 33) == [message, message, message]


def test_estimate_messages():
    message = {"role": "user", "content": "a" * 40}
    assert estimate_messages([]) == 0
    assert estimate_messages([message, message, message]) == 33
