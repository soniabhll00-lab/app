from pathlib import Path
from typing import Tuple
from io import BytesIO

from docx import Document
from pdfminer.high_level import extract_text as pdf_extract_text


def extract_text_from_docx(file_bytes: bytes) -> str:
    f = BytesIO(file_bytes)
    doc = Document(f)
    return "\n".join([para.text for para in doc.paragraphs])


def extract_text_from_pdf(file_bytes: bytes) -> str:
    # pdfminer.six works with file paths or file-like objects
    f = BytesIO(file_bytes)
    text = pdf_extract_text(f)
    return text or ""


def extract_text(filename: str, file_bytes: bytes) -> Tuple[str, str]:
    suffix = Path(filename).suffix.lower()
    if suffix == ".docx":
        return extract_text_from_docx(file_bytes), "docx"
    elif suffix == ".pdf":
        return extract_text_from_pdf(file_bytes), "pdf"
    else:
        raise ValueError("Unsupported format")