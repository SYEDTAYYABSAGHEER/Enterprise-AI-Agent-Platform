# Phase 1: LLM Fundamentals (2 weeks)

**Goal:** a tested FastAPI service that talks to local models, streams, falls back, and never fails silently.

## Ideas to learn first

- **Token:** a piece of text, often part of a word. Models read and write tokens.
- **Context window:** the most tokens a model can consider at once, input plus output.
- **Temperature:** randomness when choosing the next token. Use 0 for facts and classification.
- **Quantization:** storing weights with fewer bits. Q4 is about a quarter of 16-bit size, with some quality loss.
- **Stateless:** the model remembers nothing. You resend the history on every request.

## Steps

### 1.1 Install and set up: done
- [x] uv, Ollama, project, httpx, `llama3.2:3b`

### 1.2 Streaming script: done
- [x] [experiments/stream_chat.py](../experiments/stream_chat.py)

**Do:** read it until you can explain:
1. Why is the connect timeout 3 seconds but the read timeout 300?
2. Why can an error arrive after a 200 status?
3. Why use `flush=True`?

**Check:** delete the body of `stream_chat()` and rewrite it from memory. Use `git diff` to compare, so commit first.

### 1.3 Run the experiments
- [ ] **Do:** write results in `experiments/NOTES.md`.
  - Run `ollama stop llama3.2:3b`, then the same prompt twice. Compare model load time.
  - Compare a 20-word prompt with a 1,500-word one.
  - Run temperature 0 and 1.2, three times each.
  - Send your name in one request and ask for it in the next.

**Watch out:** Ollama reuses work for a repeated prompt, so the second run looks unrealistically fast. Change the *beginning* of the prompt when you measure prompt speed.

**Check:** you can explain each result in one sentence.

### 1.4 Project skeleton
- [ ] **Do:**

```bash
uv add fastapi "uvicorn[standard]" pydantic pydantic-settings structlog
uv add --dev pytest pytest-asyncio respx ruff
mkdir -p src/platform_ai/{api,core,llm} tests/{unit,integration} evals
touch src/platform_ai/{__init__,api/__init__,core/__init__,llm/__init__}.py
printf '.env\n.venv/\n__pycache__/\n*.pyc\n.pytest_cache/\n.ruff_cache/\ndata/private/\n' > .gitignore
```

Add to `pyproject.toml`:

```toml
[tool.pytest.ini_options]
pythonpath = ["src"]
asyncio_mode = "auto"
asyncio_default_fixture_loop_scope = "function"
markers = ["integration: needs a running Ollama"]
```

Create `README.md`, `ARCHITECTURE.md`, `DECISIONS.md` and `DEVELOPMENT_PROGRESS.md`. In `DECISIONS.md` record: context, decision, alternatives, consequences.

**Check:** `git status` does not list `.venv`.

### 1.5 Settings
- [ ] **Do:** in `core/config.py`, a `Settings(BaseSettings)` class: Ollama URL, default model, fallback model, `num_ctx`, timeouts, log level. Commit `.env.example`, never `.env`.

**Why:** the same code runs anywhere, and bad settings fail at startup.

**Check:** a test proves an invalid `num_ctx` is rejected.

### 1.6 Ollama client
- [ ] **Do:** `llm/client.py` with class `OllamaClient` and methods `chat()`, `stream_chat()`, `list_models()`, `health()`. Create one `httpx.AsyncClient` at startup and reuse it. Define your own errors: `LLMUnavailable`, `ModelNotFound`, `LLMTimeout`.

**Why:** the rest of the platform should not know Ollama exists, so you can replace it.

**Check:** unit tests with `respx` fake success, 404, refused connection, timeout, and an error halfway through a stream. They pass with Ollama stopped.

### 1.7 Structured output [tested]
- [ ] **Do:** pass a JSON schema in `format` and validate the reply:

