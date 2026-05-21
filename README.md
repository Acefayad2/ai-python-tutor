# PyPal — AI Python Tutor

An AI-powered tutoring system for introductory Python programming, built with Anthropic's Claude API.

## Setup

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

2. Set your API key:
   ```bash
   export ANTHROPIC_API_KEY=your_key_here
   ```

3. Run the tutor:
   ```bash
   python ai_tutor.py
   ```

## Features

| Module | Trigger Keywords | Example |
|---|---|---|
| Concept Explainer | explain, what is, how does | "Explain what a function does" |
| Code Example Generator | example, show me, demonstrate | "Show me a for loop" |
| Error Debugger | error, bug, doesn't work | "Why doesn't my code work?" |
| Exercise Creator | exercise, practice, challenge | "Give me a while loop exercise" |
| Feedback Provider | (default mode) | "Here is my code: ..." |

## Commands

- `quit` — exit and print session token usage + cost estimate
- `reset` — clear conversation history and start fresh

## Model

Uses `claude-sonnet-4-6` via the Anthropic Messages API with conversation memory across turns.
