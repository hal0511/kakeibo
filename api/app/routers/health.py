from fastapi import APIRouter, Depends
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.db import get_session

router = APIRouter(tags=["health"])


@router.get("/health")
def health(session: Session = Depends(get_session)) -> dict[str, str]:
    """起動確認。DBにも1回問い合わせる。"""
    session.execute(text("SELECT 1"))
    return {"status": "ok"}
