from io import BytesIO
from pypdf import PdfReader


def read_document(file_name, file_bytes):
    """Return all the text inside a PDF or TXT file."""
    name = file_name.lower()

    if name.endswith(".pdf"):
        reader = PdfReader(BytesIO(file_bytes))
        pages = []
        for number, page in enumerate(reader.pages, start=1):
            text = page.extract_text() or ""
            pages.append(f"[Page {number}]\n{text}")
        full_text = "\n\n".join(pages)
    elif name.endswith(".txt"):
        full_text = file_bytes.decode("utf-8", errors="ignore")
    else:
        raise ValueError("Only PDF and TXT files are supported.")

    if not full_text.strip():
        raise ValueError(
            "No readable text found. Scanned (image-only) PDFs are not supported."
        )
    return full_text