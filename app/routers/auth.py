from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from passlib.context import CryptContext
import uuid

from ..database import get_db
from .. import models

router = APIRouter(prefix="/auth", tags=["Авторизация"])

# Настройка хеширования паролей
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

class UserRegister(BaseModel):
    name: str
    email: str
    password: str

class UserLogin(BaseModel):
    email: str
    password: str

@router.post("/register")
def register(user_data: UserRegister, db: Session = Depends(get_db)):
    # Проверяем, есть ли уже такой email
    existing_user = db.query(models.User).filter(models.User.email == user_data.email).first()
    if existing_user:
        raise HTTPException(status_code=400, detail="Пользователь с таким email уже существует")
    
    # Хешируем пароль и создаем пользователя
    hashed_password = pwd_context.hash(user_data.password[:72])
    new_user = models.User(
        email=user_data.email,
        name=user_data.name,
        password_hash=hashed_password
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    
    # Для простоты выдаем токен (в реальном проекте это JWT)
    return {"access_token": f"token_{new_user.id}", "token_type": "bearer"}

@router.post("/login")
def login(user_data: UserLogin, db: Session = Depends(get_db)):
    user = db.query(models.User).filter(models.User.email == user_data.email).first()
    if not user or not pwd_context.verify(user_data.password[:72], user.password_hash):
        raise HTTPException(status_code=401, detail="Неверный email или пароль")
    
    return {"access_token": f"token_{user.id}", "token_type": "bearer"}