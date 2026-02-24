from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.security import create_token, verify_password
from app.core.config import settings
from app.models.models import User


def authenticate(db: Session, email: str, password: str) -> User:
    user = db.scalar(select(User).where(User.email == email, User.deleted_at.is_(None)))
    if not user or not verify_password(password, user.hashed_password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Credenciais inválidas")
    return user


def make_tokens(user_id: int) -> dict:
    return {
        "access_token": create_token(str(user_id), settings.access_token_expire_minutes, "access"),
        "refresh_token": create_token(str(user_id), settings.refresh_token_expire_minutes, "refresh"),
        "token_type": "bearer",
    }
