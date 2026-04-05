import logging
from uuid import uuid4

from fastapi import APIRouter, File, HTTPException, UploadFile

from services.embeddings import store_session_index
from services.pdf_parser import extract_and_chunk_pdf


logger = logging.getLogger(__name__)

router = APIRouter()


@router.post("/upload")
async def upload_pdf(file: UploadFile = File(...)) -> dict[str, str | int]:
    session_id = str(uuid4())

    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are supported")

    try:
        file_bytes = await file.read()
        chunks = extract_and_chunk_pdf(file_bytes)
        chunk_count = store_session_index(session_id=session_id, chunks=chunks)
    except ValueError as exc:
        logger.exception("Upload failed during PDF validation/processing")
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        logger.exception("Upload failed with unexpected error")
        raise HTTPException(status_code=400, detail=f"Failed to process PDF: {exc}") from exc
    finally:
        await file.close()

    return {
        "message": "PDF uploaded and indexed successfully",
        "session_id": session_id,
        "chunk_count": chunk_count,
    }
