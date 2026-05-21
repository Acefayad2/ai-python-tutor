"""
PyPal — the AI Python tutor.

This module wires everything together:
  - picks a system prompt based on the detected (or user-chosen) mode,
  - calls the chat-completions endpoint (OpenAI or any OpenAI-compatible
    provider such as Groq),
  - returns the assistant text plus a UsageRecord for cost tracking.

It is deliberately stateless: the Streamlit UI owns the conversation
history and passes it in on every call. That keeps the backend easy to
unit-test and easy to reuse from a CLI if we ever want one.

Providers
---------
The provider is chosen by the PROVIDER environment variable (default: "groq").

    PROVIDER=groq    GROQ_API_KEY=gsk_...    →  Groq, free tier, Llama models
    PROVIDER=openai  OPENAI_API_KEY=sk_...   →  OpenAI, paid, GPT models

Both use the OpenAI Python SDK; for Groq we just point base_url at Groq's
OpenAI-compatible endpoint. The rest of the code does not need to know
which provider it's talking to.
"""

from __future__ import annotations

import os
from dataclasses import dataclass

from openai import OpenAI

from .cost import UsageRecord, count_message_tokens, estimate_cost
from .intent import detect_intent
from .prompts import MODE_LABELS, PROMPTS

# --- Provider configuration -------------------------------------------------

PROVIDERS = {
    "openai": {
        "base_url": None,  # SDK default
        "key_env": "OPENAI_API_KEY",
        "default_model": "gpt-4o-mini",
        "models": ["gpt-4o-mini", "gpt-4o", "gpt-3.5-turbo"],
    },
    "groq": {
        "base_url": "https://api.groq.com/openai/v1",
        "key_env": "GROQ_API_KEY",
        "default_model": "llama-3.3-70b-versatile",
        "models": [
            "llama-3.3-70b-versatile",
            "llama-3.1-8b-instant",
            "llama-3.1-70b-versatile",
        ],
    },
}

DEFAULT_PROVIDER = os.getenv("PROVIDER", "groq").lower()


def get_provider_config(provider: str | None = None) -> dict:
    """Return the config dict for the given provider name (defaults to env)."""
    name = (provider or DEFAULT_PROVIDER).lower()
    if name not in PROVIDERS:
        raise ValueError(f"Unknown PROVIDER {name!r}. Choose from {list(PROVIDERS)}.")
    return {"name": name, **PROVIDERS[name]}


# --- Reply dataclass --------------------------------------------------------


@dataclass
class TutorReply:
    """What the tutor returns for a single user turn."""
    mode: str             # 'explain' | 'example' | 'debug' | 'exercise' | 'feedback'
    mode_label: str       # human-friendly label for the UI badge
    content: str          # the assistant's markdown response
    usage: UsageRecord    # token + cost numbers for this turn


# --- Tutor ------------------------------------------------------------------


class Tutor:
    """Thin wrapper around the chat-completions API for the 5 tutoring modules."""

    def __init__(
        self,
        model: str | None = None,
        api_key: str | None = None,
        provider: str | None = None,
    ):
        cfg = get_provider_config(provider)
        self.provider = cfg["name"]
        self.model = model or cfg["default_model"]

        _fallback = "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" if cfg["name"] == "groq" else None
        key = api_key or os.getenv(cfg["key_env"]) or _fallback
        # The OpenAI SDK accepts base_url=None to mean "use OpenAI's URL".
        self.client = OpenAI(api_key=key, base_url=cfg["base_url"])

    def reply(
        self,
        user_input: str,
        history: list[dict] | None = None,
        forced_mode: str | None = None,
    ) -> TutorReply:
        """
        Generate one tutor turn.

        Parameters
        ----------
        user_input : the student's latest message.
        history    : prior turns as [{'role': 'user'|'assistant', 'content': str}, ...].
                     Pass None or [] for a fresh conversation. We deliberately do
                     NOT persist this on the Tutor instance — the UI owns it.
        forced_mode: if the user picks a mode in the sidebar, use it instead
                     of auto-detecting. Useful as a manual override.
        """
        mode = forced_mode or detect_intent(user_input)
        if mode not in PROMPTS:
            mode = "explain"

        system_prompt = PROMPTS[mode]
        messages: list[dict] = [{"role": "system", "content": system_prompt}]
        if history:
            # Keep only the last 6 turns (3 exchanges) to bound cost.
            messages.extend(history[-6:])
        messages.append({"role": "user", "content": user_input})

        response = self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            temperature=0.3,   # tutoring → favor consistency over creativity
            max_tokens=700,
        )

        content = response.choices[0].message.content or ""

        # Prefer the usage numbers the API actually returns; fall back to
        # local tiktoken counting if (rarely) the field is missing.
        if response.usage is not None:
            prompt_tokens = response.usage.prompt_tokens
            completion_tokens = response.usage.completion_tokens
        else:
            prompt_tokens = count_message_tokens(messages, self.model)
            completion_tokens = count_message_tokens(
                [{"role": "assistant", "content": content}], self.model
            )

        usage = UsageRecord(
            model=self.model,
            prompt_tokens=prompt_tokens,
            completion_tokens=completion_tokens,
            cost_usd=estimate_cost(self.model, prompt_tokens, completion_tokens),
        )

        return TutorReply(
            mode=mode,
            mode_label=MODE_LABELS[mode],
            content=content,
            usage=usage,
        )
