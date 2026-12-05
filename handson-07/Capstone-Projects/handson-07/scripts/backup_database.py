import sqlite3
from datetime import datetime
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATABASE_PATH = PROJECT_ROOT / "netpulse.db"
BACKUP_DIR = PROJECT_ROOT / "backups"


def verify_database(connection):
    integrity = connection.execute("PRAGMA integrity_check;").fetchall()
    foreign_keys = connection.execute("PRAGMA foreign_key_check;").fetchall()
    return integrity, foreign_keys


def backup_database():
    if not DATABASE_PATH.exists():
        raise FileNotFoundError(f"Database not found: {DATABASE_PATH}")
    BACKUP_DIR.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_path = BACKUP_DIR / f"netpulse_{stamp}.db"
    source = sqlite3.connect(DATABASE_PATH)
    destination = sqlite3.connect(backup_path)
    try:
        source.backup(destination)
    finally:
        destination.close()
        source.close()
    if not backup_path.exists() or backup_path.stat().st_size == 0:
        raise IOError("Backup file was not created correctly")
    backup = sqlite3.connect(backup_path)
    try:
        integrity, foreign_keys = verify_database(backup)
    finally:
        backup.close()
    print(f"Backup created: {backup_path}")
    print(f"integrity_check: {[row[0] for row in integrity]}")
    print(f"foreign_key_check: {len(foreign_keys)} issue(s)")
    return backup_path


if __name__ == "__main__":
    backup_database()
