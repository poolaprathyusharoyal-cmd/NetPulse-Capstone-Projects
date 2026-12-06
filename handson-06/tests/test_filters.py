def test_get_all_devices(client, seed_devices):
    response = client.get("/devices")
    assert response.status_code == 200
    assert len(response.json()) == 7


def test_search_by_name(client, seed_devices):
    response = client.get("/devices", params={"search": "Chennai"})
    assert len(response.json()) == 1
    assert response.json()[0]["name"] == "Chennai-Edge-Router"


def test_search_by_ip(client, seed_devices):
    response = client.get("/devices", params={"search": "10.20.80"})
    assert len(response.json()) == 2


def test_filter_online(client, seed_devices):
    devices = client.get("/devices", params={"status": "online"}).json()
    assert len(devices) == 4
    assert all(device["status"] == "online" for device in devices)


def test_filter_offline(client, seed_devices):
    devices = client.get("/devices", params={"status": "offline"}).json()
    assert len(devices) == 3
    assert all(device["status"] == "offline" for device in devices)


def test_filter_device_types(client, seed_devices):
    assert len(client.get("/devices", params={"device_type": "router"}).json()) == 3
    assert len(client.get("/devices", params={"device_type": "switch"}).json()) == 2
    assert len(client.get("/devices", params={"device_type": "server"}).json()) == 2


def test_combine_search_and_status(client, seed_devices):
    devices = client.get("/devices", params={"search": "Router", "status": "offline"}).json()
    assert len(devices) == 1


def test_combine_status_and_device_type(client, seed_devices):
    devices = client.get("/devices", params={"status": "online", "device_type": "router"}).json()
    assert len(devices) == 2


def test_combine_all_filters(client, seed_devices):
    devices = client.get("/devices", params={
        "search": "Chennai", "status": "online", "device_type": "router"
    }).json()
    assert len(devices) == 1


def test_search_nonexistent(client, seed_devices):
    response = client.get("/devices", params={"search": "NoSuchDevice"})
    assert response.status_code == 200
    assert response.json() == []
