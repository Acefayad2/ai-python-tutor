"""
PyPal — Streamlit chat UI.

Run with:
    streamlit run app.py

Expects an OPENAI_API_KEY in the environment (or in a .env file —
see .env.example).
"""

from __future__ import annotations

import os

import streamlit as st
from dotenv import load_dotenv

from src.cost import explain_tokenization
from src.prompts import MODE_LABELS
from src.tutor import Tutor, get_provider_config

load_dotenv()  # pull OPENAI_API_KEY from .env if present

st.set_page_config(page_title="PyPal — Python Tutor", page_icon=":robot_face:")

# ----- Session state --------------------------------------------------------

if "messages" not in st.session_state:
    # The visible chat transcript. We use a separate list for the tutor's
    # message history so we can store extra metadata (mode, usage) for the UI
    # without sending it back to the model.
    st.session_state.messages = []

if "total_tokens" not in st.session_state:
    st.session_state.total_tokens = 0
if "total_cost" not in st.session_state:
    st.session_state.total_cost = 0.0
if "last_usage" not in st.session_state:
    st.session_state.last_usage = None

# ----- Sidebar --------------------------------------------------------------

with st.sidebar:
    st.header("PyPal settings")

    provider_cfg = get_provider_config()
    st.caption(f"Provider: **{provider_cfg['name']}**  (set PROVIDER in .env to change)")

    model = st.selectbox(
        "Model",
        provider_cfg["models"],
        index=0,
        help="Models exposed by the current provider. Switch providers in .env.",
    )

    mode_override = st.selectbox(
        "Mode (auto-detect by default)",
        ["auto", "explain", "example", "debug", "exercise", "feedback"],
        index=0,
        help="Pick a mode to force it. 'auto' uses keyword detection on your message.",
    )

    if st.button("Clear conversation"):
        st.session_state.messages = []
        st.session_state.total_tokens = 0
        st.session_state.total_cost = 0.0
        st.session_state.last_usage = None
        st.rerun()

    st.divider()
    st.subheader("Token + cost analysis")
    st.caption("Required by the rubric. Updated after every reply.")
    st.metric("Tokens used this session", f"{st.session_state.total_tokens:,}")
    st.metric("Estimated cost (USD)", f"${st.session_state.total_cost:.5f}")
    if st.session_state.last_usage:
        u = st.session_state.last_usage
        st.caption(
            f"Last turn — prompt: {u.prompt_tokens}, "
            f"completion: {u.completion_tokens}, "
            f"cost: ${u.cost_usd:.5f}"
        )

    st.divider()
    with st.expander("See how your last message was tokenized"):
        last_user_msg = next(
            (m["content"] for m in reversed(st.session_state.messages) if m["role"] == "user"),
            None,
        )
        if last_user_msg:
            info = explain_tokenization(last_user_msg, model=model)
            st.write(f"**Total tokens in your message:** {info['total_tokens']}")
            st.write("**First tokens (id → text):**")
            for tid, piece in info["shown"]:
                st.code(f"{tid:>6}  {piece!r}", language=None)
            if info["truncated"]:
                st.caption("…(more tokens not shown)")
        else:
            st.caption("Send a message first, then come back here.")

# ----- Main pane ------------------------------------------------------------

st.title(":robot_face: PyPal — your AI Python tutor")
st.caption(
    "Ask about a concept, paste broken code, request an example or exercise, "
    "or share your attempt for feedback."
)

# Sanity check: API key present for the selected provider?
key_env = provider_cfg["key_env"]
if not os.getenv(key_env):
    st.error(
        f"No {key_env} found. Copy `.env.example` to `.env` and add your key, "
        "then re-run `streamlit run app.py`."
    )
    st.stop()

# Lazily build the tutor so model changes in the sidebar take effect.
tutor = Tutor(model=model)

# Replay the existing transcript.
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        if msg["role"] == "assistant" and msg.get("mode_label"):
            st.caption(f"Mode: {msg['mode_label']}")
        st.markdown(msg["content"])

# Chat input.
user_input = st.chat_input("Ask PyPal anything about Python…")
if user_input:
    st.session_state.messages.append({"role": "user", "content": user_input})
    with st.chat_message("user"):
        st.markdown(user_input)

    # Build the history we send to the model (text-only).
    history = [
        {"role": m["role"], "content": m["content"]}
        for m in st.session_state.messages
        if m["role"] in ("user", "assistant")
    ][:-1]  # drop the message we just appended; reply() appends it itself

    forced = None if mode_override == "auto" else mode_override

    with st.chat_message("assistant"):
        with st.spinner(f"PyPal is thinking… ({MODE_LABELS.get(forced or 'explain', 'auto')})"):
            try:
                reply = tutor.reply(user_input, history=history, forced_mode=forced)
            except Exception as e:  # noqa: BLE001 — surface any API issue to the user
                st.error(f"Sorry — the model call failed: {e}")
                st.stop()

        st.caption(f"Mode: {reply.mode_label}")
        st.markdown(reply.content)

    # Persist for replay + update the cost counters.
    st.session_state.messages.append(
        {
            "role": "assistant",
            "content": reply.content,
            "mode": reply.mode,
            "mode_label": reply.mode_label,
        }
    )
    st.session_state.total_tokens += reply.usage.total_tokens
    st.session_state.total_cost += reply.usage.cost_usd
    st.session_state.last_usage = reply.usage
    st.rerun()
