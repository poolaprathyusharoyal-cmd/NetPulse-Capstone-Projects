import argparse
import sqlite3
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATABASE_PATH = PROJECT_ROOT / "netpulse.db"


def cleanup(confirm: bool, database_path: Path = DATABASE_PATH):
    print("Intended scope: delete only alert rows where is_demo=1.")
    print("Device records and non-demo alert records will not be changed.")
    if not confirm:
        print("Cleanup cancelled. Re-run with --confirm to proceed.")
        return
    if not database_path.exists():
        raise FileNotFoundError(f"Database not found: {database_path}")
    db = sqlite3.connect(database_path)
    try:
        count = db.execute("SELECT COUNT(*) FROM alerts WHERE is_demo=1").fetchone()[0]
        db.execute("DELETE FROM alerts WHERE is_demo=1")
        db.commit()
        print(f"Demo alerts removed: {count}")
    finally:
        db.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--confirm", action="store_true")
    args = parser.parse_args()
    cleanup(args.confirm)
