import os
from pathlib import Path
from fastapi import FastAPI, File, UploadFile, HTTPException, Depends
from fastapi.responses import JSONResponse, FileResponse
from fastapi.middleware.cors import CORSMiddleware

from app.models import AnalyzeResponse, ModifyRequest, ModifyResponse
from app.services.utils import validate_upload, secure_filename
from app.services.extractor import extract_text
from app.services.analysis import analyze_text
from app.services.correction import apply_corrections, to_docx

UPLOAD_DIR = Path(os.getenv("UPLOAD_DIR", "./_uploads"))
OUTPUT_DIR = Path(os.getenv("OUTPUT_DIR", "./_outputs"))
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

app = FastAPI(title="AI Document Compliance API", version="1.0.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Simple in-memory store (replace with DB in production)
TEXT_CACHE = {}

@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/upload")
async def upload(file: UploadFile = File(...)):
    data = await file.read()
    try:
        validate_upload(file.filename, len(data))
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    fname = secure_filename(file.filename)
    path = UPLOAD_DIR / fname
    path.write_bytes(data)

    try:
        text, kind = extract_text(fname, data)
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Failed to extract text: {e}")

    if not text.strip():
        raise HTTPException(status_code=422, detail="No extractable text found in document.")

    TEXT_CACHE[fname] = text
    return {"filename": fname, "kind": kind, "bytes": len(data)}


@app.post("/analyze", response_model=AnalyzeResponse)
async def analyze(filename: str):
    text = TEXT_CACHE.get(filename)
    if not text:
        raise HTTPException(status_code=404, detail="Upload not found. Call /upload first.")

    report = analyze_text(text)
    return AnalyzeResponse(filename=filename, report=report)


@app.post("/modify", response_model=ModifyResponse)
async def modify(filename: str, req: ModifyRequest):
    text = TEXT_CACHE.get(filename)
    if not text:
        raise HTTPException(status_code=404, detail="Upload not found. Call /upload first.")

    corrected, changed = apply_corrections(text, strategy=req.strategy)
    out_bytes = to_docx(corrected)

    out_name = Path(filename).stem + "_corrected.docx"
    out_path = OUTPUT_DIR / out_name
    out_path.write_bytes(out_bytes)

    # Update cache with corrected text so further analyze reflects new state
    TEXT_CACHE[filename] = corrected

    return ModifyResponse(filename=filename, download_path=f"/download/{out_name}", changed_sentences=changed)


@app.get("/download/{fname}")
async def download(fname: str):
    fpath = OUTPUT_DIR / secure_filename(fname)
    if not fpath.exists():
        raise HTTPException(status_code=404, detail="File not found")
    return FileResponse(path=fpath, filename=fname, media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document")