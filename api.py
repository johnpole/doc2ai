"""FastAPI backend for the doc2ai Angular UI.

Run with:
    python api.py
    # or for hot-reload during development:
    uvicorn api:app --host 127.0.0.1 --port 8000 --reload
"""

import shutil
import tempfile
import uuid
from datetime import datetime, timezone
from pathlib import Path

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware

from src.converters import SUPPORTED_EXTENSIONS
from src.processor import ConversionError, process_file

app = FastAPI(title="doc2ai API", description="Local file-to-Markdown conversion API")

BACKEND_VERSION = "1.0.0"
BACKEND_STARTED_AT = datetime.now(timezone.utc).isoformat()

# CORS: list specific localhost origins.
# Note: allow_origins=["*"] + allow_credentials=True is spec-invalid — browsers reject it.
_LOCAL_ORIGINS = [
    "http://localhost:4200",    # Angular dev server
    "http://localhost:3000",    # React / Next.js dev server
    "http://localhost:8501",    # Streamlit
    "http://127.0.0.1:4200",
    "http://127.0.0.1:3000",
    "http://127.0.0.1:8501",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=_LOCAL_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

TEMP_DIR = Path(tempfile.gettempdir()) / "doc2ai_uploads"
TEMP_DIR.mkdir(parents=True, exist_ok=True)


@app.get("/")
async def root():
    return {"message": "doc2ai API is running locally."}


@app.get("/health")
async def health():
    """Return backend version so the UI can verify the active server."""
    return {
        "status": "ok",
        "service": "doc2ai-api",
        "version": BACKEND_VERSION,
        "started_at": BACKEND_STARTED_AT,
        "ocr_pipeline": "screen-detect + opencv + multi-pass tesseract",
    }


@app.get("/formats")
async def get_supported_formats():
    """Return all supported file extensions."""
    return {"extensions": SUPPORTED_EXTENSIONS}


@app.post("/convert")
async def convert_file(file: UploadFile = File(...)):
    """Upload a file, convert it to Markdown locally, and return the result."""
    suffix = Path(file.filename).suffix.lower()
    if suffix not in SUPPORTED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail=(
                f"Unsupported file type: {suffix!r}. "
                f"Supported: {', '.join(SUPPORTED_EXTENSIONS)}"
            ),
        )

    # Isolate each upload in its own UUID subdirectory to avoid filename collisions
    # when multiple files are converted concurrently.
    upload_dir = TEMP_DIR / uuid.uuid4().hex
    upload_dir.mkdir(parents=True, exist_ok=True)
    temp_input_path = upload_dir / Path(file.filename).name

    try:
        with temp_input_path.open("wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        out_dir = upload_dir / "output"
        try:
            out_path = process_file(
                temp_input_path,
                out_dir,
                output_format="md",
                overwrite=True,
            )
            content = out_path.read_text(encoding="utf-8")
            return {
                "filename": file.filename,
                "status": "success",
                "content": content,
                "output_file": out_path.name,
            }
        except ConversionError as e:
            raise HTTPException(status_code=500, detail=str(e))
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Internal error: {e}")

    finally:
        # Always clean up the entire upload directory (input + output).
        shutil.rmtree(upload_dir, ignore_errors=True)


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="127.0.0.1", port=8000)
