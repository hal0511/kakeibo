"""費目のAPI。ほかのリソース (expenses, transfers など) を書くときの見本。"""

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.db import get_session
from app.models import Category

router = APIRouter(prefix="/categories", tags=["categories"])


class CategoryIn(BaseModel):
    name: str = Field(min_length=1, max_length=64)
    default_owner_share_pct: int = Field(default=50, ge=0, le=100)
    is_fixed_cost: bool = False
    monthly_budget: int | None = Field(default=None, ge=0)


class CategoryOut(CategoryIn):
    model_config = ConfigDict(from_attributes=True)

    id: int


@router.get("", response_model=list[CategoryOut])
def list_categories(session: Session = Depends(get_session)) -> list[Category]:
    return list(session.scalars(select(Category).order_by(Category.id)))


@router.post("", response_model=CategoryOut, status_code=status.HTTP_201_CREATED)
def create_category(body: CategoryIn, session: Session = Depends(get_session)) -> Category:
    category = Category(**body.model_dump())
    session.add(category)
    try:
        session.commit()
    except IntegrityError as exc:
        session.rollback()
        raise HTTPException(status.HTTP_409_CONFLICT, "同じ名前の費目があります") from exc
    return category
