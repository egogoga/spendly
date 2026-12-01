from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routers import transactions, goals  # Добавили goals
from app.database import init_db  # Импортируем инициализацию БД
from app.routers import transactions, goals, auth

app = FastAPI(
    title="Spendly API",
    description="Бэкенд для голосового трекера расходов",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Создаем файл базы данных spendly.db при запуске сервера
@app.on_event("startup")
def on_startup():
    init_db()

@app.get("/")
def read_root():
    return {"status": "ok", "message": "Сервер Spendly работает!"}

# Подключаем роутеры
app.include_router(transactions.router)
app.include_router(goals.router)
app.include_router(auth.router)
app.include_router(transactions.router)
