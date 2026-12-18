import importlib

import streamlit as st

st.set_page_config(page_title="AI Knowledge Assistant", page_icon="🧠", layout="wide")

# Make the text on the light (primary) buttons black so it is easy to read
st.markdown(
    """
<style>
[data-testid^="stBaseButton-primary"],
[data-testid^="stBaseButton-primary"] *,
button[kind="primary"],
button[kind="primary"] *,
button[kind="primaryFormSubmit"],
button[kind="primaryFormSubmit"] * {
    color: #000000 !important;
    font-weight: 600 !important;
}
</style>
""",
    unsafe_allow_html=True,
)

st.title("🧠 AI Knowledge Assistant")

TABS = [
    ("💬 Chat", "tab_chat"),
    ("📚 Document Q&A", "tab_rag"),
    ("📄 Document Intelligence", "tab_intel"),
    ("🤖 Agent", "tab_agent"),
    ("🧪 Evaluation", "tab_eval"),
]

tab_objects = st.tabs([name for name, _ in TABS])

for tab, (name, module_name) in zip(tab_objects, TABS):
    with tab:
        try:
            module = importlib.import_module(module_name)
            module.render()
        except Exception as error:
            st.error(f"This tab could not load: {error}")