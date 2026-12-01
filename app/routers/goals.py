from datetime import date as date_type
from fastapi import APIRouter, Depends, HTTPException, Header
from sqlalchemy.orm import Session
from pydantic import BaseModel

from ..database import get_db
from .. import crud

router = APIRouter(prefix="/goals", tags=["goals"])


class GoalCreate(BaseModel):
    title: str
    target_amount: float
    deadline: date_type | None = None


class GoalUpdate(BaseModel):
    add_amount: float | None = None
    title: str | None = None
    target_amount: float | None = None
    deadline: date_type | None = None


class GoalOut(BaseModel):
    id: int
    title: str
    target_amount: float
    current_amount: float
    percent: float
    deadline: date_type | None


def get_current_user_id(authorization: str = Header(None)) -> int:
    if not authorization:
        raise HTTPException(status_code=401, detail="Требуется авторизация")
    try:
        token = authorization.split(" ")[1] 
        user_id = int(token.split("_")[1])
        return user_id
    except:
        raise HTTPException(status_code=401, detail="Неверный токен")


@router.post("", response_model=GoalOut)
def create_goal(
    data: GoalCreate,
    db: Session = Depends(get_db),
    user_id: int = Depends(get_current_user_id),
):
    goal = crud.create_goal(db, user_id, data.title, data.target_amount, data.deadline)
    return crud.goal_to_dict(goal)


@router.get("", response_model=list[GoalOut])
def list_goals(
    db: Session = Depends(get_db),
    user_id: int = Depends(get_current_user_id),
):
    goals = crud.get_goals(db, user_id)
    return [crud.goal_to_dict(g) for g in goals]


@router.patch("/{goal_id}", response_model=GoalOut)
def update_goal(
    goal_id: int,
    data: GoalUpdate,
    db: Session = Depends(get_db),
    user_id: int = Depends(get_current_user_id),
):
    goal = crud.update_goal(db, user_id, goal_id, data.dict(exclude_unset=True))
    if goal is None:
        raise HTTPException(status_code=404, detail="Goal not found")
    return crud.goal_to_dict(goal)


@router.delete("/{goal_id}")
def remove_goal(
    goal_id: int,
    db: Session = Depends(get_db),
    user_id: int = Depends(get_current_user_id),
):
    ok = crud.delete_goal(db, user_id, goal_id)
    if not ok:
        raise HTTPException(status_code=404, detail="Goal not found")
    return {"deleted": True}