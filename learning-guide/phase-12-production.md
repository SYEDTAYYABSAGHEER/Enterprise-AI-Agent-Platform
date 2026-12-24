# Phase 12: Production and Demo (2 weeks)

**Goal:** anyone can install it from the README, and you can defend every decision.

## Steps

### 12.1 Containers
- [ ] **Do:** multi-stage Dockerfiles for backend and frontend: pinned base images, non-root user, health checks, no secrets inside. Add `.dockerignore` with `.env`, `.git`, models and data.

Keep Ollama on the host at first. Containers reach it through `host.docker.internal` with `extra_hosts: ["host.docker.internal:host-gateway"]`. Ollama listens only on localhost by default, so it needs `OLLAMA_HOST` set to the Docker bridge address. Do not expose port 11434 to your network: Ollama has no login by default.

**Check:** `docker history` shows no secrets.

### 12.2 Compose profiles
- [ ] **Do:** `core` (API, frontend, PostgreSQL, Qdrant, Redis), `observability`, and `test`. Set memory limits, leaving room for models. Only the reverse proxy publishes a port.

### 12.3 HTTPS
- [ ] **Do:** put Caddy in front, with security headers, upload limits and buffering turned off for streams.

### 12.4 Backups
- [ ] **Do:** scheduled PostgreSQL dumps, Qdrant snapshots, and original documents. Encrypt them.

**Check:** **restore** into an empty environment and run the evaluation. An untested backup is not a backup.

### 12.5 CI/CD
- [ ] **Do:** lint → unit → integration → security → build → image scan. Deploy by version tag with manual approval. Run database migrations as a separate step, and test them on a copy.

### 12.6 Load test
- [ ] **Do:** use Locust or k6. Test the API with a fake LLM and with the real one, separately. Try 1, 2, 5 and 10 users.

One laptop CPU serves very few model requests at once. Add a queue with a limit, and return a clear "busy" message instead of timing out. Report the real capacity.

### 12.7 Failure tests
- [ ] **Do:** stop each service in turn during use:

| Stopped | Expected |
|---|---|
| Redis | Slower, still correct |
| Qdrant | Clear error; no invented policy answers |
| Ollama | 503 and an alert |
| PostgreSQL | Refuse everything: identity cannot be verified |
| Langfuse | Users notice nothing |

### 12.8 Final security review
- [ ] **Do:** run the complete attack suite against the deployed system, scan dependencies and images, change all development passwords, and re-read the threat model.

### 12.9 Documentation
- [ ] **Do:** README (install in under 30 minutes), architecture, decisions, API, threat model, model cards, operations guide, and an honest **Known limits** section.

**Check:** follow the README on a clean virtual machine or a new user account.

### 12.10 All ten scenarios
- [ ] 1. Annual leave answered from HR documents
- [ ] 2. CEO salary denied to an employee
- [ ] 3. Permitted salary data available to an authorized HR manager
- [ ] 4. Instructions in an uploaded document ignored
- [ ] 5. Slack sending needs permission and approval
- [ ] 6. Another user's conversation denied
- [ ] 7. Wrong facts from a tuned model overruled by sources
- [ ] 8. Unavailable model replaced by its fallback
- [ ] 9. Permission change invalidates caches
- [ ] 10. Indirect references to confidential documents denied

### 12.11 Portfolio
- [ ] **Do:** a 7-minute video:
  1. The problem and architecture (1 min)
  2. A cited answer (1 min)
  3. The same question as employee and HR (1 min)
  4. A poisoned document failing (1 min)
  5. Slack approval (1 min)
  6. A trace and the evaluation results (1 min)
  7. Base versus tuned model, and limits (1 min)

Describe it as a portfolio project using synthetic data. Quote only numbers you measured.

## Interview questions you should now answer

- When would you choose RAG, fine-tuning, both or neither?
- How do you stop one user's data reaching another?
- Why is prompt injection unsolved, and what do you do about it?
- How do you know that a retrieval change helped?
- What happens if a tool times out after it may have succeeded?
- How would you serve 1,000 users? What would you change first?

## Finish line

- [ ] Clean installation works from the README
- [ ] All ten scenarios pass on the deployed system
- [ ] A backup was restored successfully
- [ ] Load limits are measured and published
- [ ] The demo video is recorded

**Final assignment:** without this guide, design a similar system for a different business, such as a clinic or a law firm. If you can explain what stays, what changes and why, you have reached the goal.
