import streamlit as st
import anthropic
import os

st.set_page_config(page_title="PyPal — AI Python Tutor", page_icon="🐍", layout="centered")

st.markdown("""
    <style>
        .stChatMessage { border-radius: 10px; }
        .mode-badge {
            display: inline-block;
            background: #4FC3F7;
            color: #1E2761;
            font-size: 12px;
            font-weight: bold;
            padding: 2px 10px;
            border-radius: 20px;
            margin-bottom: 6px;
        }
        h1 { color: #1E2761; }
    </style>
""", unsafe_allow_html=True)

st.title("🐍 PyPal — AI Python Tutor")
st.caption("Powered by Anthropic Claude · Type naturally — no special commands needed")

SYSTEM_PROMPT = """You are an expert Python programming tutor for absolute beginners.
Your job is to make learning Python approachable, fun, and effective.

Always structure your responses using this format:
📘 Concept Explanation: (clear, simple explanation)
💻 Code Example: (annotated Python code)
🏋️ Practice Exercise: (short coding challenge)
💬 Encouragement: (motivating feedback)

Keep language simple, avoid jargon, and always encourage the student."""

def detect_mode(text):
    t = text.lower()
    if any(k in t for k in ["error", "bug", "wrong", "fix", "doesn't work", "not working", "traceback"]):
        return "🔧 Debug Mode"
    elif any(k in t for k in ["exercise", "practice", "challenge", "quiz", "problem"]):
        return "🏋️ Exercise Mode"
    elif any(k in t for k in ["example", "show me", "demonstrate", "sample"]):
        return "💻 Example Mode"
    elif any(k in t for k in ["explain", "what is", "what are", "how does", "tell me", "define"]):
        return "📘 Explain Mode"
    else:
        return "💬 Feedback Mode"

def build_prompt(mode, user_input):
    templates = {
        "🔧 Debug Mode":    f"The student has a bug or error. Identify the problem, explain why it happens, and show the corrected code:\n\n{user_input}",
        "🏋️ Exercise Mode": f"Create a beginner-friendly Python exercise on this topic. Include expected output and a hint:\n\n{user_input}",
        "💻 Example Mode":  f"Provide a clear, well-commented Python code example for:\n\n{user_input}",
        "📘 Explain Mode":  f"Explain this Python concept simply for a complete beginner:\n\n{user_input}",
        "💬 Feedback Mode": f"Provide constructive, encouraging feedback on this student input:\n\n{user_input}",
    }
    return templates[mode]

# ── Session state ──────────────────────────────────────────────
if "messages" not in st.session_state:
    st.session_state.messages = []
if "total_in" not in st.session_state:
    st.session_state.total_in = 0
if "total_out" not in st.session_state:
    st.session_state.total_out = 0

# ── API key ────────────────────────────────────────────────────
api_key = os.environ.get("ANTHROPIC_API_KEY", "")
if not api_key:
    api_key = st.sidebar.text_input("Anthropic API Key", type="password", placeholder="sk-ant-...")
    if not api_key:
        st.info("Enter your Anthropic API key in the sidebar to get started.")
        st.stop()

client = anthropic.Anthropic(api_key=api_key)

# ── Sidebar stats ──────────────────────────────────────────────
with st.sidebar:
    st.markdown("### 📊 Session Stats")
    total_in  = st.session_state.total_in
    total_out = st.session_state.total_out
    cost = (total_in * 3 / 1_000_000) + (total_out * 15 / 1_000_000)
    st.metric("Input Tokens",  f"{total_in:,}")
    st.metric("Output Tokens", f"{total_out:,}")
    st.metric("Est. Cost",     f"${cost:.4f}")
    if st.button("🔄 Reset Session"):
        st.session_state.messages = []
        st.session_state.total_in = 0
        st.session_state.total_out = 0
        st.rerun()

    st.markdown("---")
    st.markdown("### 💡 Try saying...")
    st.markdown("""
- `explain what a list is`
- `show me a for loop`
- `my code has an error`
- `give me an exercise`
- `here is my code: print('hi')`
""")

# ── Chat history ───────────────────────────────────────────────
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        if msg["role"] == "assistant" and "mode" in msg:
            st.markdown(f'<span class="mode-badge">{msg["mode"]}</span>', unsafe_allow_html=True)
        st.markdown(msg["content"])

# ── Input ──────────────────────────────────────────────────────
if user_input := st.chat_input("Ask me anything about Python..."):
    mode = detect_mode(user_input)
    prompt = build_prompt(mode, user_input)

    st.session_state.messages.append({"role": "user", "content": user_input})
    with st.chat_message("user"):
        st.markdown(user_input)

    api_messages = []
    for m in st.session_state.messages:
        if m["role"] == "user":
            api_messages.append({"role": "user", "content": m.get("prompt", m["content"])})
        else:
            api_messages.append({"role": "assistant", "content": m["content"]})

    api_messages[-1] = {"role": "user", "content": prompt}

    with st.chat_message("assistant"):
        st.markdown(f'<span class="mode-badge">{mode}</span>', unsafe_allow_html=True)
        with st.spinner("Thinking..."):
            response = client.messages.create(
                model="claude-sonnet-4-6",
                max_tokens=1024,
                system=SYSTEM_PROMPT,
                messages=api_messages,
            )
        reply = response.content[0].text
        st.markdown(reply)

    st.session_state.total_in  += response.usage.input_tokens
    st.session_state.total_out += response.usage.output_tokens

    st.session_state.messages.append({
        "role": "assistant",
        "content": reply,
        "mode": mode,
        "prompt": prompt
    })
