import pytest
from collections.abc import Generator
from fastapi.testclient import TestClient
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.core.db import SessionLocal, get_db
from app.main import app


@pytest.fixture()
def db_session() -> Generator[Session, None, None]:
    """Create database session for tests."""

    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()


@pytest.fixture(autouse=True)
def clean_db(db_session: Session) -> None:
    """Clean database before each test."""

    db_session.execute(
        text(
            """
            TRUNCATE TABLE employees, departments
            RESTART IDENTITY CASCADE;
            """
        )
    )
    db_session.commit()


@pytest.fixture()
def client(db_session: Session) -> Generator[TestClient, None, None]:
    """Create FastAPI test client."""

    def override_get_db():
        try:
            yield db_session
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()
