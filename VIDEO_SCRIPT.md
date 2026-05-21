# Video Demo Script — PyPal AI Python Tutor

**Target length:** 3 to 4 minutes. Anything past 5 minutes risks losing the grader.
**Recording tool:** anything that captures screen + voice (Loom, OBS, QuickTime).
**Before you hit record:**
- Have `streamlit run app.py` already running so the page is loaded.
- Have a terminal open in the project folder for the evaluation step at the end.
- Close other tabs / notifications.

The rubric for the 30-point video demo asks for three things, in this order:
1. **System introduction**
2. **Test example for each of the 5 functions**
3. **Performance evaluation**

The script below maps one-to-one onto those three blocks.

---

## Scene 1 — Intro (~30 seconds)

**On screen:** The Streamlit app, freshly loaded.

**Say:**
> Hi, I'm [Your Name]. This is PyPal, my AI tutor for introductory Python programming, built for the final project. It uses Groq's hosted Llama 3.3 70B through an OpenAI-compatible API, with a Streamlit chat UI on top. The whole project lives in roughly 400 lines of Python. PyPal covers the five core tutoring modules from the project brief — concept explanation, code examples, debugging, exercise generation, and feedback. Let me walk through one example of each.

**Pointer cue:** briefly highlight the sidebar so the grader sees the provider name, the model dropdown, and the cost counter starting at zero.

---

## Scene 2 — Five module demos (~2 minutes total, ~25 sec each)

For each module: type the prompt, wait for the response, and read **one sentence** about what the tutor is doing well. Don't read the full response out loud — let the grader see it.

### 2a. Concept Explainer

**Type into chat:**
```
Explain what a Python function is.
```

**Say (while it generates):**
> The intent router detected the keyword "explain" and routed to the Concept Explainer mode. Notice the response is broken into four labeled sections: Concept Explanation, Code Example, Practice Exercise, and Feedback. That structure is forced by the system prompt so the student always knows where to look.

### 2b. Code Example Generator

**Type:**
```
Show me an example of a for loop.
```

**Say:**
> "Show me an example" routes to the Code Example Generator. This mode swaps the third section for a line-by-line walkthrough, so the student sees not just the code but what each line does.

### 2c. Error Debugger

**Type:**
````
Why doesn't my code work?
```python
for i in range(3)
    print(i)
```
````

**Say:**
> The router sees a fenced code block plus the word "doesn't work" and switches to the Error Debugger. Importantly, the prompt tells the model not to just rewrite the code — instead it names the bug, explains why Python fails on that line, and gives the fix marked with a hash-FIX comment.

### 2d. Exercise Creator

**Type:**
```
Give me a beginner exercise about while loops.
```

**Say:**
> "Exercise" routes to the Exercise Creator. It returns a self-contained problem, a worked example input and output, a hint that doesn't give away the solution, and a prompt to paste an attempt back for feedback.

### 2e. Feedback Provider

**Type:**
````
Can you give me feedback on my code?
```python
def add(a, b):
    return a - b
```
````

**Say:**
> The router sees a code block plus the word "feedback" and picks the Feedback Provider mode. The model identifies the bug — subtraction instead of addition — but starts with what's working before giving the correction, and ends with one line of encouragement.

### 2f. Tokenization sidebar (~15 sec)

**On screen:** Open the sidebar expander labeled "See how your last message was tokenized."

**Say:**
> The sidebar also shows tokenization for the last message — the first 20 tokens and their integer IDs from cl100k_base. The model bills per token, so the cost counter at the top updates after every turn. Right now the whole session has cost less than half a cent.

---

## Scene 3 — Performance evaluation (~30 seconds)

**On screen:** Switch to the terminal.

**Type:**
```
python evaluate.py
```

**Say (while it runs):**
> For the performance evaluation, I built a small harness — evaluate.py — that runs the same five demo prompts and checks two things: that the intent router picked the right mode, and that the response contains every required Markdown section. It also prints total tokens and total dollar cost.

**Wait for output. Read aloud:**
> Five out of five modules passed. Total tokens around three thousand. Total cost — well under a cent.

---

## Scene 4 — Close (~10 seconds)

**Say:**
> All the code, the report, and this evaluation harness are in the GitHub repo linked in my submission. Thanks for watching.

**End recording.**

---

## Pre-flight checklist

Run through this before you hit record. Five minutes here saves a re-take.

- [ ] `.env` contains `PROVIDER=groq` and a valid `GROQ_API_KEY`
- [ ] `streamlit run app.py` runs without errors and you can chat
- [ ] `python evaluate.py` returns 5/5 passing
- [ ] Browser zoom set so the chat is readable on the recording (try 125%)
- [ ] Notification Do-Not-Disturb is on
- [ ] You've practiced each prompt once so typing flows
- [ ] Recording resolution is at least 1080p

## If something fails on camera

Don't re-record from the top. The grader cares that the system works, not that the demo was perfect. If a module misbehaves once, clear the conversation in the sidebar, re-type the prompt, and continue.

## Total time budget

| Scene | Target |
|---|---|
| Intro | 0:30 |
| Five modules | 2:00 |
| Tokenization sidebar | 0:15 |
| Performance evaluation | 0:30 |
| Close | 0:10 |
| **Total** | **~3:25** |
