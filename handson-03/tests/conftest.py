from collections.abc import Generator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from app.db.database import Base, get_session
from app.db import models  # noqa: F401
from app.main import app


@pytest.fixture
def temp_db(tmp_path):
    database_path = tmp_path / "netpulse-test.db"
    engine = create_engine(f"sqlite:///{database_path}", connect_args={"check_same_thread": False})
    Base.metadata.create_all(bind=engine)
    TestSession = sessionmaker(bind=engine, autocommit=False, autoflush=False)

    def override_get_session() -> Generator[Session, None, None]:
        session = TestSession()
        try:
            yield session
            session.commit()
        except Exception:
            session.rollback()
            raise
        finally:
            session.close()

    app.dependency_overrides[get_session] = override_get_session
    yield TestSession
    app.dependency_overrides.clear()


@pytest.fixture
def client(temp_db):
    with TestClient(app) as test_client:
        yield test_client