```python
class Intent(BaseModel):
    intent: Literal["greeting", "hr_policy", "own_data", "slack", "other"]
    needs_rag: bool

payload["format"] = Intent.model_json_schema()
result = Intent.model_validate_json(reply["message"]["content"])
```

**Why:** a schema guarantees the **shape**, not the truth. When tested here, "How many sick days do I get?" returned the correct intent `hr_policy` but the wrong `needs_rag=False`. Derive such fields in code: `needs_rag = intent == "hr_policy"`.

**Check:** 20 labelled questions, with accuracy recorded.

### 1.8 Context management
- [ ] **Do:** `llm/context.py`: estimate tokens (roughly 4 characters each in English, plus a safety margin), reserve room for the reply, and drop the oldest turns first. Always keep the system prompt and the newest message. Raise a clear error if those alone do not fit. Report what was dropped.

**Why:** Ollama truncates silently. In a test here with `num_ctx=512`, a code placed at the start of a long message vanished with no error, and the model said it had no information.

**Check:** compare your estimate with `prompt_eval_count`. Test an oversized conversation.

### 1.9 Registry and fallback
- [ ] **Do:** `llm/registry.py` loads `models.yaml` (name, tier, context size, timeout, fallback). On `LLMUnavailable`, `ModelNotFound` or timeout, try the fallback once and return `fallback_used` with the reason. If Ollama itself is down, a second Ollama model cannot help, so return 503.

Never switch models after tokens have already been streamed to the user.

**Check:** configure a model that does not exist; the answer arrives with `fallback_used: true`.

### 1.10 API
- [ ] **Do:** `GET /health`, `GET /models`, `POST /chat`, `POST /chat/stream` (server-sent events). Open the HTTP client in FastAPI's `lifespan`. Limit message length with Pydantic. Map errors: 404 model missing, 503 Ollama down, 504 timeout.

```bash
uv run uvicorn platform_ai.api.main:app --app-dir src --reload
curl -N localhost:8000/chat/stream -H 'content-type: application/json' -d '{"message":"Hello"}'
```

**Check:** tokens appear one by one. Test each error status. Pressing Ctrl+C on curl stops generation.

### 1.11 Logs
- [ ] **Do:** middleware creates a request ID, adds it to every log line and returns it as `X-Request-ID`. Log model, latency, token counts and fallback as JSON. Do not log message text by default.

**Check:** one request can be followed by its ID.

### 1.12 Benchmark
- [ ] **Do:** pull `qwen3:1.7b` and `qwen3.5:4b`. Write `evals/benchmark_models.py` with 15 or more fixed prompts: classification, extraction, summary, reasoning, "I don't know" cases. Record time to first token, tokens/s, RAM (`ollama ps`) and a quality score you assign without seeing the model name.

Qwen models may "think" before answering, which is slow on a CPU. Try `"think": false` and check whether `message.thinking` is still filled; not every tag supports switching it off.

Try `gpt-oss:20b` (14 GB) once, with other programs closed.

**Check:** a results table in `README.md`, and a justified default model in `DECISIONS.md`.

## Common problems

| Problem | Fix |
|---|---|
| Connection refused | `systemctl status ollama`, then `sudo systemctl start ollama` |
| `ReadTimeout` | httpx defaults to 5 seconds; raise the read timeout |
| Laptop swaps or freezes | Smaller model or `num_ctx`; `ollama stop <model>` |
| `ModuleNotFoundError: platform_ai` | Check `pythonpath` and `--app-dir src` |

## Finish line

- [ ] Three local models benchmarked
- [ ] All endpoints work, including streaming and fallback
- [ ] Unit tests pass with Ollama stopped; integration tests pass with it running
- [ ] Oversized conversations are handled and reported
- [ ] Four project documents are current
- [ ] You can explain tokens, context, temperature, quantization, and why long prompts are slow here

**Assignment:** add `POST /summarize` returning validated JSON with `title`, `summary` and `key_points`. Handle text longer than the context window by summarizing parts, then combining them.
