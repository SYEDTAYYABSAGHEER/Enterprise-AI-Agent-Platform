import pytest

from platform_ai.llm.context import estimate_messages, estimate_tokens, fit_messages
from platform_ai.llm.errors import ContextTooLong


def test_estimate_tokens():
    assert estimate_tokens("") == 1
    assert estimate_tokens("a" * 40) == 11


def test_fit_messages():
    message = {"role": "user", "content": "a" * 40}
    assert fit_messages([], 100) == []
    assert fit_messages([message, message, message], 33) == [message, message, message]


def test_fit_messages_drops_the_oldest():
    chat = [{"role": "user", "content": letter * 40} for letter in "ABC"]
    kept = fit_messages(chat, 25)
    assert [message["content"][0] for message in kept] == ["B", "C"]


def test_fit_messages_keeps_the_system_prompt():
    system = {"role": "system", "content": "S" * 40}
    chat = [{"role": "user", "content": letter * 40} for letter in "ABC"]
    kept = fit_messages([system] + chat, 35)
    assert [message["content"][0] for message in kept] == ["S", "B", "C"]


def test_estimate_messages():
    message = {"role": "user", "content": "a" * 40}
    assert estimate_messages([]) == 0
    assert estimate_messages([message, message, message]) == 33


def test_fit_messages_rejects_a_huge_message():
    huge = {"role": "user", "content": "a" * 400}
    with pytest.raises(ContextTooLong):
        fit_messages([huge], 50)


def test_estimate_counts_urdu_letters_as_full_tokens():
    assert estimate_tokens("چ" * 10) == 11
