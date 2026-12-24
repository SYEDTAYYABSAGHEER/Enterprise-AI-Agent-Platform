# Phase 11: Frontend (4 weeks)

**Goal:** a dashboard that makes the platform understandable and usable.

Hiding a button is not security. The backend must still refuse every forbidden request.

## Week 1: foundation and chat

### 11.1 Setup
- [ ] **Do:** install the current Node.js LTS. Create `frontend/` with `npx create-next-app@latest` using TypeScript, Tailwind and the App Router. Turn on strict TypeScript. Generate API types from FastAPI's `/openapi.json` with `openapi-typescript`, so both sides stay in agreement.

### 11.2 Login
- [ ] **Do:** use the `HttpOnly` cookies from Phase 6. Never keep tokens in `localStorage`. Anything named `NEXT_PUBLIC_*` is visible to everyone.

**Check:** an expired session returns to login without losing the typed message.

### 11.3 Chat
- [ ] **Do:** read the stream with `fetch` and a stream reader, because the browser's `EventSource` cannot send POST requests. Define typed events: `status`, `token`, `citation`, `tool`, `approval`, `fallback`, `error`, `done`.

Show the current step ("Searching policies..."), model, tools, sources and fallback. Add a Stop button that also cancels generation in the backend.

**Why status matters:** on this laptop the first word can take 30 seconds or more. Silence looks like a crash.

**Check:** a network chunk can contain half an event; test the parser with split input. Render Markdown without raw HTML or remote images.

### 11.4 Approval card
- [ ] **Do:** show the exact action, target and content, with Approve and Reject. Disable the buttons after a click, and show the final result.

## Week 2: knowledge and operations

- [ ] **11.5 Documents:** upload, progress, version, classification, delete with confirmation
- [ ] **11.6 Knowledge base:** test a search and see chunks, scores and pages
- [ ] **11.7 Execution history:** a timeline of steps, tools and durations
- [ ] **11.8 Slack:** connection status, channels, pending drafts

Use one shared table component with server-side paging. Every page needs loading, empty, error and no-permission states.

## Week 3: administration

- [ ] **11.9 Users and RBAC:** a readable role and permission matrix
- [ ] **11.10 Agents:** tools and permissions per agent
- [ ] **11.11 Models:** registry, health, benchmark, rollback
- [ ] **11.12 Security:** denied requests, detected attacks, audit search
- [ ] **11.13 Settings:** safe settings only; never display secrets

## Week 4: ML pages and quality

- [ ] **11.14 Datasets:** versions, size, label balance
- [ ] **11.15 Fine-tuning and history:** configurations, loss curves, metrics, deployment status. Training runs on Kaggle, so label it as imported rather than live.
- [ ] **11.16 Evaluation and observability:** trends over time, with links to Grafana for detail
- [ ] **11.17 Tests:** Playwright for login, chat, citations, approval and denied access. Fake the LLM so tests are quick and stable.
- [ ] **11.18 Accessibility:** keyboard use, labels, contrast, and new messages announced to screen readers

## Common problems

| Problem | Fix |
|---|---|
| CORS error | Allow the exact origin; `*` does not work with cookies |
| Reply arrives all at once | Buffering in a proxy; disable it for the stream route |
| Page flickers while streaming | Update in small batches, not on every token |

## Finish line

- [ ] All 16 sections work with real backend data
- [ ] No invented numbers: missing data is shown as missing
- [ ] An employee cannot open admin pages or call their APIs
- [ ] End-to-end tests pass

**Assignment:** watch someone unfamiliar with the project ask a question and approve a message. Do not help. Fix the three most confusing things.
