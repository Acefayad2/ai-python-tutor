"""
Intent detection.

The handout suggests a simple keyword-based router (see Step 4 -> Handling
Different Input Types). We keep that approach but make it a bit more robust:

  1. If the message contains a Python code block (``` ... ```), we look at
     the surrounding text to choose between 'debug' and 'feedback'.
  2. Otherwise we look for trigger keywords for explain / example / exercise.
  3. If nothing matches, we fall back to 'explain' (the safest default for
     beginners who just typed a topic name like "loops").

Keeping intent detection rule-based (not LLM-based) is intentional:
  - It's free and instant — no extra API call.
  - It's easy to explain in the report and demo.
  - It's easy for the user to override from the sidebar if it gets it wrong.
"""

from __future__ import annotations

import re

CODE_FENCE = re.compile(r"```(?:python)?\s*([\s\S]*?)```", re.IGNORECASE)

DEBUG_HINTS = (
    "error", "traceback", "exception", "doesn't work", "doesnt work",
    "not working", "broken", "bug", "fix", "debug", "wrong",
)
FEEDBACK_HINTS = (
    "feedback", "review", "check my", "is this right", "did i", "how did i do",
    "is this correct", "grade",
)
EXAMPLE_HINTS = (
    "example", "show me", "demonstrate", "sample", "illustrate",
)
EXERCISE_HINTS = (
    "exercise", "practice", "problem", "challenge", "give me a question",
    "quiz me",
)
EXPLAIN_HINTS = (
    "explain", "what is", "what's", "what are", "how does", "tell me about",
    "teach me", "define",
)


def _contains_any(text: str, hints: tuple[str, ...]) -> bool:
    lower = text.lower()
    return any(h in lower for h in hints)


def detect_intent(user_input: str) -> str:
    """
    Return one of: 'explain', 'example', 'debug', 'exercise', 'feedback'.

    Order of checks matters — a message can contain multiple hints
    (e.g. "here's my exercise attempt, can you give me feedback?") and we
    want the most specific match to win.
    """
    text = user_input.strip()
    if not text:
        return "explain"

    has_code = bool(CODE_FENCE.search(text)) or _looks_like_python(text)

    # Code present → either debug or feedback.
    if has_code:
        if _contains_any(text, FEEDBACK_HINTS):
            return "feedback"
        if _contains_any(text, DEBUG_HINTS):
            return "debug"
        # Default for "here is some code" with no clear ask: debug it.
        return "debug"

    # No code. Check intent words in priority order.
    if _contains_any(text, EXERCISE_HINTS):
        return "exercise"
    if _contains_any(text, EXAMPLE_HINTS):
        return "example"
    if _contains_any(text, FEEDBACK_HINTS):
        return "feedback"
    if _contains_any(text, EXPLAIN_HINTS):
        return "explain"

    # Fall back to 'explain' for bare topic queries like "loops".
    return "explain"


def _looks_like_python(text: str) -> bool:
    """
    Heuristic: detect inline Python even when the user forgets code fences.

    We don't want false positives on plain prose, so we require at least
    two distinct Python-ish signals.
    """
    signals = 0
    if re.search(r"\bdef\s+\w+\s*\(", text):
        signals += 1
    if re.search(r"\bprint\s*\(", text):
        signals += 1
    if re.search(r"\bfor\s+\w+\s+in\s+", text):
        signals += 1
    if re.search(r"\bif\s+.+:\s*$", text, re.MULTILINE):
        signals += 1
    if re.search(r"^\s{2,}\S", text, re.MULTILINE):  # indented lines
        signals += 1
    return signals >= 2
