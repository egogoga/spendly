from datetime import date
from app.database import SessionLocal, init_db
from app import crud


def main():
    init_db()
    db = SessionLocal()

    # Создаём тестового пользователя
    from app.models import User
    user = db.query(User).filter(User.email == "test@example.com").first()
    if user is None:
        user = User(email="test@example.com", password_hash="fakehash")
        db.add(user)
        db.commit()
        db.refresh(user)
        print(f"Создан пользователь id={user.id}")

    # Добавляем траты
    t1 = crud.create_transaction(db, user.id, 1000.0, "развлечения", "стрипуха", date(2025, 10, 15))
    t2 = crud.create_transaction(db, user.id, 500.0, "еда", "шаурма", date(2025, 10, 15))
    t3 = crud.create_transaction(db, user.id, 200.0, "транспорт", "такси", date(2025, 10, 16))
    print(f"Добавлены траты: {t1.id}, {t2.id}, {t3.id}")

    # Получаем траты за период
    transactions = crud.get_transactions_by_period(db, user.id, date(2025, 10, 1), date(2025, 10, 31))
    print(f"Найдено трат: {len(transactions)}")
    for t in transactions:
        print(f"  {t.date} | {t.amount} | {t.category} | {t.note}")

    # Удаляем одну
    ok = crud.delete_transaction(db, user.id, t3.id)
    print(f"Удаление траты {t3.id}: {'успех' if ok else 'провал'}")

    # Проверяем, что осталось
    transactions = crud.get_transactions_by_period(db, user.id, date(2025, 10, 1), date(2025, 10, 31))
    print(f"После удаления осталось трат: {len(transactions)}")

    db.close()


if __name__ == "__main__":
    main()