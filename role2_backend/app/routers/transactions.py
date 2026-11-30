from datetime import date as date_type
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from pydantic import BaseModel

from ..database import get_db
from .. import crud

router = APIRouter(prefix="/transactions", tags=["transactions"])


class TransactionCreate(BaseModel):
    amount: float
    category: str
    note: str | None = None
    date: date_type


class TransactionOut(BaseModel):
    id: int
    amount: float
    category: str
    note: str | None
    date: date_type

    class Config:
        from_attributes = True


# Заглушка авторизации: потом заменишь на реальный user_id из JWT
def get_current_user_id() -> int:
    return 1


@router.post("", response_model=TransactionOut)
def create_transaction(
    data: TransactionCreate,
    db: Session = Depends(get_db),
    user_id: int = Depends(get_current_user_id),
):
    return crud.create_transaction(
        db, user_id, data.amount, data.category, data.note, data.date
    )


@router.get("", response_model=list[TransactionOut])
def list_transactions(
    start: date_type = Query(...),
    end: date_type = Query(...),
    db: Session = Depends(get_db),
    user_id: int = Depends(get_current_user_id),
):
    return crud.get_transactions_by_period(db, user_id, start, end)


@router.delete("/{transaction_id}")
def remove_transaction(
    transaction_id: int,
    db: Session = Depends(get_db),
    user_id: int = Depends(get_current_user_id),
):
    ok = crud.delete_transaction(db, user_id, transaction_id)
    if not ok:
        raise HTTPException(status_code=404, detail="Transaction not found")
    return {"deleted": True}