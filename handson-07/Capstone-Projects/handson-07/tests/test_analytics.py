from app.models import Device, Alert


def create_data(db):
    router = Device(name="RTR-1", device_type="Router", ip_address="10.2.0.1", status="offline")
    switch = Device(name="SW-1", device_type="Switch", ip_address="10.2.0.2", status="online")
    server = Device(name="SRV-1", device_type="Server", ip_address="10.2.0.3", status="offline")
    db.add_all([router, switch, server]); db.flush()
    db.add_all([
        Alert(device_id=router.id, message="Critical outage", severity="critical", is_demo=False),
        Alert(device_id=router.id, message="Repeated link warning", severity="high", is_demo=True),
        Alert(device_id=switch.id, message="Switch update", severity="low", is_demo=False),
    ])
    db.commit()


def test_empty_database(client):
    response = client.get("/analytics/devices")
    assert response.status_code == 200
    data = response.json()
    assert data["device_totals"] == {"total":0,"online":0,"offline":0}
    assert data["total_alerts"] == 0
    assert data["latest_alerts"] == []


def test_analytics_totals_distribution_and_alerts(client, db):
    create_data(db)
    data = client.get("/analytics/devices").json()
    assert data["device_totals"] == {"total":3,"online":1,"offline":2}
    assert data["total_alerts"] == 3
    distribution = {row["device_type"]: row for row in data["device_distribution"]}
    assert distribution["Router"]["offline"] == 1
    assert distribution["Server"]["offline"] == 1
    assert distribution["Switch"]["online"] == 1


def test_left_join_and_repeated_having(client, db):
    create_data(db)
    data = client.get("/analytics/devices").json()
    per_device = {row["device_name"]: row["alert_count"] for row in data["alerts_per_device"]}
    assert per_device == {"RTR-1":2,"SW-1":1,"SRV-1":0}
    repeated = data["repeated_alert_devices"]
    assert len(repeated) == 1
    assert repeated[0]["device_name"] == "RTR-1"
    assert repeated[0]["alert_count"] == 2


def test_latest_alert_order_and_empty_alerts(client, db):
    create_data(db)
    data = client.get("/analytics/devices").json()
    latest = data["latest_alerts"]
    assert len(latest) == 3
    assert latest[0]["created_at"] >= latest[-1]["created_at"]


def test_and_or_conditions(client, db):
    create_data(db)
    data = client.get("/analytics/devices").json()
    offline_critical = data["offline_devices_with_critical_alerts"]
    assert len(offline_critical) == 1
    assert offline_critical[0]["device_name"] == "RTR-1"
    assert data["high_or_critical_alert_count"] == 2


def test_schema_fields(client):
    data = client.get("/analytics/devices").json()
    required = {"device_totals","device_distribution","total_alerts","alerts_per_device","repeated_alert_devices","latest_alerts","offline_devices_with_critical_alerts","high_or_critical_alert_count"}
    assert required.issubset(data.keys())
