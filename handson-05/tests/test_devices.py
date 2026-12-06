from app.models import Device


def create_device(client, name="Test Router", device_type="router", ip="192.168.1.10", status="online"):
    return client.post("/devices", json={
        "name": name,
        "device_type": device_type,
        "ip_address": ip,
        "status": status,
    })


def test_health_endpoint(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_device_registration(client):
    response = create_device(client)
    assert response.status_code == 201
    body = response.json()
    assert body["id"] > 0
    assert body["name"] == "Test Router"


def test_device_listing(client):
    create_device(client)
    response = client.get("/devices")
    assert response.status_code == 200
    assert len(response.json()) == 1


def test_device_details(client):
    created = create_device(client).json()
    response = client.get(f"/devices/{created['id']}")
    assert response.status_code == 200
    assert response.json()["name"] == "Test Router"


def test_summary(client):
    create_device(client, status="online")
    create_device(client, name="Offline Switch", device_type="switch", ip="192.168.1.11", status="offline")
    response = client.get("/devices/summary")
    assert response.status_code == 200
    assert response.json() == {"total_devices": 2, "online_devices": 1, "offline_devices": 1}


def test_probe(client):
    created = create_device(client).json()
    response = client.get(f"/devices/{created['id']}/probe")
    assert response.status_code == 200
    assert response.json()["reachable"] is True


def test_alerts(client):
    response = client.get("/alerts")
    assert response.status_code == 200
    assert response.json() == []


def test_status_update(client):
    created = create_device(client).json()
    response = client.patch(f"/devices/{created['id']}/status", json={"status": "offline"})
    assert response.status_code == 200
    assert response.json()["status"] == "offline"


def test_search_by_name(client):
    create_device(client, name="Cisco-Core-Router")
    create_device(client, name="Office-Switch", device_type="switch", ip="10.0.0.2")
    response = client.get("/devices", params={"search": "Cisco"})
    assert len(response.json()) == 1


def test_filter_by_status(client):
    create_device(client, status="online")
    create_device(client, name="Offline", ip="10.0.0.2", status="offline")
    response = client.get("/devices", params={"status": "offline"})
    assert len(response.json()) == 1
    assert response.json()[0]["status"] == "offline"


def test_filter_by_device_type(client):
    create_device(client, device_type="router")
    create_device(client, name="Switch", device_type="switch", ip="10.0.0.2")
    response = client.get("/devices", params={"device_type": "router"})
    assert len(response.json()) == 1


def test_combined_filters(client):
    create_device(client, name="Cisco Router", device_type="router", ip="10.0.0.1", status="offline")
    create_device(client, name="Cisco Switch", device_type="switch", ip="10.0.0.2", status="offline")
    create_device(client, name="Cisco Router 2", device_type="router", ip="10.0.0.3", status="online")
    response = client.get("/devices", params={"status": "offline", "device_type": "router", "search": "Cisco"})
    assert len(response.json()) == 1


def test_pagination_limit_and_offset(client):
    for index in range(8):
        create_device(client, name=f"Router {index}", ip=f"10.0.0.{index + 1}")
    response = client.get("/devices", params={"limit": 3, "offset": 2})
    body = response.json()
    assert len(body) == 3
    assert [item["id"] for item in body] == [3, 4, 5]


def test_offset_without_limit(client):
    for index in range(22):
        create_device(client, name=f"Router {index}", ip=f"10.0.0.{index + 1}")
    response = client.get("/devices", params={"offset": 20})
    assert len(response.json()) == 2


def test_invalid_limit_zero(client):
    assert client.get("/devices", params={"limit": 0}).status_code == 422


def test_invalid_limit_101(client):
    assert client.get("/devices", params={"limit": 101}).status_code == 422


def test_invalid_offset_negative(client):
    assert client.get("/devices", params={"offset": -1}).status_code == 422


def test_unknown_device_returns_404(client):
    assert client.get("/devices/99999").status_code == 404


def test_duplicate_handling(client):
    create_device(client)
    duplicate = create_device(client)
    assert duplicate.status_code == 409


def test_online_to_offline_alert_creation(client):
    created = create_device(client).json()
    client.patch(f"/devices/{created['id']}/status", json={"status": "offline"})
    response = client.get("/alerts")
    assert response.status_code == 200
    assert len(response.json()) == 1


def test_no_duplicate_alert_on_repeated_offline_update(client):
    created = create_device(client).json()
    client.patch(f"/devices/{created['id']}/status", json={"status": "offline"})
    client.patch(f"/devices/{created['id']}/status", json={"status": "offline"})
    assert len(client.get("/alerts").json()) == 1


def test_database_persistence(client, db_session):
    created = create_device(client).json()
    stored = db_session.get(Device, created["id"])
    assert stored is not None
    assert stored.name == "Test Router"
