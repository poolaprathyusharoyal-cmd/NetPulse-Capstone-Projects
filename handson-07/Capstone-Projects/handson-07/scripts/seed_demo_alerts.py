import sqlite3
from datetime import datetime, timedelta, timezone
from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))
DATABASE_PATH = PROJECT_ROOT / "netpulse.db"


def verify_schema(connection):
    tables = {row[0] for row in connection.execute("SELECT name FROM sqlite_master WHERE type='table'")}
    if not {"devices", "alerts"}.issubset(tables):
        raise RuntimeError("Required schema is missing. Start the backend once to create devices and alerts tables.")


def seed(database_path: Path = DATABASE_PATH):
    print(f"Actual database: {database_path}")
    if not database_path.exists():
        raise FileNotFoundError("Database does not exist. Start the FastAPI backend or run seed_devices.py first.")
    db = sqlite3.connect(database_path)
    db.execute("PRAGMA foreign_keys=ON")
    try:
        verify_schema(db)
        if database_path == DATABASE_PATH:
            from scripts.backup_database import backup_database
            backup_path = backup_database()
            print(f"Backup verified before seeding: {backup_path}")
        else:
            print("Temporary test database: backup step intentionally skipped")

        names = [("RTR-103", "Core Router RTR-103"), ("SW-201", "Access Switch SW-201")]
        missing = []
        for name, label in names:
            row = db.execute("SELECT id, name FROM devices WHERE name = ?", (name,)).fetchone()
            if not row:
                missing.append(label)
        if missing:
            print("Missing required devices:")
            for label in missing:
                print(f"- {label}")
            print("Create these devices using POST /devices or scripts/seed_devices.py. No alerts were added.")
            return

        records = [
            ("demo:rtr-103:critical:1", "RTR-103", "Core router link flap detected", "critical", 0),
            ("demo:rtr-103:high:2", "RTR-103", "Repeated routing instability", "high", 1),
            ("demo:sw-201:medium:1", "SW-201", "Access switch uplink latency increased", "medium", 2),
            ("demo:sw-201:low:1", "SW-201", "Interface utilization warning resolved", "low", 3),
        ]
        created = 0
        for demo_key, device_name, message, severity, hours_ago in records:
            device = db.execute("SELECT id FROM devices WHERE name = ?", (device_name,)).fetchone()
            existing = db.execute("SELECT id FROM alerts WHERE demo_key = ?", (demo_key,)).fetchone()
            if existing:
                continue
            timestamp = datetime.now(timezone.utc) - timedelta(hours=hours_ago)
            db.execute("INSERT INTO alerts (device_id, message, severity, created_at, is_demo, demo_key) VALUES (?, ?, ?, ?, 1, ?)",
                       (device[0], message, severity, timestamp.isoformat(), demo_key))
            created += 1
        db.commit()
        print(f"Demo alerts created: {created}")
        print(f"Demo alerts now present: {db.execute('SELECT COUNT(*) FROM alerts WHERE is_demo=1').fetchone()[0]}")
    finally:
        db.close()


if __name__ == "__main__":
    seed()
