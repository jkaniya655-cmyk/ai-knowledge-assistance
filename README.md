# Task 6: AI Knowledge Assistant (Integrated Application)

One Streamlit application that combines all six internship tasks.

## Features (tabs)

- **Chat**: general AI chat using Gemini
- **Document Q&A**: answers questions from PDF/TXT documents using RAG, and shows sources
- **Document Intelligence**: summary, key points, people, dates, amounts and action items
- **Agent**: a tool-using agent that runs multi-step tasks (calculator, date tools, document tools)
- **Evaluation**: checks AI answers with a Gemini judge and Python rules, and compares prompt versions

## Technologies

Python, Streamlit, Google Gemini API, ChromaDB, pypdf, pandas

## How to run

1. Install Python 3.10 or newer.
2. Open a terminal in this folder and create a virtual environment:
   ```
   python -m venv venv
   venv\Scripts\activate
   ```
3. Install the packages:
   ```
   pip install -r requirements.txt
   ```
4. Copy `.env.example` to `.env`:
   ```
   copy .env.example .env
   ```
5. Open `.env` and add your own Gemini API key:
   ```
   GEMINI_API_KEY=your_key_here
   ```
6. Start the app:
   ```
   streamlit run app.py
   ```

## Project files

| File | Purpose |
|------|---------|
| `app.py` | Main app that loads all the tabs |
| `common.py` | Shared Gemini client and model |
| `tab_*.py` | One file per tab |
| `rag_core.py` | Document search and answering (RAG) |
| `agent.py`, `tools.py`, `document_tools.py` | Agent and its tools |
| `doc_reader.py`, `intelligence.py` | Document reading and analysis |
| `test_set.py`, `evaluator.py`, `prompt_tester.py` | Evaluation and prompt testing |
| `sample_docs/`, `benchmark_docs/` | Sample documents |

## Security

The real API key is stored only in `.env`, which is not uploaded to GitHub.

## Author

Internship project for Megsyra Solutions (AI/ML & Generative AI).
