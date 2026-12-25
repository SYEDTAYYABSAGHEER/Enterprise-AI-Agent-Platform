import httpx

from platform_ai.llm.context import estimate_tokens

TEXTS = {
    "English": "Full-time staff receive twenty days of paid annual leave each year. " * 5,
    "Urdu": "کل وقتی عملے کو ہر سال بیس دن کی تنخواہ کے ساتھ سالانہ چھٹی ملتی ہے۔ " * 5,
}

for name, text in TEXTS.items():
    reply = httpx.post(
        "http://localhost:11434/api/chat",
        json={
            "model": "llama3.2:3b",
            "messages": [{"role": "user", "content": text}],
            "stream": False,
            "options": {"num_predict": 1},
        },
        timeout=300,
    ).json()
    print(name, "estimate:", estimate_tokens(text), "real:", reply["prompt_eval_count"])