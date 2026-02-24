from datetime import datetime, timedelta, timezone
from urllib.parse import urlencode

from fastapi import HTTPException, status
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build

from app.core.config import settings
from app.core.encryption import decrypt_value, encrypt_value
from app.models.models import Session as TherapySession, User


def oauth_start_url(state: str) -> str:
    query = urlencode(
        {
            "client_id": settings.google_client_id,
            "redirect_uri": settings.google_redirect_uri,
            "response_type": "code",
            "scope": settings.google_scopes,
            "access_type": "offline",
            "prompt": "consent",
            "state": state,
        }
    )
    return f"https://accounts.google.com/o/oauth2/v2/auth?{query}"


def save_google_tokens(user: User, access_token: str, refresh_token: str | None, expires_in: int):
    user.google_access_token = encrypt_value(access_token)
    if refresh_token:
        user.google_refresh_token = encrypt_value(refresh_token)
    user.google_token_expiry = datetime.now(timezone.utc) + timedelta(seconds=expires_in)


def _credentials(user: User) -> Credentials:
    if not user.google_access_token:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Google Agenda não conectada")

    creds = Credentials(
        token=decrypt_value(user.google_access_token),
        refresh_token=decrypt_value(user.google_refresh_token) if user.google_refresh_token else None,
        token_uri="https://oauth2.googleapis.com/token",
        client_id=settings.google_client_id,
        client_secret=settings.google_client_secret,
        scopes=settings.google_scopes.split(),
    )
    if creds.expired and creds.refresh_token:
        creds.refresh(Request())
        user.google_access_token = encrypt_value(creds.token)
    return creds


def list_events(user: User):
    creds = _credentials(user)
    service = build("calendar", "v3", credentials=creds)
    result = (
        service.events()
        .list(calendarId=user.google_calendar_id or "primary", maxResults=20, singleEvents=True, orderBy="startTime")
        .execute()
    )
    return result.get("items", [])


def sync_session_event(user: User, session_obj: TherapySession):
    creds = _credentials(user)
    service = build("calendar", "v3", credentials=creds)
    end_time = session_obj.scheduled_at + timedelta(minutes=session_obj.duration_minutes)
    body = {
        "summary": f"Sessão terapêutica #{session_obj.id}",
        "description": session_obj.notes or "Atendimento PsicoFinancial",
        "start": {"dateTime": session_obj.scheduled_at.isoformat()},
        "end": {"dateTime": end_time.isoformat()},
    }

    if session_obj.status == "CANCELADO" and session_obj.google_event_id:
        service.events().delete(calendarId=user.google_calendar_id, eventId=session_obj.google_event_id).execute()
        session_obj.google_event_id = None
        return None

    if session_obj.google_event_id:
        event = (
            service.events()
            .update(calendarId=user.google_calendar_id, eventId=session_obj.google_event_id, body=body)
            .execute()
        )
    else:
        event = service.events().insert(calendarId=user.google_calendar_id, body=body).execute()
        session_obj.google_event_id = event.get("id")
    return event
