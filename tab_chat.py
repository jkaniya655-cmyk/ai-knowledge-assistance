
import streamlit as st
from google.genai import types

from common import MODEL, get_client, with_retry


SYSTEM_PROMPT = """You are an assistant for interns.

Rules:
1. Answer in simple English.
2. Start with a direct answer.
3. Give up to 5 bullet points when useful.
4. If you do not know something, say so.
5. Never invent dates, links, or policies.
"""


def render():
    st.subheader("💬 AI Chat")
    st.caption(
        "Ask general questions. The assistant remembers this conversation."
    )

    # Initialize chat history
    if "chat_messages" not in st.session_state:
        st.session_state.chat_messages = []

    # Display previous messages
    for message in st.session_state.chat_messages:
        with st.chat_message(message["role"]):
            st.write(message["text"])

    # Get user question
    question = st.chat_input(
        "Ask a question",
        key="chat_input"
    )

    if not question:
        return

    # Display user message
    with st.chat_message("user"):
        st.write(question)

    # Prepare conversation history
    history = st.session_state.chat_messages + [
        {"role": "user", "text": question}
    ]

    contents = [
        types.Content(
            role="user" if message["role"] == "user" else "model",
            parts=[types.Part(text=message["text"])],
        )
        for message in history
    ]

    try:
        with st.spinner("Thinking..."):

            client = get_client()

            response = with_retry(
                lambda: client.models.generate_content(
                    model=MODEL,
                    contents=contents,
                    config=types.GenerateContentConfig(
                        system_instruction=SYSTEM_PROMPT
                    ),
                )
            )

        # Get AI response
        answer = response.text or (
            "No answer was returned. Please try rephrasing."
        )

        # Display AI response
        with st.chat_message("assistant"):
            st.write(answer)

        # Save conversation history
        st.session_state.chat_messages = history + [
            {"role": "assistant", "text": answer}
        ]

    except Exception as error:
        st.error(f"Request failed: {error}")
