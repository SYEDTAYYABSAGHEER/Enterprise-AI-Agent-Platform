# Phase 9: Observability and Evaluation (2 weeks)

**Goal:** answer "why was this reply slow or wrong?" within two minutes.

## Ideas to learn first

- **Log:** an event. **Metric:** a number over time. **Trace:** one request's full path, made of **spans**.
- **Offline evaluation** uses fixed tests. **Online evaluation** watches real use.

## Steps

### 9.1 OpenTelemetry
- [ ] **Do:** create spans for API, classification, retrieval, reranking, LLM, tool and validation. Record model, token counts, chunk IDs, cache hit and fallback. Pass the request ID through.

**Check:** the spans add up to roughly the total time.

### 9.2 Redact before export
- [ ] **Do:** store IDs, lengths and hashes by default. Send text only in development, after PII redaction. A trace store full of salary questions is a leak.

**Check:** a canary secret never appears in exported traces.

### 9.3 Trace viewer
- [ ] **Do:** Langfuse is the planned tool, but it is heavy: its own guide suggests about 4 cores, 16 GB RAM and 100 GB disk for a single machine, and you have less disk than that. Choose one:
  1. Run it locally only when needed, with short data retention, and Ollama's large models stopped.
  2. Use a lighter OpenTelemetry viewer such as Jaeger or Arize Phoenix.

Since your spans use OpenTelemetry, changing viewers later is easy. Record the choice in `DECISIONS.md`.

### 9.4 Prometheus and Grafana
- [ ] **Do:** expose `/metrics` on an internal port:

| Metric | Type |
|---|---|
| Request, first-token, retrieval and tool latency | Histogram |
| Tokens by model | Counter |
| Cache hits and misses | Counter |
| Errors, fallbacks, denied access | Counter |
| Pending approvals | Gauge |

Never use a user ID or question as a label: each value creates a new time series. Look at p50 and p95, because averages hide slow requests.

**Check:** dashboards for performance, quality and security.

### 9.5 RAG evaluation
- [ ] **Do:** use RAGAS with a **local** judge model for faithfulness, answer relevance, context precision and context recall. RAGAS often defaults to a paid provider, so set the model and embeddings explicitly.

A small local judge makes mistakes. Label 50 answers yourself and measure how often it agrees with you before trusting it.

Combine four sources: exact checks (numbers, citations), fixed datasets, the judge model, and human review.

### 9.6 Citation accuracy
- [ ] **Do:** for 50 answers, check whether each cited passage really supports its sentence. A valid citation number is not proof.

### 9.7 Feedback
- [ ] **Do:** thumbs up or down with a reason, linked to the trace. Review the bad ones each week and add real failures to the test set, after removing personal data.

### 9.8 Regression gate
- [ ] **Do:** `make eval` compares results with the saved baseline and fails on a meaningful drop. Record prompt version, model, index version and dataset version every time.

### 9.9 Alerts
- [ ] **Do:** alert on high p95 latency, error rate, repeated access denials, and Ollama being down. Write what to do for each one.

## Finish line

- [ ] Any reply can be traced from question to sources and tools
- [ ] No secrets or hidden reasoning in traces
- [ ] Judge agreement with your own labels is measured
- [ ] A deliberately bad prompt is caught by the gate

**Assignment:** ask someone to break one thing without telling you what. Find it using only dashboards and traces.
