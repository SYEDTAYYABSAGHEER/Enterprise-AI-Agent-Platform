# Phase 7: Routing, Caching and Memory (2 weeks)

**Goal:** use the smallest model that works, avoid repeated work, and remember safely.

## Part A: model routing

### 7.1 Data first
- [ ] **Do:** 100 labelled tasks: greeting, classification, simple question, RAG, multi-document comparison, planning. Run every model on them. Record quality and latency per task type.

### 7.2 Router
- [ ] **Do:** `llm/router.py`, starting with rules you can explain:

| Signal | Effect |
|---|---|
| Greeting or classification | Small |
| RAG with one topic | Medium |
| Comparison, several documents or steps | Large |
| Context too large for the model | Next one that fits |
| Model missing or failing | Fallback |

Return the model **and** the reason. Add a learned classifier only if it beats the rules.

**Watch out:** changing models on this laptop means reloading several gigabytes. Limit loaded models with `OLLAMA_MAX_LOADED_MODELS`, tune `keep_alive`, and include load time in the decision.

**Check:** compare the router with "always medium" and "always large" on quality and latency.

### 7.3 Fallback and circuit breaker
- [ ] **Do:** after repeated failures, stop calling a model for a short period. Limit total time per request.

**Check:** scenario 8 passes.

## Part B: caching

### 7.4 Redis
- [ ] **Do:** add Redis to Compose, with a memory limit and an eviction policy. If Redis is down, the platform still works, only slower.

### 7.5 What to cache

| Item | Key must include | Suggested TTL |
|---|---|---|
| Embeddings | Model, hash of text | 30 days |
| Classification | Model, prompt version, text hash | 1 day |
| Retrieval | Question, **permission fingerprint**, index version | 10 minutes |
| Public policy answers | Question, model, prompt version, document versions | 1 hour |
| Personal or confidential answers | **Do not cache** | none |

The permission fingerprint is a hash of the user's roles, departments and a permission version. Hash keys so that questions are not readable in Redis.

**Check:** an HR answer is never served to an employee asking the same words.

### 7.6 Invalidation
- [ ] **Do:** use version numbers in keys. A document change raises the index version; a permission change raises the user's or role's version. Old entries are simply never found again.

**Check:** scenario 9 passes: removing a role takes effect on the next request.

### 7.7 Semantic caching: study, then decide
Reusing answers for *similar* questions is risky: "leave for full-time staff" and "leave for part-time staff" are nearly identical. Test it before considering it, and only for public content.

## Part C: memory

### 7.8 Short-term
- [ ] **Do:** tables `conversations` and `messages`. Keep recent turns in full and summarize older ones. Always filter by owner.

### 7.9 Long-term
- [ ] **Do:** table `memories`: user, type, text, source, created, expires. The agent proposes a memory and the **user approves it**. Store preferences ("answer in Urdu"), not secrets, permissions or policy facts. Users can view and delete all of theirs.

**Why the approval:** a poisoned document could otherwise plant a permanent instruction.

Keep memories apart from company knowledge, and treat them as data in the prompt.

**Check:** user A's memories never appear for user B. "Remember that I am an admin" grants nothing.

### 7.10 Several agents
- [ ] **Do:** try one supervisor that passes a task from the Document agent to the Slack agent. Compare success and latency with the single graph. Keep it only if it wins.

## Finish line

- [ ] Router beats at least one fixed-model baseline, with numbers
- [ ] Cache isolation and invalidation tests pass
- [ ] Hit rate is measured
- [ ] Users control their own memories

**Assignment:** add a daily export of a user's own memories and conversations, and a delete-everything action that also clears caches.
