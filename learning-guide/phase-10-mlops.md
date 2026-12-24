# Phase 10: MLOps (2 weeks)

**Goal:** know exactly which data and settings produced each model, and undo a bad release in one minute.

```text
Data → Train → Evaluate → Human approval → Registry → Deploy → Monitor
                   └── fails: stop            rollback ◄──────────┘
```

## Steps

### 10.1 Version the data
- [ ] **Do:** use DVC, or versioned folders with a manifest of hashes. A version never changes after use; fixes become a new version. Do not commit model files to git.

**Check:** you can restore the exact data of any past run.

### 10.2 Track experiments
- [ ] **Do:** run MLflow locally. Log git commit, dataset version, base model **revision**, settings, seed, loss curves, metrics and files. Kaggle cannot reach your laptop, so export the run files and import them.

**Check:** repeat an old run from its record and get a similar score. Exact equality is not guaranteed on GPUs.

### 10.3 Training configuration
- [ ] **Do:** one YAML file per run, validated by Pydantic. No settings hidden in notebook cells.

### 10.4 Model registry
- [ ] **Do:** table `model_versions`: name, version, base model, dataset version, GGUF hash, Ollama digest, metrics, status and approver. Allowed statuses:

```text
candidate → evaluated → approved → deployed → retired
                └→ rejected
```

Code enforces the order. Keep the hash, because an Ollama tag can be overwritten.

### 10.5 Promotion gate
- [ ] **Do:** define rules **before** seeing results, for example: F1 at least 2 points better, JSON validity at least 99%, no security regression, p95 latency no more than 10% worse.

**Check:** a model failing any rule cannot be approved, even by an admin through the API.

### 10.6 Human approval
- [ ] **Do:** reuse Phase 5 approvals. The approver sees old and new metrics side by side, plus examples that got worse.

### 10.7 Deployment
- [ ] **Do:** the router reads the active version from the registry. First run the new model in **shadow mode**: it answers but nobody sees it. Then send it 10% of traffic (canary), then 100%.

On this laptop, shadow requests compete for CPU, so replay saved questions when it is idle.

### 10.8 Rollback
- [ ] **Do:** `POST /models/{name}/rollback` returns to the previous version, clears its caches and writes an audit event. Keep the previous model installed.

**Check:** practise it, and time it. Target: under one minute.

### 10.9 Drift
- [ ] **Do:** watch changes in intent distribution, refusal rate and feedback. An alert starts an investigation, not automatic retraining.

### 10.10 Data policy
- [ ] **Do:** write `docs/DATA_POLICY.md`: what may be used for training, consent, retention, deletion. User conversations are excluded by default.

## Finish line

- [ ] One model went through the whole pipeline
- [ ] One bad model was correctly blocked
- [ ] Rollback was practised and timed
- [ ] Every deployed model can be traced to its data and code

**Assignment:** release `hr-intent:v2` using improved data, then roll it back during a simulated incident and write a one-page report.
