from pathlib import Path

import streamlit as st

from rag_core import ask, build_index

SAMPLE_FOLDER = "sample_docs"
UPLOAD_FOLDER = Path("uploaded_docs")


@st.cache_resource(show_spinner="Reading the documents...")
def get_index(folder, signature):
    return build_index(folder)


def render():
    st.subheader("📚 Document Q&A (RAG)")
    st.caption(
        "Upload documents and ask questions. The answer comes only from the "
        "documents, and the sources are shown."
    )

    uploaded_files = st.file_uploader(
        "Upload PDF or TXT files (optional)",
        type=["pdf", "txt"],
        accept_multiple_files=True,
        key="rag_upload",
    )

    folder = SAMPLE_FOLDER
    signature = "sample"
    if uploaded_files:
        UPLOAD_FOLDER.mkdir(exist_ok=True)
        for old_file in UPLOAD_FOLDER.glob("*"):
            if old_file.is_file():
                old_file.unlink()
        for f in uploaded_files:
            (UPLOAD_FOLDER / Path(f.name).name).write_bytes(f.getvalue())
        folder = str(UPLOAD_FOLDER)
        signature = "|".join(f"{f.name}:{f.size}" for f in uploaded_files)
        st.success("Using: " + ", ".join(f.name for f in uploaded_files))
    else:
        st.info("No file uploaded, so the sample documents are being used.")

    with st.form("rag_form"):
        question = st.text_input("Your question:")
        asked = st.form_submit_button("Ask", type="primary")

    if asked:
        if not question.strip():
            st.warning("Please type a question first.")
            return
        try:
            collection = get_index(folder, signature)
            with st.spinner("Searching the documents..."):
                result = ask(collection, question.strip())
            st.subheader("Answer")
            st.write(result["answer"])
            with st.expander("Sources used"):
                for source in dict.fromkeys(result["sources"]):
                    st.write("•", source)
        except Exception as error:
            st.error(f"Something went wrong: {error}")