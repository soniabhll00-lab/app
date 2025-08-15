import os
import re
from pathlib import Path

ALLOWED_EXTS = {".pdf", ".docx"}
MAX_BYTES = 20 * 1024 * 1024  # 20 MB

SAFE_BASENAME_RE = re.compile(r"[^a-zA-Z0-9._-]+")

def secure_filename(name: str) -> str:
    name = os.path.basename(name)
    if not name:
        name = "upload"
    return SAFE_BASENAME_RE.sub("_", name)


def validate_upload(filename: str, size: int) -> None:
    ext = Path(filename).suffix.lower()
    if ext not in ALLOWED_EXTS:
        raise ValueError(f"Unsupported file type: {ext}. Allowed: {', '.join(sorted(ALLOWED_EXTS))}")
    if size > MAX_BYTES:
        raise ValueError(f"File too large. Max {MAX_BYTES // (1024*1024)} MB")