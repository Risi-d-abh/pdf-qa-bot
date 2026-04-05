from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from db.database import get_db
from db.models import ChatHistory


router = APIRouter()


class HistoryItem(BaseModel):
    id: int
    session_id: str
    question: str
    answer: str
    timestamp: datetime

    class Config:
        from_attributes = True


@router.get("/history/{session_id}", response_model=list[HistoryItem])
async def get_history(session_id: str, db: Session = Depends(get_db)) -> list[HistoryItem]:
    normalized_session_id = session_id.strip()
    if not normalized_session_id:
        raise HTTPException(status_code=400, detail="session_id is required")

    history = (
        db.query(ChatHistory)
        .filter(ChatHistory.session_id == normalized_session_id)
        .order_by(ChatHistory.timestamp.asc())
        .all()
    )

    if not history:
        raise HTTPException(status_code=404, detail="No history found for this session")

    return [HistoryItem.model_validate(item) for item in history]