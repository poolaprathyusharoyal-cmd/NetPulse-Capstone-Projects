import sqlite3
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATABASE_PATH = PROJECT_ROOT / "netpulse.db"

QUERIES = {
    "Device aggregation": "SELECT device_type, status, COUNT(*) FROM devices GROUP BY device_type, status",
    "Alert counts by device": "SELECT d.id, d.name, COUNT(a.id) FROM devices d LEFT JOIN alerts a ON a.device_id=d.id GROUP BY d.id, d.name",
    "Device-alert join": "SELECT d.id, d.name, a.id, a.severity FROM devices d INNER JOIN alerts a ON a.device_id=d.id",
    "Latest-alert lookup": "SELECT d.name, a.message, a.created_at FROM alerts a JOIN devices d ON d.id=a.device_id ORDER BY a.created_at DESC, a.id DESC LIMIT 10",
}


def inspect_database():
    if not DATABASE_PATH.exists():
        print(f"Database not found: {DATABASE_PATH}")
        return
    connection = sqlite3.connect(DATABASE_PATH)
    try:
        integrity = connection.execute("PRAGMA integrity_check;").fetchall()
        foreign_keys = connection.execute("PRAGMA foreign_key_check;").fetchall()
        print("Database integrity:", integrity)
        print("Foreign-key issues:", foreign_keys)
        for label, query in QUERIES.items():
            print(f"\n[{label}]\nQuery: {query}")
            plan = connection.execute("EXPLAIN QUERY PLAN " + query).fetchall()
            for row in plan:
                print("Plan:", row)
                detail = str(row[3]).lower()
                print("Uses scan:", "scan" in detail)
                print("Uses index:", "using index" in detail or "using covering index" in detail)
    finally:
        connection.close()


if __name__ == "__main__":
    inspect_database()
