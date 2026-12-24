# Phase 8: Fine-Tuning (4 weeks)

**Goal:** train, honestly evaluate, and run your own model in Ollama.

## Ideas to learn first

| Term | Meaning |
|---|---|
| Pre-training | Learning language from huge text collections |
| Continued pre-training | More raw text from one field |
| SFT / instruction tuning | Learning from example conversations |
| Full fine-tuning | Updating every weight; needs lots of memory |
| LoRA | Freeze the model and train small added matrices |
| QLoRA | LoRA on a model loaded in 4-bit |
| DPO | Learning from pairs: preferred and rejected answers |

**LoRA in one line:** `W' = W + (alpha/r) · B·A`. For a 1,000 × 1,000 matrix, full training has 1,000,000 values; LoRA with r=8 has 16,000.

**Fine-tune for behaviour** (format, style, classification). **Use RAG for facts** that change. A policy learned by weights is out of date as soon as the policy changes, and cannot be cited.

## Steps

### 8.1 Prove you need it
- [ ] **Do:** pick intent classification or JSON output. Measure the base model with a good prompt and a few examples. That is the score to beat.

### 8.2 GPU environment
- [ ] **Do:** create a Kaggle account, verify it, and turn on a GPU and internet in a notebook. Community sources report about 30 GPU hours a week; check the real quota in your account. Save checkpoints as notebook output, because sessions end.

**Rule:** upload synthetic data only. Never upload real employee data.

**Check:** `torch.cuda.is_available()` is `True`.

### 8.3 Dataset
- [ ] **Do:** `training/datasets/intent/v1/` with one JSON object per line:

```json
{"messages":[{"role":"system","content":"Classify the request."},{"role":"user","content":"Can I carry over leave?"},{"role":"assistant","content":"{\"intent\":\"hr_policy\"}"}]}
```

Aim for 500–1,000 examples: write 100 yourself, generate variations with a local model, and review them. Check the generating model's licence.

### 8.4 Validate and split
- [ ] **Do:** a script that validates schema and labels, removes exact and near duplicates, scans for PII and shows label balance. Split 80/10/10 **by group**, so variations of one question stay in one split. Write a dataset card and a SHA-256 for each file.

**Why:** near-copies in both training and test sets make a poor model look excellent.

### 8.5 Small LoRA run
- [ ] **Do:** choose a small base model (about 0.5–1.7B) and confirm three things first: the licence, support in Unsloth, and support for its architecture in Ollama. Train on 20 examples until it memorizes them.

**Why:** a pipeline that cannot memorize 20 examples has a bug.

**Check:** print one formatted example and confirm the chat template. Compute loss only on assistant text.

### 8.6 Real LoRA run
- [ ] **Do:** start with these values and change one at a time:

| Setting | Start | Meaning |
|---|---|---|
| r / alpha | 16 / 16 | Adapter capacity and scale |
| Learning rate | 2e-4 | Step size |
| Epochs | 2–3 | Passes over the data |
| Batch × accumulation | 2 × 4 | Acts like a batch of 8 with less memory |
| Max length | 512–1024 | Longer uses more memory |

Track training **and validation** loss. If validation rises while training falls, the model is overfitting: stop and use the earlier checkpoint.

T4 GPUs do not natively support bf16, so use fp16.

### 8.7 QLoRA
- [ ] **Do:** repeat with 4-bit NF4 loading on the same model, then a larger one. Record training time, peak GPU memory (`torch.cuda.max_memory_allocated()`), RAM, adapter size and test score.

**Check:** a LoRA versus QLoRA table with your own numbers.

### 8.8 Compare frameworks
- [ ] **Do:** run the same small job with plain Transformers + PEFT + TRL, then with Unsloth. Try Axolotl only to see configuration-based training. APIs change often, so begin from each project's current official notebook.

### 8.9 Honest evaluation
- [ ] **Do:** use the test set **once**, at the end, with identical prompts for: base, base with examples, and fine-tuned. Report accuracy, precision, recall, F1 per class, JSON validity, consistency, hallucination rate, latency and memory. Also run 30 general questions to detect lost abilities.

With 100 test items, a difference of two or three points may be chance. Run several seeds or add more test data.

### 8.10 Into Ollama
- [ ] **Do:** save the adapter, merge it into the **exact** base model it was trained on, then export to GGUF. Unsloth documents:

```python
model.save_pretrained_gguf("intent-model", tokenizer, quantization_method="q4_k_m")
```

Download the GGUF and create a `Modelfile`:

```text
FROM ./intent-model.Q4_K_M.gguf
PARAMETER temperature 0
```

```bash
ollama create hr-intent:v1 -f Modelfile
```

Use the Modelfile that Unsloth generates where possible, because it carries the chat template. A wrong template is the most common cause of a good model producing nonsense.

**Not every model converts.** Check that llama.cpp and Ollama support the architecture *before* you train.

**Check:** repeat the evaluation **in Ollama**. Quantization and templates can change the score.

### 8.11 Use it
- [ ] **Do:** add it to `models.yaml` as disabled, evaluate it, then enable it for intent classification with the old model as fallback.

### 8.12 Other projects
- [ ] Structured question answering
- [ ] HR writing style: facts still come from RAG
- [ ] JSON generation; compare it with Ollama's `format` option, which may already solve the problem
- [ ] A small DPO run with 200 preference pairs

## Common problems

| Problem | Fix |
|---|---|
| GPU out of memory | Batch 1, more accumulation, shorter length, smaller model |
| Loss is NaN | Lower the learning rate; check fp16 and the labels |
| Model never stops writing | Missing end token or wrong template |
| Good in notebook, bad in Ollama | Template first, quantization second |

## Finish line

- [ ] LoRA and QLoRA runs completed and compared
- [ ] Base and tuned models compared on the same untouched test set
- [ ] One tuned model runs in Ollama through the router
- [ ] Scenario 7 passes: wrong HR facts from a model are overruled by approved sources
- [ ] You can explain a case where fine-tuning was the wrong choice

**Assignment:** write a two-page model card: purpose, data, training, results, limits. "The base model was good enough" is a valid conclusion.
