import sqlite3
from datetime import datetime, timezone
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATABASE_PATH = PROJECT_ROOT / "netpulse.db"

DEVICES = [
    ("RTR-103", "Router", "10.0.1.103", "offline"),
    ("SW-201", "Switch", "10.0.2.201", "online"),
]


def seed(database_path: Path = DATABASE_PATH):
    if not database_path.exists():
        raise FileNotFoundError("Start the FastAPI backend once so SQLAlchemy creates the database tables.")
    db = sqlite3.connect(database_path)
    db.execute("PRAGMA foreign_keys=ON")
    created = 0
    try:
        for name, device_type, ip_address, status in DEVICES:
            if db.execute("SELECT id FROM devices WHERE name=? OR ip_address=?", (name, ip_address)).fetchone():
                continue
            db.execute(
                "INSERT INTO devices (name, device_type, ip_address, status, created_at) VALUES (?, ?, ?, ?, ?)",
                (name, device_type, ip_address, status, datetime.now(timezone.utc).isoformat()),
            )
            created += 1
        db.commit()
        print(f"Devices created: {created}")
    finally:
        db.close()


if __name__ == "__main__":
    seed()
