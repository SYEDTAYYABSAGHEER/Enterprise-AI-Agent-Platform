"""Stream a reply from a local Ollama model and measure its speed.

Usage:
    uv run experiments/stream_chat.py "Explain annual leave in two sentences."
    uv run experiments/stream_chat.py --temperature 1.2 "Name a team mascot."
"""

import argparse
import asyncio
import json
import os
import sys
import time

import httpx

OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434")

# Connecting should be instant, so fail fast. Reading may be slow: on a CPU the
# model can spend minutes on a long prompt before it sends the first token.
TIMEOUT = httpx.Timeout(10.0, connect=3.0, read=300.0)


class ChatError(Exception):
    """A failure we can explain to the user without a traceback."""


def tokens_per_second(count: int, duration_ns: int) -> float:
    """Ollama reports durations in nanoseconds."""
    return count / (duration_ns / 1e9) if duration_ns else 0.0


async def stream_chat(
    prompt: str, model: str, temperature: float, num_ctx: int
) -> tuple[dict, float | None]:
    """Print the reply as it arrives. Return Ollama's stats and time to first token."""
    payload = {
        "model": model,
        "messages": [{"role": "user", "content": prompt}],
        "stream": True,
        "options": {"temperature": temperature, "num_ctx": num_ctx},
    }
    first_token_s = None
    start = time.perf_counter()

    async with httpx.AsyncClient(base_url=OLLAMA_URL, timeout=TIMEOUT) as client:
        async with client.stream("POST", "/api/chat", json=payload) as response:
            if response.is_error:
                # A streamed body is not loaded automatically; read it for the reason.
                body = (await response.aread()).decode(errors="replace")
                raise ChatError(f"Ollama returned HTTP {response.status_code}: {body}")

            async for line in response.aiter_lines():
                if not line:
                    continue
                chunk = json.loads(line)

                # Once streaming starts the status is already 200, so a later
                # failure can only be reported inside the stream.
                if "error" in chunk:
                    raise ChatError(f"Ollama failed mid-reply: {chunk['error']}")

                text = chunk.get("message", {}).get("content", "")
                if text:
                    if first_token_s is None:
                        first_token_s = time.perf_counter() - start
                    print(text, end="", flush=True)

                if chunk.get("done"):
                    print()
                    return chunk, first_token_s

    raise ChatError("The stream ended before the reply was complete.")


def print_stats(stats: dict, first_token_s: float | None) -> None:
    prompt_tokens = stats.get("prompt_eval_count", 0)
    output_tokens = stats.get("eval_count", 0)
    prompt_speed = tokens_per_second(prompt_tokens, stats.get("prompt_eval_duration", 0))
    output_speed = tokens_per_second(output_tokens, stats.get("eval_duration", 0))
    first = f"{first_token_s:.2f} s" if first_token_s is not None else "no text returned"

    print("\n--- stats ---")
    print(f"Time to first token : {first}")
    print(f"Model load          : {stats.get('load_duration', 0) / 1e9:.2f} s")
    print(f"Prompt processing   : {prompt_tokens} tokens at {prompt_speed:.1f} tok/s")
    print(f"Generation          : {output_tokens} tokens at {output_speed:.1f} tok/s")
    print(f"Stop reason         : {stats.get('done_reason', 'unknown')}")


def main() -> int:
    parser = argparse.ArgumentParser(description="Stream a chat reply from Ollama.")
    parser.add_argument("prompt")
    parser.add_argument("--model", default="llama3.2:3b")
    parser.add_argument("--temperature", type=float, default=0.0)
    parser.add_argument("--num-ctx", type=int, default=4096, help="context window in tokens")
    args = parser.parse_args()

    try:
        stats, first_token_s = asyncio.run(
            stream_chat(args.prompt, args.model, args.temperature, args.num_ctx)
        )
    except httpx.ConnectError:
        error = f"Cannot reach Ollama at {OLLAMA_URL}. Start it with: sudo systemctl start ollama"
    except httpx.TimeoutException:
        error = "Ollama took too long to respond. Try a shorter prompt or a smaller model."
    except httpx.TransportError as exc:
        error = f"The connection to Ollama broke: {exc}"
    except ChatError as exc:
        error = str(exc)
    else:
        print_stats(stats, first_token_s)
        return 0

    print(f"\nError: {error}", file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main())
