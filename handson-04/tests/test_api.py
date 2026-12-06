import re

import pytest


def test_health(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "service": "NetPulse"}


def test_registration_listing_retrieval_and_summary(registered_client):
    client = registered_client
    list_response = client.get("/devices")
    assert list_response.status_code == 200
    assert list_response.json()[0]["device_id"] == "RTR-401"

    detail = client.get("/devices/RTR-401")
    assert detail.status_code == 200
    assert detail.json()["name"] == "Branch Router"

    summary = client.get("/devices/summary")
    assert summary.status_code == 200
    assert summary.json() == {"total": 1, "online": 1, "offline": 0}


def test_status_probe_and_alert_rules(registered_client):
    client = registered_client

    probe = client.get("/devices/RTR-401/probe")
    assert probe.status_code == 200
    assert probe.json() == {"device_id": "RTR-401", "reachable": True, "status": "online"}

    changed = client.patch("/devices/RTR-401/status", json={"status": "offline"})
    assert changed.status_code == 200
    assert changed.json()["status"] == "offline"

    alerts = client.get("/alerts")
    assert alerts.status_code == 200
    assert len(alerts.json()) == 1

    repeated = client.patch("/devices/RTR-401/status", json={"status": "offline"})
    assert repeated.status_code == 200
    assert len(client.get("/alerts").json()) == 1


def test_duplicate_device(registered_client):
    response = registered_client.post("/devices", json={
        "device_id": "RTR-401",
        "name": "Duplicate",
        "device_type": "router",
        "ip_address": "10.0.0.2",
        "status": "online",
    })
    assert response.status_code == 409


def test_unknown_device(client):
    response = client.get("/devices/MISSING-404")
    assert response.status_code == 404


def test_invalid_request(client):
    response = client.post("/devices", json={"device_id": "X"})
    assert response.status_code == 422


def test_invalid_status(client):
    response = client.patch("/devices/RTR-401/status", json={"status": "down"})
    assert response.status_code == 422


def test_generated_request_id(client):
    response = client.get("/health")
    request_id = response.headers["X-Request-ID"]
    assert re.fullmatch(r"[0-9a-f]{32}", request_id)


def test_valid_supplied_request_id(client):
    response = client.get("/health", headers={"X-Request-ID": "lab-trace-401"})
    assert response.headers["X-Request-ID"] == "lab-trace-401"


def test_invalid_supplied_request_id_is_replaced(client):
    response = client.get("/health", headers={"X-Request-ID": "bad id with spaces"})
    request_id = response.headers["X-Request-ID"]
    assert request_id != "bad id with spaces"
    assert re.fullmatch(r"[0-9a-f]{32}", request_id)


def test_existing_device_and_alert_behavior(registered_client):
    client = registered_client
    client.patch("/devices/RTR-401/status", json={"status": "offline"})
    device = client.get("/devices/RTR-401").json()
    alerts = client.get("/alerts").json()
    assert device["status"] == "offline"
    assert alerts[0]["device_id"] == "RTR-401"
