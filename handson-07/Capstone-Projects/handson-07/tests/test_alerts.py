from app.models import Alert


def test_alert_listing_empty(client):
    assert client.get("/alerts").json() == []


def test_demo_alert_seed_is_idempotent(db, tmp_path):
    from scripts.seed_demo_alerts import seed
    from scripts.cleanup_demo_alerts import cleanup
    device_path = tmp_path / "seed.db"
    import sqlite3
    db_conn = sqlite3.connect(device_path)
    db_conn.execute("CREATE TABLE devices (id INTEGER PRIMARY KEY, name TEXT NOT NULL UNIQUE, device_type TEXT, ip_address TEXT UNIQUE, status TEXT, created_at TEXT)")
    db_conn.execute("CREATE TABLE alerts (id INTEGER PRIMARY KEY, device_id INTEGER, message TEXT, severity TEXT, created_at TEXT, is_demo INTEGER, demo_key TEXT UNIQUE)")
    db_conn.execute("INSERT INTO devices (name,device_type,ip_address,status,created_at) VALUES ('RTR-103','Router','10.0.1.103','offline','2026-01-01')")
    db_conn.execute("INSERT INTO devices (name,device_type,ip_address,status,created_at) VALUES ('SW-201','Switch','10.0.2.201','online','2026-01-01')")
    db_conn.execute("INSERT INTO alerts (device_id,message,severity,created_at,is_demo,demo_key) VALUES (1,'Real','low','2026-01-01',0,NULL)")
    db_conn.commit(); db_conn.close()
    seed(device_path)
    seed(device_path)
    db_conn = sqlite3.connect(device_path)
    assert db_conn.execute("SELECT COUNT(*) FROM alerts WHERE is_demo=1").fetchone()[0] == 4
    assert db_conn.execute("SELECT COUNT(*) FROM alerts WHERE message='Real'").fetchone()[0] == 1
    db_conn.close()
    cleanup(True, device_path)
    db_conn = sqlite3.connect(device_path)
    assert db_conn.execute("SELECT COUNT(*) FROM alerts WHERE is_demo=1").fetchone()[0] == 0
    assert db_conn.execute("SELECT COUNT(*) FROM devices").fetchone()[0] == 2
    assert db_conn.execute("SELECT COUNT(*) FROM alerts WHERE message='Real'").fetchone()[0] == 1
    db_conn.close()
