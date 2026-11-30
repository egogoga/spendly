from datetime import date as date_type
from sqlalchemy.orm import Session
from . import models


def create_transaction(
    db: Session,
    user_id: int,
    amount: float,
    category: str,
    note: str | None,
    date: date_type,
) -> models.Transaction:
    transaction = models.Transaction(
        user_id=user_id,
        amount=amount,
        category=category,
        note=note,
        date=date,
    )
    db.add(transaction)
    db.commit()
    db.refresh(transaction)
    return transaction


def get_transactions_by_period(
    db: Session,
    user_id: int,
    start_date: date_type,
    end_date: date_type,
) -> list[models.Transaction]:
    return (
        db.query(models.Transaction)
        .filter(
            models.Transaction.user_id == user_id,
            models.Transaction.date >= start_date,
            models.Transaction.date <= end_date,
        )
        .order_by(models.Transaction.date.desc())
        .all()
    )


def delete_transaction(
    db: Session,
    user_id: int,
    transaction_id: int,
) -> bool:
    transaction = (
        db.query(models.Transaction)
        .filter(
            models.Transaction.id == transaction_id,
            models.Transaction.user_id == user_id,
        )
        .first()
    )
    if transaction is None:
        return False
    db.delete(transaction)
    db.commit()
    return True


def create_goal(
    db: Session,
    user_id: int,
    title: str,
    target_amount: float,
    deadline=None,
) -> models.Goal:
    goal = models.Goal(
        user_id=user_id,
        title=title,
        target_amount=target_amount,
        current_amount=0,
        deadline=deadline,
    )
    db.add(goal)
    db.commit()
    db.refresh(goal)
    return goal


def get_goals(db: Session, user_id: int) -> list[models.Goal]:
    return db.query(models.Goal).filter(models.Goal.user_id == user_id).all()


def update_goal(
    db: Session,
    user_id: int,
    goal_id: int,
    data: dict,
) -> models.Goal | None:
    goal = (
        db.query(models.Goal)
        .filter(models.Goal.id == goal_id, models.Goal.user_id == user_id)
        .first()
    )
    if goal is None:
        return None

    add_amount = data.get("add_amount")
    if add_amount is not None:
        goal.current_amount += add_amount

    if "title" in data and data["title"] is not None:
        goal.title = data["title"]
    if "target_amount" in data and data["target_amount"] is not None:
        goal.target_amount = data["target_amount"]
    if "deadline" in data:
        goal.deadline = data["deadline"]

    db.commit()
    db.refresh(goal)
    return goal


def delete_goal(db: Session, user_id: int, goal_id: int) -> bool:
    goal = (
        db.query(models.Goal)
        .filter(models.Goal.id == goal_id, models.Goal.user_id == user_id)
        .first()
    )
    if goal is None:
        return False
    db.delete(goal)
    db.commit()
    return True


def goal_to_dict(goal: models.Goal) -> dict:
    percent = 0.0
    if goal.target_amount > 0:
        percent = round((goal.current_amount / goal.target_amount) * 100, 2)
    return {
        "id": goal.id,
        "title": goal.title,
        "target_amount": goal.target_amount,
        "current_amount": goal.current_amount,
        "percent": percent,
        "deadline": goal.deadline,
    }