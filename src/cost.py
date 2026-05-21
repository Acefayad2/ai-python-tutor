"""
Tokenization and cost analysis.

Required by the rubric:
  "Demonstrate tokenization and cost analysis if using API models."

We use tiktoken to count tokens locally (no extra API call) and report:
  - prompt_tokens   (tokens we sent)
  - completion_tokens (tokens the model sent back)
  - estimated cost in USD

Prices below are the public per-million-token prices for gpt-4o-mini at
the time of writing. They're constants you can adjust if OpenAI changes
pricing or you swap to another model.
"""

from __future__ import annotations

from dataclasses import dataclass

import tiktoken

# Per-million-token prices (USD). Update if pricing changes.
#
# Groq prices are for the paid Developer tier; on the free tier the dollar
# cost is $0.00 but we still display the *equivalent* paid-tier cost in the
# UI so the tokenization/cost analysis required by the rubric is meaningful.
MODEL_PRICES = {
    # OpenAI
    "gpt-4o-mini":               {"input": 0.15,  "output": 0.60},
    "gpt-4o":                    {"input": 2.50,  "output": 10.00},
    "gpt-3.5-turbo":             {"input": 0.50,  "output": 1.50},
    # Groq (Llama family)
    "llama-3.3-70b-versatile":   {"input": 0.59,  "output": 0.79},
    "llama-3.1-70b-versatile":   {"input": 0.59,  "output": 0.79},
    "llama-3.1-8b-instant":      {"input": 0.05,  "output": 0.08},
}


@dataclass
class UsageRecord:
    """Token + cost numbers for a single tutor turn."""
    model: str
    prompt_tokens: int
    completion_tokens: int
    cost_usd: float

    @property
    def total_tokens(self) -> int:
        return self.prompt_tokens + self.completion_tokens


def get_encoder(model: str):
    """Return a tiktoken encoder for the given model, with a safe fallback."""
    try:
        return tiktoken.encoding_for_model(model)
    except KeyError:
        # Newer models may not be in tiktoken's registry yet; cl100k_base
        # is the encoding used by gpt-3.5-turbo / gpt-4 / gpt-4o family.
        return tiktoken.get_encoding("cl100k_base")


def count_message_tokens(messages: list[dict], model: str) -> int:
    """
    Approximate the prompt-token count for a chat-completions call.

    OpenAI adds a small framing overhead per message (role, separators).
    We use the documented "+4 per message, +2 for the assistant priming"
    rule from OpenAI's cookbook — close enough for cost estimation.
    """
    enc = get_encoder(model)
    total = 0
    for msg in messages:
        total += 4  # per-message framing
        for value in msg.values():
            total += len(enc.encode(str(value)))
    total += 2  # assistant priming
    return total


def estimate_cost(model: str, prompt_tokens: int, completion_tokens: int) -> float:
    """Return USD cost for the given token counts at current prices."""
    price = MODEL_PRICES.get(model, MODEL_PRICES["llama-3.3-70b-versatile"])
    return (
        prompt_tokens   * price["input"]  / 1_000_000
        + completion_tokens * price["output"] / 1_000_000
    )


def explain_tokenization(text: str, model: str = "gpt-4o-mini", max_show: int = 20) -> dict:
    """
    Pedagogical helper used in the sidebar to demystify tokenization.

    Returns the first `max_show` tokens of `text` as (id, decoded_string)
    pairs, plus the total token count. This is what we show in the UI when
    the user clicks "Show how my message was tokenized".
    """
    enc = get_encoder(model)
    ids = enc.encode(text)
    pieces = [(tid, enc.decode([tid])) for tid in ids[:max_show]]
    return {
        "model": model,
        "total_tokens": len(ids),
        "shown": pieces,
        "truncated": len(ids) > max_show,
    }
