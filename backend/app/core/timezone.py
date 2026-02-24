from datetime import datetime
from zoneinfo import ZoneInfo

from app.core.config import settings


def now_sp() -> datetime:
    return datetime.now(ZoneInfo(settings.timezone))
