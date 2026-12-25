# Architecture

This describes what exists now. Planned parts are in the [learning guide](learning-guide/00-START-HERE.md).

## What happens on `POST /chat`

1. `api/middleware.py` gives the request an ID.
2. `api/main.py` checks that the message has 1 to 8,000 characters.
3. `llm/fallback.py` asks the main model.
4. `llm/client.py` trims the conversation using `llm/context.py`, then calls Ollama.
5. If the model is missing or too slow, `llm/fallback.py` asks the second model.
6. The reply says which model answered and whether the fallback was used.
7. The middleware logs the path, status and time.

`POST /chat/stream` works the same way, but sends the reply in pieces. It can change model only before the first word.

## Modules

| Folder | Job | May use |
|---|---|---|
| `api/` | Web requests, status codes, request logs | `llm`, `core` |
| `llm/` | Models, context limits, fallback, intent | `core` |
| `core/` | Settings and logging | nothing else in the project |

Dependencies go one way only. `llm` never imports `api`.

## Context limit

The model's window holds the conversation and the reply:

    room for messages = num_ctx - reply_tokens = 4096 - 512 = 3584 tokens

Tokens are estimated: 4 ASCII characters count as one token, and every other character counts as one. The estimate is deliberately high for Urdu (286 estimated, 241 real in one test), because Ollama drops text silently when the window overflows.

The system prompt and the newest message are never dropped. If they do not fit, the user gets a 413 error.

## Errors

| Error | Try the second model? | Status |
|---|---|---|
| `ModelNotFound` | Yes | 404 |
| `LLMTimeout` | Yes | 504 |
| `LLMUnavailable` | No, both models need Ollama | 503 |
| `ContextTooLong` | No | 413 |

## Known limits

- There is no login yet. Do not expose the service to a network.
- `/chat` handles one message at a time and does not remember earlier ones.
- Users are not told when old messages are dropped; it is only logged.
