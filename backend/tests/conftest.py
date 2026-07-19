import os
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import delete


TEST_DB = Path(__file__).parent / "test.db"
os.environ["DATABASE_URL"] = f"sqlite+pysqlite:///{TEST_DB.as_posix()}"
os.environ["SECRET_KEY"] = "test-secret"
os.environ["ADMIN_USERNAME"] = "admin"
os.environ["ADMIN_PASSWORD"] = "admin"

from app.database import Base, SessionLocal, engine  # noqa: E402
from app.main import app  # noqa: E402
from app.models import Author, Exhibit, User, Visit, Visitor  # noqa: E402


@pytest.fixture(scope="session", autouse=True)
def database():
    Base.metadata.drop_all(bind=engine)
    with TestClient(app):
        yield
    Base.metadata.drop_all(bind=engine)
    engine.dispose()
    TEST_DB.unlink(missing_ok=True)


@pytest.fixture()
def client():
    with SessionLocal() as db:
        db.execute(delete(Visit))
        db.execute(delete(Exhibit))
        db.execute(delete(Visitor))
        db.execute(delete(Author))
        db.execute(delete(User).where(User.username != "admin"))
        db.commit()
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture()
def auth_headers(client):
    response = client.post(
        "/api/auth/token",
        data={"username": "admin", "password": "admin"},
    )
    token = response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture()
def author(client, auth_headers):
    response = client.post(
        "/api/authors",
        json={"full_name": "Илья Репин", "country": "Россия", "birth_year": 1844},
        headers=auth_headers,
    )
    return response.json()


@pytest.fixture()
def visitor(client, auth_headers):
    response = client.post(
        "/api/visitors",
        json={
            "full_name": "Иван Иванов",
            "phone": "+79990000000",
            "is_discount": False,
        },
        headers=auth_headers,
    )
    return response.json()
