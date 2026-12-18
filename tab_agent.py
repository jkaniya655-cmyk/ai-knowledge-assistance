from pathlib import Path

import streamlit as st

from agent import run_agent
from document_tools import DOCS_FOLDER, list_documents

EXAMPLES = [
    "How many days are left from today until 2026-12-19, and how many hours is that?",
    "List the documents, then summarize sample.txt.",
    "Extract the important details from sample.txt and count how many dates it mentions.",
    "What is (250 + 150) / 4 ?",
]


def render():
    st.subheader("🤖 Tool-Using AI Agent")
    st.caption(
        "Type an instruction. The agent chooses tools, runs them step by step, "
        "and shows everything it did."
    )

    with st.expander("📄 Documents and tools the agent can use"):
        uploaded = st.file_uploader(
            "Add a PDF or TXT file", type=["pdf", "txt"], key="agent_upload"
        )
        if uploaded is not None:
            DOCS_FOLDER.mkdir(exist_ok=True)
            save_name = Path(uploaded.name).name
            (DOCS_FOLDER / save_name).write_bytes(uploaded.getvalue())
            st.success(f"Saved {save_name}")

        files = list_documents().get("files", [])
        st.write("Files the agent can use: " + ", ".join(files))
        st.write(
            "Tools: calculator, get_current_datetime, days_between_dates, "
            "list_documents, read_document_text, summarize_document, extract_details"
        )

    if "agent_request" not in st.session_state:
        st.session_state["agent_request"] = ""

    st.write("Try an example:")
    for number, example in enumerate(EXAMPLES):
        if st.button(example, key=f"agent_example_{number}"):
            st.session_state["agent_request"] = example

    with st.form("agent_form"):
        request = st.text_input("Your instruction:", key="agent_request")
        run_clicked = st.form_submit_button("Run Agent", type="primary")

    if not run_clicked:
        return
    if not request.strip():
        st.warning("Please type an instruction first.")
        return

    try:
        with st.spinner("The agent is working..."):
            answer, steps = run_agent(request)

        st.markdown("### 🔍 What the agent did")
        if not steps:
            st.info("The agent answered directly without using any tool.")
        for s in steps:
            with st.expander(f"Step {s['step']}: {s['tool']}"):
                st.write("**Inputs:**")
                st.json(s["inputs"])
                st.write("**Output:**")
                st.json(s["output"])

        st.markdown("### ✅ Final answer")
        st.write(answer)
    except Exception as error:
        st.error(f"Something went wrong: {error}")