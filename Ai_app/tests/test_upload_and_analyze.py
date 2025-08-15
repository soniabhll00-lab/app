from fastapi.testclient import TestClient
from app.main import app
import io

DOCX_BYTES = b"PK\x03\x04"  # Not a real file; replace with real sample in practice

def test_upload_rejects_invalid():
    client = TestClient(app)
    r = client.post("/upload", files={"file": ("bad.txt", b"hello", "text/plain")})
    assert r.status_code == 400


def test_upload_and_analyze_flow(monkeypatch):
    client = TestClient(app)

    # Monkeypatch extractor to avoid real parsing in tests
    from app.services import extractor
    def fake_extract_text(filename, data):
        return ("This are a test document.", "docx")
    monkeypatch.setattr(extractor, "extract_text", fake_extract_text)