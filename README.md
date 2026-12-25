# Enterprise AI Agent Platform

A company assistant that runs entirely on local, open-source models. When finished, it will answer questions from company documents, use tools with human approval, and enforce permissions outside the model.

This is a learning and portfolio project. It uses synthetic data only and no paid APIs.

**Status:** Phase 1 of 12 is nearly complete. See [DEVELOPMENT_PROGRESS.md](DEVELOPMENT_PROGRESS.md).

## What works today

- Chat with a local model, as one reply or streamed word by word
- Switch to a second model when the first is missing or too slow
- Drop the oldest messages when a conversation is too long, and refuse a message that cannot fit
- Classify a message by intent as validated JSON
- Return a clear error and status code for each failure
- Log every request as JSON with an ID, without logging message text

## Setup

You need Linux, [uv](https://docs.astral.sh/uv/) and [Ollama](https://ollama.com). It was developed on a laptop with 31 GB RAM and no GPU.

```bash
uv sync
ollama pull llama3.2:3b
ollama pull qwen3:1.7b
uv run uvicorn platform_ai.api.main:app --app-dir src
```

Open http://localhost:8000/docs to try it. To change a setting, copy `.env.example` to `.env` and edit it.

## API

| Endpoint | Purpose |
|---|---|
| `GET /health` | Is Ollama running? |
| `GET /models` | Installed models |
| `POST /chat` | One complete reply |
| `POST /chat/stream` | Reply as server-sent events: `start`, `token`, then `done` or `error` |

```bash
curl localhost:8000/chat -H 'content-type: application/json' -d '{"message": "Explain annual leave in one sentence."}'
```

| Status | Meaning |
|---|---|
| 404 | Model not installed |
| 413 | Message too long for the model |
| 422 | Invalid request |
| 503 | Ollama is not available |
| 504 | The model took too long |

## Tests and evaluation

```bash
uv run ruff check . ; uv run pytest              # does not need Ollama
PYTHONPATH=src uv run evals/run_intents.py       # needs Ollama
```

| Evaluation | Model | Result |
|---|---|---|
| Intent classification | `llama3.2:3b` | 11 of 12 |

Twelve questions are too few to prove much. The set will grow.

## More

- [ARCHITECTURE.md](ARCHITECTURE.md): how it is built
- [DECISIONS.md](DECISIONS.md): why it is built this way
- [learning-guide/](learning-guide/00-START-HERE.md): the full 12-phase plan
