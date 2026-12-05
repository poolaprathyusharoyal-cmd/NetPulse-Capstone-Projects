from app.models import Device


def test_device_registration(client):
    response = client.post("/devices", json={"name":"Core-R1","device_type":"Router","ip_address":"10.0.0.1","status":"online"})
    assert response.status_code == 201
    assert response.json()["name"] == "Core-R1"


def test_invalid_device_type(client):
    response = client.post("/devices", json={"name":"Bad","device_type":"Printer","ip_address":"10.0.0.2","status":"online"})
    assert response.status_code == 422


def test_invalid_ip(client):
    response = client.post("/devices", json={"name":"BadIP","device_type":"Server","ip_address":"999.1.1.1","status":"online"})
    assert response.status_code == 422


def test_duplicate_device(client):
    payload = {"name":"Duplicate","device_type":"Switch","ip_address":"10.0.0.3","status":"offline"}
    assert client.post("/devices", json=payload).status_code == 201
    assert client.post("/devices", json=payload).status_code == 409


def test_list_search_ip_status_type_and_combined(client):
    devices = [
        {"name":"Core-R1","device_type":"Router","ip_address":"10.0.0.1","status":"online"},
        {"name":"Core-S2","device_type":"Switch","ip_address":"10.0.0.2","status":"offline"},
        {"name":"App-S1","device_type":"Server","ip_address":"10.0.1.5","status":"online"},
    ]
    for device in devices:
        assert client.post("/devices", json=device).status_code == 201
    assert len(client.get("/devices?search=core").json()) == 2
    assert len(client.get("/devices?search=10.0.1.5").json()) == 1
    assert len(client.get("/devices?status=online").json()) == 2
    assert len(client.get("/devices?status=offline").json()) == 1
    assert len(client.get("/devices?device_type=Router").json()) == 1
    combined = client.get("/devices?search=core&status=offline&device_type=Switch")
    assert len(combined.json()) == 1


def test_summary(client):
    for index, status in enumerate(("online", "offline", "online")):
        client.post("/devices", json={"name":f"D{index}","device_type":"Server","ip_address":f"10.1.0.{index+1}","status":status})
    assert client.get("/devices/summary").json() == {"total":3,"online":2,"offline":1}
