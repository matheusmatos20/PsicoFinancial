from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.auth_deps import get_current_user
from app.deps import get_db
from app.models.models import PaymentStatus
from app.models.models import Session as TherapySession
from app.models.models import User
from app.repositories.base import BaseRepository
from app.schemas.schemas import SessionCreate, SessionOut, SessionUpdate
from app.services.google_service import sync_session_event

router = APIRouter(prefix="/sessions", tags=["sessions"])


@router.get("", response_model=list[SessionOut])
def list_sessions(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return BaseRepository(db, TherapySession).list(user.id)


@router.post("", response_model=SessionOut, status_code=status.HTTP_201_CREATED)
def create_session(payload: SessionCreate, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    obj = BaseRepository(db, TherapySession).create(user.id, payload.model_dump())
    return obj


@router.put("/{session_id}", response_model=SessionOut)
def update_session(session_id: int, payload: SessionUpdate, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    repo = BaseRepository(db, TherapySession)
    obj = repo.get(user.id, session_id)
    if not obj:
        raise HTTPException(status_code=404, detail="Sessão não encontrada")
    obj = repo.update(obj, payload.model_dump())
    return obj


@router.patch("/{session_id}/status", response_model=SessionOut)
def update_session_status(session_id: int, status_value: PaymentStatus, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    obj = db.scalar(select(TherapySession).where(TherapySession.id == session_id, TherapySession.user_id == user.id))
    if not obj:
        raise HTTPException(status_code=404, detail="Sessão não encontrada")
    obj.status = status_value
    db.commit()
    db.refresh(obj)
    return obj


@router.post("/{session_id}/google-sync")
def session_google_sync(session_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    obj = db.scalar(select(TherapySession).where(TherapySession.id == session_id, TherapySession.user_id == user.id))
    if not obj:
        raise HTTPException(status_code=404, detail="Sessão não encontrada")
    event = sync_session_event(user, obj)
    db.commit()
    return {"ok": True, "event": event}
