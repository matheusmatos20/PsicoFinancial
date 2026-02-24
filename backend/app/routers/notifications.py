from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.auth_deps import get_current_user
from app.deps import get_db
from app.models.models import Notification, User
from app.schemas.schemas import NotificationOut
from app.services.finance_service import generate_notifications

router = APIRouter(prefix="/notifications", tags=["notifications"])


@router.post("/generate")
def generate(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    generate_notifications(db, user.id)
    return {"ok": True}


@router.get("", response_model=list[NotificationOut])
def list_notifications(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return db.scalars(select(Notification).where(Notification.user_id == user.id).order_by(Notification.created_at.desc())).all()


@router.patch("/{notification_id}/read")
def mark_read(notification_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    obj = db.scalar(select(Notification).where(Notification.id == notification_id, Notification.user_id == user.id))
    if obj:
        obj.is_read = True
        db.commit()
    return {"ok": True}
