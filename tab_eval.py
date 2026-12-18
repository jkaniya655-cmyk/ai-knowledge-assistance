from pathlib import Path

import pandas as pd
import streamlit as st

from evaluator import evaluate_all, judge
from prompt_tester import PROMPTS, average
from rag_core import ask, build_index

BENCHMARK_FOLDER = "benchmark_docs"
UPLOAD_FOLDER = Path("uploaded_eval")


@st.cache_resource(show_spinner="Reading the documents...")
def get_index(folder, signature):
    return build_index(folder)


def render():
    st.subheader("🧪 AI Response Evaluation and Hallucination Check")
    st.caption(
        "Each answer is checked by Gemini acting as a judge. The benchmark also "
        "uses fixed Python rules."
    )

    with st.expander("Settings: your own document and prompt (optional)"):
        uploaded_files = st.file_uploader(
            "Upload PDF or TXT files",
            type=["pdf", "txt"],
            accept_multiple_files=True,
            key="eval_upload",
        )
        custom_prompt = st.text_area(
            "Type your own instruction for the AI",
            height=100,
            key="eval_prompt",
            placeholder="Example: Answer in one short sentence using only the document.",
        )

    own_folder = BENCHMARK_FOLDER
    own_signature = "benchmark"
    if uploaded_files:
        UPLOAD_FOLDER.mkdir(exist_ok=True)
        for old_file in UPLOAD_FOLDER.glob("*"):
            if old_file.is_file():
                old_file.unlink()
        for f in uploaded_files:
            (UPLOAD_FOLDER / Path(f.name).name).write_bytes(f.getvalue())
        own_folder = str(UPLOAD_FOLDER)
        own_signature = "|".join(f"{f.name}:{f.size}" for f in uploaded_files)
        st.success("Live Evaluation is using: " + ", ".join(f.name for f in uploaded_files))
    else:
        st.info("Live Evaluation is using the benchmark sample document.")

    prompts = dict(PROMPTS)
    if custom_prompt.strip():
        prompts["Custom"] = custom_prompt.strip()

    live_tab, bench_tab = st.tabs(["🔎 Live Evaluation", "📋 Benchmark Test Suite"])

    # ----- Live Evaluation -----
    with live_tab:
        with st.form("eval_live_form"):
            own_question = st.text_input("Your question:")
            own_version = st.selectbox("Prompt version to use:", list(prompts))
            own_clicked = st.form_submit_button("Ask and check", type="primary")

        if own_clicked:
            if not own_question.strip():
                st.warning("Please type a question first.")
            else:
                try:
                    collection = get_index(own_folder, own_signature)
                    with st.spinner("The AI is answering and being checked..."):
                        result = ask(collection, own_question.strip(), prompts[own_version])
                        expected_text = (
                            "Not given. Judge only whether every claim in the AI answer "
                            "is supported by the document."
                        )
                        marks = judge(
                            {"question": own_question.strip(), "expected": expected_text},
                            result,
                        )

                    st.markdown("### AI answer")
                    st.write(result["answer"])
                    st.markdown("### Gemini judge")
                    if marks is None:
                        st.warning("The judge could not mark this answer. Please try again.")
                    else:
                        st.write(
                            f"**Scores:** correctness {marks.get('correctness', '-')}, "
                            f"relevance {marks.get('relevance', '-')}, "
                            f"completeness {marks.get('completeness', '-')}"
                        )
                        if marks.get("hallucination"):
                            st.error("Hallucination found: the answer has claims the document does not support.")
                        else:
                            st.success("No hallucination found.")
                        st.write(f"**Reason:** {marks.get('reason', '')}")
                    with st.expander("Sources used"):
                        st.write(", ".join(dict.fromkeys(result["sources"])))
                except Exception as error:
                    st.error(f"Something went wrong: {error}")

    # ----- Benchmark -----
    with bench_tab:
        st.caption(
            "The 6 benchmark questions are written for the benchmark sample "
            "document, so this always uses that document."
        )
        chosen = st.multiselect(
            "Prompt versions to test", list(prompts), default=["A_strict"], key="eval_versions"
        )
        st.caption("Each version asks 6 questions. Testing more versions takes longer.")
        run_clicked = st.button("▶️ Run evaluation", type="primary", key="eval_run")

        if run_clicked:
            if not chosen:
                st.warning("Please choose at least one prompt version.")
            else:
                try:
                    collection = get_index(BENCHMARK_FOLDER, "benchmark")
                    all_rows = []
                    for name in chosen:
                        with st.spinner(f"Testing {name} (this can take a few minutes)..."):
                            all_rows.extend(evaluate_all(collection, prompts[name], label=name))
                    st.session_state["eval_rows"] = all_rows
                except Exception as error:
                    st.error(f"Something went wrong: {error}")

        rows = st.session_state.get("eval_rows")
        if rows:
            df = pd.DataFrame(rows)
            st.markdown("### 📊 Prompt comparison")
            summary = []
            for name in df["prompt_version"].unique():
                part = [r for r in rows if r["prompt_version"] == name]
                passed = sum(1 for r in part if r["verdict"] == "PASS")
                halluc = sum(1 for r in part if r["hallucination"] is True)
                summary.append(
                    {
                        "Prompt version": name,
                        "Passed": f"{passed} / {len(part)}",
                        "Hallucinations found": halluc,
                        "Average correctness": average(part, "correctness"),
                        "Average relevance": average(part, "relevance"),
                        "Average completeness": average(part, "completeness"),
                    }
                )
            st.table(pd.DataFrame(summary))

            st.markdown("### 🔍 Every question")
            for r in rows:
                icon = "✅" if r["verdict"] == "PASS" else "❌"
                with st.expander(f"{icon} {r['prompt_version']} | {r['id']} | {r['verdict']}"):
                    st.write(f"**Question:** {r['question']}")
                    st.write(f"**Correct answer:** {r['expected']}")
                    st.write(f"**AI answer:** {r['ai_answer']}")
                    st.write(f"**Python check:** {r['python_check']} ({r['python_note']})")
                    st.write(f"**Hallucination:** {r['hallucination']}")
                    st.write(f"**Judge reason:** {r['judge_reason']}")

            st.download_button(
                "⬇️ Download results as CSV",
                df.to_csv(index=False).encode("utf-8"),
                file_name="task6_results.csv",
                mime="text/csv",
                key="eval_download",
            )
        else:
            st.info("Choose prompt versions, then click Run evaluation.")