import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.database import Base
from app.main import app, get_db


@pytest.fixture()
def test_db(tmp_path):
    database_path = tmp_path / "test_netpulse.db"
    engine = create_engine(
        f"sqlite:///{database_path}",
        connect_args={"check_same_thread": False},
    )
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    Base.metadata.create_all(bind=engine)

    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    yield TestingSessionLocal
    app.dependency_overrides.clear()


@pytest.fixture()
def client(test_db):
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture()
def seed_devices(client):
    devices = [
        {"name": "Chennai-Edge-Router", "device_type": "Router", "ip_address": "192.168.80.10", "status": "online"},
        {"name": "Bangalore-Core-Router", "device_type": "Router", "ip_address": "192.168.80.11", "status": "online"},
        {"name": "Branch-Router-02", "device_type": "Router", "ip_address": "192.168.80.12", "status": "offline"},
        {"name": "Office-Switch-01", "device_type": "Switch", "ip_address": "10.20.80.21", "status": "online"},
        {"name": "Lab-Switch-02", "device_type": "Switch", "ip_address": "10.20.80.22", "status": "offline"},
        {"name": "App-Server-01", "device_type": "Server", "ip_address": "172.16.80.31", "status": "online"},
        {"name": "Database-Server-02", "device_type": "Server", "ip_address": "172.16.80.32", "status": "offline"},
    ]
    for device in devices:
        response = client.post("/devices", json=device)
        assert response.status_code == 201
    return devices
