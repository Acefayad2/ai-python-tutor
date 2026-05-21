import os
import anthropic

client = anthropic.Anthropic(api_key=os.environ.get("ANTHROPIC_API_KEY", "YOUR_API_KEY_HERE"))

SYSTEM_PROMPT = """You are an expert Python programming tutor for absolute beginners.
Your job is to make learning Python approachable, fun, and effective.

Always structure your responses using this format:
📘 Concept Explanation: (clear, simple explanation)
💻 Code Example: (annotated Python code)
🏋️ Practice Exercise: (short coding challenge)
💬 Encouragement: (motivating feedback)

Keep language simple, avoid jargon, and always encourage the student."""


def detect_mode(user_input: str) -> str:
    text = user_input.lower()
    if any(k in text for k in ["error", "bug", "wrong", "fix", "doesn't work", "not working", "traceback"]):
        return "debug"
    elif any(k in text for k in ["exercise", "practice", "challenge", "quiz", "problem"]):
        return "exercise"
    elif any(k in text for k in ["example", "show me", "demonstrate", "sample"]):
        return "example"
    elif any(k in text for k in ["explain", "what is", "what are", "how does", "tell me", "define"]):
        return "explain"
    else:
        return "feedback"


def build_mode_prompt(mode: str, user_input: str) -> str:
    templates = {
        "debug": f"The student is struggling with a bug or error. Identify the problem, explain why it happens, and show the fix step by step:\n\n{user_input}",
        "exercise": f"Create a beginner-friendly Python exercise based on this topic. Include expected output and a hint:\n\n{user_input}",
        "example": f"Provide a clear, well-commented Python code example for:\n\n{user_input}",
        "explain": f"Explain this Python concept simply for a complete beginner:\n\n{user_input}",
        "feedback": f"Provide constructive, encouraging feedback on this student input:\n\n{user_input}",
    }
    return templates[mode]


def tutor_response(messages: list, user_input: str):
    mode = detect_mode(user_input)
    prompt = build_mode_prompt(mode, user_input)
    messages.append({"role": "user", "content": prompt})

    response = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=1024,
        system=SYSTEM_PROMPT,
        messages=messages,
    )

    reply = response.content[0].text
    messages.append({"role": "assistant", "content": reply})

    in_tokens = response.usage.input_tokens
    out_tokens = response.usage.output_tokens
    return reply, mode, in_tokens, out_tokens


def print_banner():
    print("\n" + "=" * 62)
    print("       AI Python Tutor — Powered by Claude (Anthropic)")
    print("=" * 62)
    print("  I can help you:")
    print("    • Explain Python concepts          (try: 'explain loops')")
    print("    • Show code examples               (try: 'show me a list')")
    print("    • Debug your code                  (try: 'why does this error...')")
    print("    • Give you practice exercises      (try: 'give me an exercise')")
    print("    • Provide feedback on your work")
    print("\n  Commands: 'quit' to exit | 'reset' to clear session history")
    print("=" * 62 + "\n")


def main():
    print_banner()
    messages = []
    total_in = 0
    total_out = 0

    while True:
        user_input = input("You: ").strip()

        if not user_input:
            continue

        if user_input.lower() == "quit":
            cost = (total_in * 3 / 1_000_000) + (total_out * 15 / 1_000_000)
            print("\n--- Session Summary ---")
            print(f"Input tokens:   {total_in}")
            print(f"Output tokens:  {total_out}")
            print(f"Estimated cost: ${cost:.4f}")
            print("Great session! Keep practicing Python. Goodbye!\n")
            break

        if user_input.lower() == "reset":
            messages = []
            total_in = 0
            total_out = 0
            print("Session reset. Starting fresh!\n")
            continue

        reply, mode, in_tok, out_tok = tutor_response(messages, user_input)
        total_in += in_tok
        total_out += out_tok

        print(f"\nTutor [{mode.upper()} MODE]:\n{reply}")
        print(f"\n[Tokens this turn: {in_tok} in / {out_tok} out]\n")


if __name__ == "__main__":
    main()
