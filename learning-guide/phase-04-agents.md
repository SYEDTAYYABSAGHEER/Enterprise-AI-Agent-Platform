# Phase 4: AI Agents (3 weeks)

**Goal:** a controlled LangGraph workflow that picks tools, obeys permissions and leaves a trace.

## Ideas to learn first

- **Tool calling:** the model returns a tool name and arguments. **Your code** decides whether to run it.
- **Workflow or agent:** in a workflow, code picks the next step; in an agent, the model does. Prefer workflows and give the model freedom only where needed.
- **State:** the typed data passed between graph nodes.
- **Checkpoint:** saved state, so a run can pause and resume.

```text
START → load_identity → classify ─┬─ greeting ──────────────► respond
                                  ├─ policy → retrieve ─────► respond
                                  ├─ tool task → plan ⇄ run_tool
                                  └─ not allowed ───────────► refuse
                      respond → validate → record → END
```

## Steps

### 4.1 Tool loop without a framework [tested]
- [ ] **Do:** in `experiments/tool_loop.py`, send `tools=[...]` to `/api/chat`, read `message.tool_calls`, run the function, append a `role: "tool"` message, and call again. Stop after 5 rounds.

`llama3.2:3b` correctly requested `get_my_leave_balance` in a test here.

**Check:** you can explain why the model never runs anything itself.

### 4.2 Sample HR database
- [ ] **Do:** tables `employees`, `leave_balances`, `salaries` and `tasks`, filled with invented people.

### 4.3 Tool gateway
- [ ] **Do:** `tools/gateway.py`, the only place tools are executed:

```text
known tool? → validate arguments → policy.can()? → approval needed?
→ run with timeout → limit result size → audit log → return
```

Each tool declares its name, description, Pydantic arguments (`extra="forbid"`), permission, risk level and timeout. Identity is added by the gateway:

```python
async def get_my_leave_balance(ctx: ToolContext) -> LeaveBalance:
    return await repo.leave_balance(ctx.user.id)   # no user_id argument to abuse
```

**Check:** tests for an unknown tool, bad arguments, missing permission, timeout and an attempt to pass `user_id`.

### 4.4 The graph
- [ ] **Do:** `uv add langgraph langgraph-checkpoint-postgres`. Keep state small: messages, intent, chunk IDs, tool results, step count, errors. Reload the user from the session on every run instead of trusting saved state.

**Check:** each node is unit tested as a normal function with a fake LLM. A step limit stops endless loops.

### 4.5 Intent classification
- [ ] **Do:** use structured output with the small model. Handle greetings with simple rules. Send unclear cases to a clarifying question.

**Check:** 50 labelled messages; report accuracy and a confusion matrix.

### 4.6 The agents
- [ ] **Do:** one shared graph, with a configuration per agent:

| Agent | Tools | Cannot |
|---|---|---|
| HR | search_policies, get_employee (authorized), onboarding_checklist | Change records |
| Document | search, summarize, compare_versions | See unauthorized files |
| Employee | my_leave_balance, my_tasks, my_profile, search_policies | See anyone else's data |

An agent's tools are the overlap of the agent's list and the **user's** permissions. An agent never adds rights.

Slack comes in Phase 5 and Admin in Phase 6.

**Check:** the same question from two roles gives correctly different results.

### 4.7 Validation
- [ ] **Do:** before replying, check that citations exist, numbers from tools appear unchanged, and failed tools are reported as failures. Retry generation once, then return a safe message.

**Check:** when a tool fails, the agent never claims success.

### 4.8 Execution records
- [ ] **Do:** tables `agent_runs` and `agent_steps`: node, tool, redacted input and output, duration, status, model. Save short decision summaries such as "intent=hr_policy, 4 chunks", never hidden reasoning.

**Check:** `GET /runs/{id}` explains what happened, and only to its owner or an admin.

### 4.9 Agent evaluation
- [ ] **Do:** 30 tasks with the expected tool, arguments and outcome. Report correct tool rate, task success and average steps. Run each three times, since results can vary.

## Common problems

| Problem | Fix |
|---|---|
| Wrong tool chosen | Fewer tools, clearer descriptions, say when *not* to use one |
| Tool call appears as plain text | Try another model; compare in your benchmark |
| Endless loop | Step limit; return a clear "no result" to the model |

## Finish line

- [ ] Three agents share one graph and one gateway
- [ ] No tool can run outside the gateway
- [ ] Scenario 3 passes: an authorized HR manager can see permitted salary data and an employee cannot
- [ ] Tool success rate is recorded

**Assignment:** record a five-minute demo and write a README section with the architecture diagram. This is your first portfolio piece.
