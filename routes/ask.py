from datetime import datetime
from typing import Any

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from db.database import get_db
from db.models import ChatHistory
from services.embeddings import search_similar_chunks
from services.llm import generate_answer


router = APIRouter()


class AskRequest(BaseModel):
    session_id: str = Field(..., min_length=1)
    question: str = Field(..., min_length=1)


class AskResponse(BaseModel):
    session_id: str
    question: str
    answer: str
    sources: list[str]


@router.post("/ask", response_model=AskResponse)
async def ask_question(payload: AskRequest, db: Session = Depends(get_db)) -> AskResponse:
    session_id = payload.session_id.strip()
    question = payload.question.strip()

    if not session_id or not question:
        raise HTTPException(status_code=400, detail="session_id and question are required")

    try:
        similar_chunks = search_similar_chunks(session_id=session_id, query=question, top_k=3)
    except ValueError as exc:
        detail = str(exc)
        status_code = 404 if "not found" in detail.lower() else 400
        raise HTTPException(status_code=status_code, detail=detail) from exc

    if not similar_chunks:
        raise HTTPException(status_code=404, detail="No indexed content found for this session")

    try:
        answer = generate_answer(question=question, context_chunks=similar_chunks)
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"Failed to generate answer: {exc}") from exc

    chat_entry = ChatHistory(
        session_id=session_id,
        question=question,
        answer=answer,
    )
    db.add(chat_entry)
    db.commit()
    db.refresh(chat_entry)

    return AskResponse(
        session_id=session_id,
        question=question,
        answer=answer,
        sources=similar_chunks,
    )
