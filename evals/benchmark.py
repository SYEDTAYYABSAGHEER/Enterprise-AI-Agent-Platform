"""Compare local models on the same questions.

Usage: uv run evals/benchmark.py llama3.2:3b qwen3:1.7b
"""

import json
import re
import sys
import time
from pathlib import Path
from statistics import median

import httpx

OLLAMA = "http://localhost:11434"
LINES = Path("evals/benchmark.jsonl").read_text(encoding="utf-8").splitlines()
ROWS = [json.loads(line) for line in LINES if line]


def is_correct(answer: str, expect: str) -> bool:
    """The whole reply must be the expected answer, ignoring case and punctuation."""
    cleaned = answer.strip().strip(".!\"'*`").lower()
    return re.fullmatch(expect, cleaned) is not None


def ask(http: httpx.Client, model: str, prompt: str) -> dict:
    """Return the answer, time to first token and generation speed."""
    payload = {
        "model": model,
        "messages": [{"role": "user", "content": prompt}],
        "think": False,
        "options": {"temperature": 0, "num_ctx": 4096, "num_predict": 200},
    }
    start = time.perf_counter()
    first, text, thinking = None, "", False
    with http.stream("POST", "/api/chat", json=payload) as response:
        if response.is_error:
            raise SystemExit(f"{model}: {response.read().decode()}")
        for line in response.iter_lines():
            chunk = json.loads(line)
            if "error" in chunk:
                raise SystemExit(f"{model}: {chunk['error']}")
            message = chunk["message"]
            thinking = thinking or bool(message.get("thinking"))
            if message["content"] and first is None:
                first = time.perf_counter() - start
            text += message["content"]
    speed = chunk["eval_count"] / (chunk["eval_duration"] / 1e9)
    seconds = time.perf_counter() - start
    return {
        "text": text,
        "first": first or seconds,
        "speed": speed,
        "seconds": seconds,
        "thinking": thinking,
    }


def main() -> None:
    models = sys.argv[1:]
    if not models:
        raise SystemExit(__doc__)
    table = []
    with httpx.Client(base_url=OLLAMA, timeout=300) as http:
        for model in models:
            ask(http, model, "Say hi.")  # load the model first, so loading is not timed
            loaded = http.get("/api/ps").json()["models"]
            ram = next(m["size"] for m in loaded if m["name"] == model) / 1e9
            print(f"\n== {model}")
            results = []
            for row in ROWS:
                result = ask(http, model, row["prompt"])
                result["ok"] = is_correct(result["text"], row["expect"])
                results.append(result)
                if not result["ok"]:
                    answer = " ".join(result["text"].split())[:80]
                    print(f"WRONG [{row['type']}] {answer!r}, expected {row['expect']}")
            if any(r["thinking"] for r in results):
                print("Note: this model kept thinking although think=False was set.")
            table.append(
                f"| {model} | {sum(r['ok'] for r in results)} of {len(ROWS)} "
                f"| {median(r['first'] for r in results):.2f} s "
                f"| {median(r['speed'] for r in results):.1f} "
                f"| {ram:.1f} GB | {sum(r['seconds'] for r in results):.0f} s |"
            )
            # Free the memory before the next model is loaded.
            http.post("/api/generate", json={"model": model, "keep_alive": 0})
    print("\n| Model | Correct | First word | Tokens/s | RAM | Total |")
    print("|---|---|---|---|---|---|")
    print("\n".join(table))


if __name__ == "__main__":
    main()
