import json

import streamlit as st

from doc_reader import read_document
from intelligence import analyze_document


def show_list(title, items):
    st.markdown(f"**{title}**")
    if items:
        for item in items:
            st.write("•", item)
    else:
        st.caption("Nothing found in this document.")


def render():
    st.subheader("📄 Document Intelligence")
    st.caption("Upload a PDF or TXT file to get a summary and key details.")

    uploaded = st.file_uploader(
        "Choose a document", type=["pdf", "txt"], key="intel_upload"
    )
    if uploaded is None:
        return

    try:
        text = read_document(uploaded.name, uploaded.getvalue())
    except ValueError as error:
        st.error(str(error))
        return

    st.success(f"Read {len(text):,} characters from {uploaded.name}")
    with st.expander("Show extracted text"):
        st.text(text[:5000])

    if st.button("Analyze document", key="intel_button"):
        with st.spinner("Gemini is reading your document..."):
            try:
                result = analyze_document(text)
            except Exception as error:
                st.error(f"Could not analyze the document: {error}")
                return

        st.header(result.get("document_type", "Document"))
        st.markdown("**Summary**")
        st.write(result.get("summary", ""))
        show_list("Key points", result.get("key_points", []))

        col1, col2 = st.columns(2)
        with col1:
            show_list("People", result.get("people", []))
            show_list("Dates", result.get("dates", []))
        with col2:
            show_list("Organizations", result.get("organizations", []))
            show_list("Amounts", result.get("amounts", []))
        show_list("Action items", result.get("action_items", []))

        st.download_button(
            "Download results (JSON)",
            data=json.dumps(result, indent=2, ensure_ascii=False),
            file_name="analysis.json",
            key="intel_download",
        )