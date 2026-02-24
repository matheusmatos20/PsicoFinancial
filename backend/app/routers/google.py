import secrets

import httpx
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.core.auth_deps import get_current_user
from app.core.config import settings
from app.deps import get_db
from app.models.models import Session as TherapySession
from app.models.models import User
from app.schemas.schemas import GoogleCalendarSettings, GoogleConnectResponse
from app.services.google_service import list_events, oauth_start_url, save_google_tokens, sync_session_event

router = APIRouter(prefix="/google", tags=["google"])


@router.get("/oauth/start", response_model=GoogleConnectResponse)
def oauth_start(user: User = Depends(get_current_user)):
    state = f"user:{user.id}:{secrets.token_urlsafe(8)}"
    return {"authorization_url": oauth_start_url(state)}


@router.get("/oauth/callback")
def oauth_callback(code: str = Query(...), state: str = Query(...), db: Session = Depends(get_db)):
    try:
        user_id = int(state.split(":")[1])
    except Exception as exc:
        raise HTTPException(status_code=400, detail="Estado OAuth inválido") from exc

    user = db.get(User, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="Usuário não encontrado")

    token_response = httpx.post(
        "https://oauth2.googleapis.com/token",
        data={
            "code": code,
            "client_id": settings.google_client_id,
            "client_secret": settings.google_client_secret,
            "redirect_uri": settings.google_redirect_uri,
            "grant_type": "authorization_code",
        },
        timeout=20,
    )
    data = token_response.json()
    if "access_token" not in data:
        raise HTTPException(status_code=400, detail="Falha ao conectar Google Agenda")

    save_google_tokens(user, data["access_token"], data.get("refresh_token"), data.get("expires_in", 3600))
    db.commit()
    return {"ok": True, "message": "Google Agenda conectada"}


@router.post("/calendar/sync")
def calendar_sync_all(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    sessions = db.query(TherapySession).filter(TherapySession.user_id == user.id).all()
    synced = 0
    for s in sessions:
        try:
            sync_session_event(user, s)
            synced += 1
        except Exception:
            continue
    db.commit()
    return {"ok": True, "synced": synced}


@router.get("/calendar/events")
def calendar_events(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    _ = db
    return {"items": list_events(user)}


@router.put("/calendar/settings")
def calendar_settings(payload: GoogleCalendarSettings, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    user.google_calendar_id = payload.calendar_id
    db.commit()
    return {"ok": True}


@router.post("/disconnect")
def disconnect(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    user.google_access_token = None
    user.google_refresh_token = None
    user.google_token_expiry = None
    user.google_calendar_id = "primary"
    db.commit()
    return {"ok": True}
