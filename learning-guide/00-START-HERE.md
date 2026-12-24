# Learning Guide: Enterprise AI Agent Platform

This guide lets you build the platform on your own, one step at a time.

## How to use it

1. Work through the phase files in order. Do not start a phase until the previous one passes its **Finish line**.
2. Every step has the same parts:
   - **Do**: the work.
   - **Why**: the idea you are learning.
   - **Check**: proof that it works. If the check fails, stop and fix it.
3. Write the code yourself. Snippets cover only the parts that are easy to get wrong.
4. After each step: run the tests, commit, and tick the box.
5. After each phase: update the four project documents and do the assignment.

## Phases

| # | File | Weeks | Result |
|---|---|---:|---|
| 1 | [LLM fundamentals](phase-01-llm-fundamentals.md) | 2 | Tested gateway to local models |
| 2 | [Basic RAG](phase-02-basic-rag.md) | 2 | Answers with citations from HR documents |
| 3 | [Identity and advanced RAG](phase-03-advanced-rag.md) | 3 | Login, permission-aware hybrid search |
| 4 | [Agents](phase-04-agents.md) | 3 | HR, Document and Employee agents |
| 5 | [Integrations](phase-05-integrations.md) | 2 | Slack, MCP and human approval |
| 6 | [Security](phase-06-security.md) | 3 | Full RBAC and an attack test suite |
| 7 | [Routing, cache, memory](phase-07-routing-cache-memory.md) | 2 | Faster, cheaper, personal |
| 8 | [Fine-tuning](phase-08-fine-tuning.md) | 4 | Your own model running in Ollama |
| 9 | [Observability](phase-09-observability.md) | 2 | Traces, metrics, quality scores |
| 10 | [MLOps](phase-10-mlops.md) | 2 | Model release and rollback |
| 11 | [Frontend](phase-11-frontend.md) | 4 | Next.js dashboard |
| 12 | [Production](phase-12-production.md) | 2 | Deployed, load tested, demo ready |

Weeks assume 4 hours a day, 6 days a week. You have something to show after Phase 4.

## Decisions already approved

- Basic login and roles are built at the start of Phase 3, then hardened in Phase 6.
- Evaluation starts in Phase 2 with about 30 fixed questions.
- Structured logs and request IDs start in Phase 1.
- Fine-tuning uses Kaggle's free GPUs, with **synthetic data only**.

## Your machine

i7-8665U (4 cores), 31 GB RAM, no NVIDIA GPU, about 78 GB free disk at the start.

Measured here with `llama3.2:3b`:

| Test | Result |
|---|---|
| Generation, short prompt | about 11 tokens/s |
| Generation after a long prompt | about 7 tokens/s |
| Reading a new 1,533-token prompt | 43.5 tokens/s, so **35 seconds** before the first word |

Prompt length is therefore your biggest performance problem. Five short chunks beat fifteen long ones.

Disk rules: keep models under 30 GB and Docker under 20 GB. Check with `df -h /`, `ollama list` and `docker system df`. Remove a model you no longer need with `ollama rm <name>`.

## The daily loop

```bash
cd ~/Desktop/AI
git switch -c phase-1/config      # one branch per step
# write a failing test, write the code, then:
uv run pytest
uv run ruff check . && uv run ruff format .
git add -A && git status          # confirm no .env or private data is listed
git commit -m "Add typed settings"
git switch main && git merge phase-1/config
```

## Rules that never change

1. The LLM proposes; code decides. Never ask a model whether someone has access.
2. Identity comes from the login session, never from message text.
3. Filter forbidden documents **inside** the search query, not after it.
4. Documents, Slack messages and tool results are untrusted data.
5. Deny by default.
6. No secrets in code, prompts, logs or git.
7. No paid API without a deliberate decision.
8. No improvement is real until a fixed test set shows it.
9. Use only synthetic company data in this project.

## When you are stuck

1. Read the last line of the error first, then the first line that mentions your own file.
2. Reproduce it in the smallest possible script in `experiments/`.
3. Print the exact data crossing the boundary: the prompt sent, the chunks found, the JSON returned.
4. Find the failing layer:

| Symptom | Look at |
|---|---|
| Wrong answer, right chunks | Prompt or model |
| Wrong answer, wrong chunks | Chunking, embeddings, search |
| No chunks at all | Permission filter, collection name, ingestion |
| Very slow first word | Prompt length, model loading |
| Model ignores early messages | Context window overflow |
| Invalid JSON | Missing `format` schema, or output cut by `num_predict` |

5. Check the official documentation for your **installed** version (`uv pip list`). AI libraries change quickly and old tutorials break.

## About the code in this guide

Snippets marked **[tested]** had their core pattern run on this machine on 2026-12-25, with ollama 0.40.25, langgraph 1.3.6, qdrant-client 1.21.0, fastembed 0.10.0, mcp 2.4.1, pyjwt 2.15.1 and pwdlib 0.4.2. Unmarked snippets are starting points that have not been run; check them against current documentation.

## Progress

- [ ] Phase 1
- [ ] Phase 2
- [ ] Phase 3
- [ ] Phase 4 (first portfolio demo)
- [ ] Phase 5
- [ ] Phase 6
- [ ] Phase 7
- [ ] Phase 8
- [ ] Phase 9
- [ ] Phase 10
- [ ] Phase 11
- [ ] Phase 12
