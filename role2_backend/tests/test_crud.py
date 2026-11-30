from datetime import date
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.models import Base, User
from app import crud


@pytest.fixture
def db():
    engine = create_engine("sqlite:///:memory:", connect_args={"check_same_thread": False})
    Base.metadata.create_all(bind=engine)
    Session = sessionmaker(bind=engine)
    session = Session()

    user = User(email="test@example.com", password_hash="x")
    session.add(user)
    session.commit()
    session.refresh(user)

    yield session
    session.close()


def test_create_transaction_returns_id(db):
    user = db.query(User).first()
    t = crud.create_transaction(db, user.id, 1000.0, "еда", "шаурма", date(2025, 10, 15))
    assert t.id is not None
    assert t.amount == 1000.0
    assert t.category == "еда"


def test_get_transactions_returns_only_this_user(db):
    user = db.query(User).first()
    other = User(email="other@example.com", password_hash="x")
    db.add(other)
    db.commit()
    db.refresh(other)

    crud.create_transaction(db, user.id, 100.0, "еда", None, date(2025, 10, 1))
    crud.create_transaction(db, other.id, 200.0, "еда", None, date(2025, 10, 1))

    result = crud.get_transactions_by_period(db, user.id, date(2025, 10, 1), date(2025, 10, 31))
    assert len(result) == 1
    assert result[0].amount == 100.0


def test_delete_other_users_transaction_fails(db):
    user = db.query(User).first()
    other = User(email="other@example.com", password_hash="x")
    db.add(other)
    db.commit()
    db.refresh(other)

    t = crud.create_transaction(db, other.id, 500.0, "еда", None, date(2025, 10, 1))
    ok = crud.delete_transaction(db, user.id, t.id)
    assert ok is False


def test_goal_percent(db):
    user = db.query(User).first()
    goal = crud.create_goal(db, user.id, "Гитара", 30000.0)
    crud.update_goal(db, user.id, goal.id, {"add_amount": 12000.0})
    db.refresh(goal)
    d = crud.goal_to_dict(goal)
    assert d["percent"] == 40.0