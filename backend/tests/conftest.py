import os
import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

TEST_DB = "sqlite:///./test_psicofinancial.db"
os.environ["DATABASE_URL"] = TEST_DB
sys.path.append(str(Path(__file__).resolve().parents[1]))

from app.core.database import Base, SessionLocal, engine  # noqa: E402
from app.core.security import get_password_hash  # noqa: E402
from app.main import app  # noqa: E402
from app.models.models import User  # noqa: E402


@pytest.fixture(scope="session", autouse=True)
def setup_db():
    db_path = Path("test_psicofinancial.db")
    if db_path.exists():
        db_path.unlink()
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    db.add(User(email="test@local.com", hashed_password=get_password_hash("123456"), full_name="Test User"))
    db.commit()
    db.close()
    yield
    engine.dispose()
    if db_path.exists():
        db_path.unlink()


@pytest.fixture
def client():
    return TestClient(app)


def auth_headers(client: TestClient):
    res = client.post("/api/v1/auth/login", json={"email": "test@local.com", "password": "123456"})
    token = res.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}
