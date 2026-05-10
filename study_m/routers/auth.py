from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from database import SessionLocal
from models import User
from auth_utils import (
    hash_password,
    verify_password,
    create_access_token
)

router = APIRouter(prefix="/auth", tags=["Auth"])



def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.post("/register")
def register(data: dict, db: Session = Depends(get_db)):
    existing_user = db.query(User).filter(User.email == data["email"]).first()

    if existing_user:
        raise HTTPException(status_code=400, detail="Email уже существует")

    user = User(
        full_name=data["full_name"],
        email=data["email"],
        password=hash_password(data["password"]),
        group_id=data.get("group_id"),
        status="student"
    )

    db.add(user)
    db.commit()
    db.refresh(user)

    return {
        "message": "Регистрация успешна"
    }


@router.post("/login")
def login(data: dict, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == data["email"]).first()

    if not user:
        raise HTTPException(status_code=401, detail="Неверный email")

    if not verify_password(data["password"], user.password):
        raise HTTPException(status_code=401, detail="Неверный пароль")

    token = create_access_token({"sub": str(user.id)})

    return {
        "access_token": token,
        "token_type": "bearer"
    }