# Decisions

## 1. Run models locally with Ollama

**Context:** We need language models for a company assistant. The budget is zero, and company data is private. The laptop has 31 GB RAM and no NVIDIA GPU.

**Decision:** Run open-source models on our own machine with Ollama.

**Alternatives:** A paid API such as OpenAI or Anthropic, which is faster and more capable but costs money and sends data outside. Using llama.cpp directly gives more control but needs more setup.

**Consequences:**
- Advantage: it is free, and data stays on our machine.
- Disadvantage: it is slow. A 1,533-token prompt took 35 seconds before the first word, so we must keep prompts short.
