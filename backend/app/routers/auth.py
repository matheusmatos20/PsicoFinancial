from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.auth_deps import get_current_user
from app.core.security import decode_token
from app.deps import get_db
from app.models.models import User
from app.schemas.schemas import LoginRequest, RefreshRequest, TokenPair, UserOut
from app.services.auth_service import authenticate, make_tokens

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/login", response_model=TokenPair)
def login(payload: LoginRequest, db: Session = Depends(get_db)):
    user = authenticate(db, payload.email, payload.password)
    return make_tokens(user.id)


@router.post("/refresh", response_model=TokenPair)
def refresh(payload: RefreshRequest, db: Session = Depends(get_db)):
    token_data = decode_token(payload.refresh_token)
    if token_data.get("type") != "refresh":
        raise HTTPException(status_code=401, detail="Refresh token inválido")
    user = db.get(User, int(token_data["sub"]))
    if not user:
        raise HTTPException(status_code=404, detail="Usuário não encontrado")
    return make_tokens(user.id)


@router.get("/me", response_model=UserOut)
def me(current_user: User = Depends(get_current_user)):
    return current_user
