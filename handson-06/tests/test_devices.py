def test_health(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_register_device(client):
    response = client.post("/devices", json={
        "name": "Chennai-Edge-Router",
        "device_type": "Router",
        "ip_address": "192.168.80.10",
        "status": "online",
    })
    assert response.status_code == 201
    body = response.json()
    assert body["id"] == 1
    assert body["name"] == "Chennai-Edge-Router"


def test_missing_required_fields(client):
    response = client.post("/devices", json={"name": "Router-01"})
    assert response.status_code == 422


def test_invalid_device_name(client):
    response = client.post("/devices", json={
        "name": " ", "device_type": "Router",
        "ip_address": "192.168.1.20", "status": "online",
    })
    assert response.status_code == 422


def test_invalid_device_type(client):
    response = client.post("/devices", json={
        "name": "Unknown", "device_type": "Firewall",
        "ip_address": "192.168.1.21", "status": "online",
    })
    assert response.status_code == 422


def test_invalid_ip_address(client):
    response = client.post("/devices", json={
        "name": "Bad-IP", "device_type": "Server",
        "ip_address": "999.1.1.1", "status": "online",
    })
    assert response.status_code == 422


def test_invalid_status(client):
    response = client.post("/devices", json={
        "name": "Bad-Status", "device_type": "Server",
        "ip_address": "192.168.1.22", "status": "unknown",
    })
    assert response.status_code == 422


def test_duplicate_device(client):
    data = {"name": "Router-01", "device_type": "Router",
            "ip_address": "192.168.1.23", "status": "online"}
    assert client.post("/devices", json=data).status_code == 201
    response = client.post("/devices", json=data)
    assert response.status_code == 409


def test_existing_device_details(client):
    created = client.post("/devices", json={
        "name": "Router-Details", "device_type": "Router",
        "ip_address": "192.168.1.24", "status": "offline",
    })
    device_id = created.json()["id"]
    response = client.get(f"/devices/{device_id}")
    assert response.status_code == 200
    assert response.json()["name"] == "Router-Details"


def test_missing_device_details(client):
    response = client.get("/devices/999")
    assert response.status_code == 404


def test_summary_counts_and_after_registration(client, seed_devices):
    response = client.get("/devices/summary")
    assert response.status_code == 200
    assert response.json() == {"total": 7, "online": 4, "offline": 3}

    client.post("/devices", json={
        "name": "Extra-Server", "device_type": "Server",
        "ip_address": "172.16.80.33", "status": "offline",
    })
    assert client.get("/devices/summary").json() == {
        "total": 8, "online": 4, "offline": 4
    }
