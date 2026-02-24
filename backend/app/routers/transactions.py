import os
from pathlib import Path

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.auth_deps import get_current_user
from app.deps import get_db
from app.models.models import Session as TherapySession
from app.models.models import Transaction, User
from app.repositories.base import BaseRepository
from app.schemas.schemas import TransactionCreate, TransactionOut

router = APIRouter(prefix="/transactions", tags=["transactions"])
UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)


@router.get("", response_model=list[TransactionOut])
def list_transactions(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return BaseRepository(db, Transaction).list(user.id)


@router.post("", response_model=TransactionOut, status_code=status.HTTP_201_CREATED)
def create_transaction(payload: TransactionCreate, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    obj = BaseRepository(db, Transaction).create(user.id, payload.model_dump())
    if obj.session_id:
        session_obj = db.scalar(select(TherapySession).where(TherapySession.id == obj.session_id, TherapySession.user_id == user.id))
        if session_obj:
            session_obj.status = obj.status
            db.commit()
    return obj


@router.post("/{transaction_id}/receipt", response_model=TransactionOut)
def upload_receipt(transaction_id: int, file: UploadFile = File(...), db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    repo = BaseRepository(db, Transaction)
    obj = repo.get(user.id, transaction_id)
    if not obj:
        raise HTTPException(status_code=404, detail="Lançamento não encontrado")

    extension = os.path.splitext(file.filename or "receipt")[1] or ".bin"
    path = UPLOAD_DIR / f"transaction_{transaction_id}{extension}"
    with path.open("wb") as output:
        output.write(file.file.read())
    obj.receipt_path = str(path)
    db.commit()
    db.refresh(obj)
    return obj
