"""
PyPal evaluation harness.

Runs the five canonical demo prompts (one per Core Tutoring Module) and
checks each response for the module's required Markdown section headings.
Prints a pass/fail report plus total tokens and dollar cost.

Usage (from the repo root, with .env populated):

    python evaluate.py

This is what we point at in the video demo to satisfy the "demonstrate the
performance evaluation" item in the rubric.
"""

from __future__ import annotations

import sys

from dotenv import load_dotenv

from src.tutor import Tutor

load_dotenv()

# Each test case: (mode, user message, list of section headings that MUST
# appear in the response). We deliberately use the rule-based intent
# detector — that way the test also verifies routing, not just generation.
TEST_CASES = [
    (
        "explain",
        "Explain what a Python function is.",
        ["Concept Explanation", "Code Example", "Practice Exercise", "Feedback"],
    ),
    (
        "example",
        "Show me an example of a for loop.",
        ["Concept Explanation", "Code Example", "Line-by-Line Walkthrough", "Practice Exercise"],
    ),
    (
        "debug",
        "Why doesn't my code work?\n```python\nfor i in range(3)\n    print(i)\n```",
        ["What I See", "The Bug", "Why It Fails", "The Fix", "Try This Next"],
    ),
    (
        "exercise",
        "Give me a beginner exercise about while loops.",
        ["Problem", "Example Input", "Hint", "When You're Done"],
    ),
    (
        "feedback",
        "Can you give me feedback on my code?\n```python\ndef add(a, b):\n    return a - b\n```",
        ["What's Working", "What To Improve", "Suggested Revision", "Encouragement"],
    ),
]


def check_sections(text: str, required: list[str]) -> tuple[bool, list[str]]:
    """Return (passed, list_of_missing_section_headings)."""
    # Match generously — the model may render headings slightly differently
    # (### vs ####, with/without numbering), so we do a substring check.
    missing = [h for h in required if h.lower() not in text.lower()]
    return (len(missing) == 0, missing)


def main() -> int:
    print("PyPal evaluation\n" + "=" * 50)
    tutor = Tutor()
    print(f"Provider: {tutor.provider}    Model: {tutor.model}\n")

    passed = 0
    total_tokens = 0
    total_cost = 0.0

    for expected_mode, prompt, required in TEST_CASES:
        reply = tutor.reply(prompt)
        ok_sections, missing = check_sections(reply.content, required)
        ok_routing = reply.mode == expected_mode
        ok = ok_sections and ok_routing
        passed += int(ok)
        total_tokens += reply.usage.total_tokens
        total_cost += reply.usage.cost_usd

        status = "PASS" if ok else "FAIL"
        print(f"[{status}] {expected_mode:<8}  routed={reply.mode:<8}  "
              f"tokens={reply.usage.total_tokens:>4}  cost=${reply.usage.cost_usd:.5f}")
        if not ok_routing:
            print(f"         routing mismatch: expected {expected_mode}, got {reply.mode}")
        if missing:
            print(f"         missing sections: {missing}")

    print("\n" + "=" * 50)
    print(f"Result: {passed}/{len(TEST_CASES)} modules passed")
    print(f"Total tokens: {total_tokens:,}")
    print(f"Total cost:   ${total_cost:.5f}")
    return 0 if passed == len(TEST_CASES) else 1


if __name__ == "__main__":
    sys.exit(main())
