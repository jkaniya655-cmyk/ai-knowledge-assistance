from pathlib import Path

from doc_reader import read_document
from intelligence import analyze_document

# The agent may ONLY open files inside this folder
DOCS_FOLDER = Path(__file__).parent / "sample_docs"
MAX_READ_CHARS = 8000  # keeps very long text from overloading the model


def _load_text(file_name):
    """Opens a file from sample_docs and returns its text."""
    # .name removes any folder parts, so '../.env' becomes just '.env'
    safe_name = Path(file_name).name
    file_path = DOCS_FOLDER / safe_name
    if not file_path.is_file():
        raise FileNotFoundError(f"File '{safe_name}' was not found in sample_docs.")
    return read_document(safe_name, file_path.read_bytes())


def list_documents() -> dict:
    """Lists the PDF and TXT files the agent is allowed to open."""
    if not DOCS_FOLDER.is_dir():
        return {"status": "error", "message": "The sample_docs folder does not exist."}
    files = sorted(
        item.name
        for item in DOCS_FOLDER.iterdir()
        if item.suffix.lower() in (".pdf", ".txt")
    )
    return {"status": "success", "files": files}


def read_document_text(file_name: str) -> dict:
    """Reads the text of a PDF or TXT document, for example 'sample.txt'."""
    try:
        text = _load_text(file_name)
        return {"status": "success", "text": text[:MAX_READ_CHARS]}
    except Exception as error:
        return {"status": "error", "message": str(error)}


def summarize_document(file_name: str) -> dict:
    """Summarizes a PDF or TXT document and lists its key points."""
    try:
        details = analyze_document(_load_text(file_name))
        return {
            "status": "success",
            "document_type": details.get("document_type", ""),
            "summary": details.get("summary", ""),
            "key_points": details.get("key_points", []),
        }
    except Exception as error:
        return {"status": "error", "message": str(error)}


def extract_details(file_name: str) -> dict:
    """Extracts people, organizations, dates, amounts and action items from a document."""
    try:
        details = analyze_document(_load_text(file_name))
        return {
            "status": "success",
            "people": details.get("people", []),
            "organizations": details.get("organizations", []),
            "dates": details.get("dates", []),
            "amounts": details.get("amounts", []),
            "action_items": details.get("action_items", []),
        }
    except Exception as error:
        return {"status": "error", "message": str(error)}