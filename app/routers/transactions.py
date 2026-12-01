from datetime import date as date_type, date
from fastapi import APIRouter, HTTPException, Depends, Header
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import List

from app.schemas.transaction import ParseRequest
from app.services.llm_service import process_text
from app.database import get_db
from app import crud

router = APIRouter(tags=["Траты"])

def get_current_user_id(authorization: str = Header(None)) -> int:
    if not authorization:
        raise HTTPException(status_code=401, detail="Требуется авторизация")
    try:
        token = authorization.split(" ")[1] 
        user_id = int(token.split("_")[1])
        return user_id
    except:
        raise HTTPException(status_code=401, detail="Неверный токен")

# --- Схемы для сохранения  ---
class ExpenseItem(BaseModel):
    amount: float
    category: str
    note: str | None = None

class ExpensesSaveRequest(BaseModel):
    items: List[ExpenseItem]

# --- 1. Парсинг фразы (GigaChat) ---
@router.post("/expenses/parse")
def parse_transaction(request: ParseRequest):
    if not request.text:
        raise HTTPException(status_code=400, detail="Текст не может быть пустым")
    parsed_data = process_text(request.text)
    if not parsed_data:
        raise HTTPException(status_code=500, detail="Не удалось распознать траты")
    return {"items": parsed_data}

# --- 2. Сохранение трат в БД (Это чинит ошибку 404) ---
@router.post("/expenses")
def save_expenses(
    request: ExpensesSaveRequest,
    db: Session = Depends(get_db),
    user_id: int = Depends(get_current_user_id)
):
    saved_count = 0
    for item in request.items:
        crud.create_transaction(
            db=db,
            user_id=user_id,
            amount=item.amount,
            category=item.category,
            note=item.note,
            date=date.today() # Пока ставим сегодняшнюю дату
        )
        saved_count += 1
    return {"status": "ok", "saved": saved_count}

# --- 3. Получение списка трат (для экрана истории) ---
@router.get("/expenses")
def get_expenses(
    db: Session = Depends(get_db),
    user_id: int = Depends(get_current_user_id)
):
    # Получаем траты за последний месяц
    today = date.today()
    start_date = today.replace(day=1) # С 1-го числа текущего месяца
    transactions = crud.get_transactions_by_period(db, user_id, start_date, today)
    
    # Форматирую под то, что ждет Саша
    return [
        {
            "id": t.id,
            "amount": t.amount,
            "category": t.category,
            "note": t.note,
            "date": t.date.isoformat()
        } for t in transactions
    ]