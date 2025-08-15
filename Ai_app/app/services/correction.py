from typing import Tuple
from io import BytesIO
from docx import Document
import language_tool_python

_tool = language_tool_python.LanguageToolPublicAPI('en-US')


def apply_corrections(text: str, strategy: str = "auto") -> Tuple[str, int]:
    matches = _tool.check(text)
    corrected = language_tool_python.utils.correct(text, matches)

    # Strategy tuning: conservative -> apply only if 1 suggestion; aggressive -> accept first suggestion regardless
    if strategy == "conservative":
        filtered = []
        for m in matches:
            if m.replacements and len(m.replacements) == 1:
                filtered.append(m)
        corrected = language_tool_python.utils.correct(text, filtered)
    elif strategy == "aggressive":
        # Already aggressive by default; could be extended to paraphrasing.
        pass

    # Count changed sentences (best-effort)
    orig_sentences = [s.strip() for s in text.split('.') if s.strip()]
    new_sentences = [s.strip() for s in corrected.split('.') if s.strip()]
    changed = sum(1 for a, b in zip(orig_sentences, new_sentences) if a != b)
    return corrected, changed


def to_docx(text: str) -> bytes:
    doc = Document()
    for para in text.split('\n'):
        doc.add_paragraph(para)
    buf = BytesIO()
    doc.save(buf)
    return buf.getvalue()