from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.db import get_session

router = APIRouter(tags=["health"])


# Depens(get_session)と書くと B008 (関数よびだしをデフォ引数にしない)に引っかかる
# 実際はDepens()は get_session の結果を FastAPIリクエストのたびに入れてほしいだけ
# 大元の理由の「pythonは関数の引数のデフォ値は関数を定義したときに１回だけ評価される」にはならない
# がしかし、FastAPIの推奨方法に書き換える Annotated[型, デフォ値]
# Session型はSQLAlchemyのクラス


@router.get("/health")
def health(session: Annotated[Session, Depends(get_session)]) -> dict[str, str]:
    """起動確認。DBにも1回問い合わせる。"""
    session.execute(text("SELECT 1"))
    return {"status": "ok"}
