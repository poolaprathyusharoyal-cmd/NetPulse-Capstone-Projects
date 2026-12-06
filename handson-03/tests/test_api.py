def create_device(client, device_id="RTR-101", name="Branch Router", device_type="router", ip="192.168.10.1", status="online"):
    response = client.post("/devices", json={
        "device_id": device_id,
        "name": name,
        "device_type": device_type,
        "ip_address": ip,
        "status": status,
    })
    return response


def test_device_creation(client):
    response = create_device(client)
    assert response.status_code == 201
    assert response.json()["device_id"] == "RTR-101"


def test_device_listing(client):
    create_device(client)
    create_device(client, "SW-102", "Floor Switch", "switch", "192.168.10.2")
    response = client.get("/devices")
    assert response.status_code == 200
    assert len(response.json()) == 2


def test_device_retrieval(client):
    create_device(client)
    response = client.get("/devices/RTR-101")
    assert response.status_code == 200
    assert response.json()["name"] == "Branch Router"


def test_device_update(client):
    create_device(client)
    response = client.patch("/devices/RTR-101/status", json={"status": "offline"})
    assert response.status_code == 200
    assert response.json()["status"] == "offline"


def test_device_summary(client):
    create_device(client)
    create_device(client, "SW-102", "Floor Switch", "switch", "192.168.10.2")
    response = client.get("/devices/summary")
    assert response.status_code == 200
    assert response.json() == {
        "total_devices": 2,
        "online_count": 2,
        "offline_count": 0,
        "device_types": {"router": 1, "switch": 1},
    }


def test_duplicate_device_error(client):
    create_device(client)
    response = create_device(client)
    assert response.status_code == 409


def test_missing_device_error(client):
    response = client.get("/devices/NOT-HERE")
    assert response.status_code == 404


def test_online_to_offline_alert_creation(client):
    create_device(client)
    response = client.patch("/devices/RTR-101/status", json={"status": "offline"})
    assert response.status_code == 200
    alerts = client.get("/alerts").json()
    assert len(alerts) == 1
    assert alerts[0]["device_id"] == "RTR-101"


def test_repeated_offline_update_does_not_duplicate_alert(client):
    create_device(client)
    client.patch("/devices/RTR-101/status", json={"status": "offline"})
    client.patch("/devices/RTR-101/status", json={"status": "offline"})
    alerts = client.get("/alerts").json()
    assert len(alerts) == 1


def test_probe_does_not_modify_device_data(client):
    create_device(client)
    probe = client.get("/devices/RTR-101/probe")
    assert probe.status_code == 200
    assert probe.json()["simulated"] is True
    assert probe.json()["reachable"] is True
    assert client.get("/devices/RTR-101").json()["status"] == "online"
    assert client.get("/alerts").json() == []


def test_invalid_status_returns_422(client):
    create_device(client)
    response = client.patch("/devices/RTR-101/status", json={"status": "unknown"})
    assert response.status_code == 422
