# Phase 3: Identity and Advanced RAG (3 weeks)

**Goal:** search improves measurably, and nobody retrieves a document they may not see.

## Part A: identity (week 1)

### 3.1 Users and login [tested]
- [ ] **Do:** tables `users`, `roles`, `user_roles`, `departments`. Hash passwords with `pwdlib[argon2]`. Issue short-lived tokens with `pyjwt`:

```python
hasher = PasswordHash.recommended()          # from pwdlib
token = jwt.encode({"sub": str(user.id), "exp": expires}, settings.jwt_secret, algorithm="HS256")
claims = jwt.decode(token, settings.jwt_secret, algorithms=["HS256"])   # always pin algorithms
```

Generate the secret with `openssl rand -hex 32` and keep it in `.env`. Put only the user ID in the token and load roles from the database, so a role change works immediately. Give the same error for an unknown user and a wrong password.

**Check:** expired, altered and missing tokens all return 401.

### 3.2 Policy engine
- [ ] **Do:** `auth/policy.py`, a pure function with no LLM and no HTTP:

```python
def can(user: User, action: str, resource: Resource) -> Decision:
    """Return allowed + reason. Anything not explicitly allowed is denied."""
```

Start with roles Employee, HR Manager, CEO and Super Admin.

**Check:** a table-driven test covers every role, action and classification. Unknown roles and actions are denied.

### 3.3 Permission-aware search [tested]
- [ ] **Do:** store `allowed_roles`, `allowed_departments` and `classification` on each chunk. Build the filter from the logged-in user and apply it to **every** search branch:

```python
acl = models.Filter(must=[models.FieldCondition(
    key="allowed_roles", match=models.MatchAny(any=user.roles))])
```

**Why not filter afterwards?** Forbidden chunks can fill the top results, leave the user nothing, or leak through a bug or log.

Make the user a required argument, so search without a filter is impossible to write. If a user has no roles, return nothing without searching. Create payload indexes for the filtered fields. When permissions change, update the payloads and re-check the final chunks against PostgreSQL.

**Check:** an employee asking about the CEO memo gets zero of its chunks, and the reply does not reveal that the memo exists.

## Part B: better search (weeks 2–3)

Change **one thing at a time** and run `evals/run_rag.py` after each.

### 3.4 Hybrid search [tested]
- [ ] **Do:** add a sparse BM25 vector beside the dense one. Dense finds meaning; BM25 finds exact terms such as "Form HR-204".

```python
client.create_collection(
    "chunks_v2",
    vectors_config={"dense": models.VectorParams(size=dim, distance=models.Distance.COSINE)},
    sparse_vectors_config={"bm25": models.SparseVectorParams(modifier=models.Modifier.IDF)},
)
# documents: SparseTextEmbedding("Qdrant/bm25").embed(texts)   queries: .query_embed(text)
client.query_points(
    "chunks_v2",
    prefetch=[
        models.Prefetch(query=dense, using="dense", filter=acl, limit=20),
        models.Prefetch(query=sparse, using="bm25", filter=acl, limit=20),
    ],
    query=models.FusionQuery(fusion=models.Fusion.RRF),
    limit=20,
)
```

The filter appears in both branches. Reciprocal Rank Fusion combines ranks, because the two score scales cannot be compared.

**Check:** questions with codes and names improve.

### 3.5 Reranking
- [ ] **Do:** rerank the 20 candidates and keep 4 or 5, using fastembed's `TextCrossEncoder` with `Xenova/ms-marco-MiniLM-L-6-v2` (0.08 GB). Compare `BAAI/bge-reranker-v2-m3-int8` (0.57 GB).

**Why:** embeddings compare question and text separately. A cross-encoder reads both together: more accurate, slower. Fewer good chunks also shorten your prompt.

**Check:** record the quality gain **and** added latency. Keep it only if it is worth it.

### 3.6 Query rewriting
- [ ] **Do:** turn follow-ups into full questions: "What about part-time staff?" becomes "How much annual leave do part-time staff get?" Skip it for the first message. Log both versions.

**Check:** 10 two-turn conversations retrieve the right source.

### 3.7 Context and refusal
- [ ] **Do:** remove near-duplicates, prefer the current version, respect a token budget, and tune a minimum reranker score below which you refuse without calling the LLM.

**Check:** refusal accuracy rises without losing correct answers.

### 3.8 Final evaluation
- [ ] **Do:** extend to 60 questions. Keep 20 as a held-out set you never tune on. Compare baseline, hybrid, and hybrid with reranker.

Add Recall@k (share of relevant chunks found) and Precision@k (share of found chunks that are relevant).

**Check:** results and the chosen setup recorded in `DECISIONS.md`.

## Common problems

| Problem | Fix |
|---|---|
| Hybrid is worse | Check both branches separately; check the IDF modifier |
| A user sees nothing | Print the filter; roles in the payload must match exactly |
| Reranker very slow | Fewer candidates or shorter chunks |

## Finish line

- [ ] Every endpoint except health and login needs a valid token
- [ ] Permission tests cover search, citations and logs
- [ ] Hybrid and reranking are judged by numbers on held-out questions
- [ ] Required scenarios 1 and 2 pass: annual leave answered, CEO salary denied

**Assignment:** add a "Finance Manager" role. If you must edit more than the policy table and tests, improve the design.
