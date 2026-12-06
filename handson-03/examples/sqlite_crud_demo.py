from pathlib import Path

from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session, sessionmaker

from app.db.database import Base
from app.db.models import DeviceRow


def run_demo() -> None:
    database_path = Path("./examples/netpulse_crud_demo.db")
    if database_path.exists():
        database_path.unlink()

    engine = create_engine(f"sqlite:///{database_path}", connect_args={"check_same_thread": False})
    Base.metadata.create_all(engine)
    DemoSession = sessionmaker(bind=engine, expire_on_commit=False)

    with DemoSession() as session:
        created = DeviceRow(
            device_id="DEMO-1",
            name="Demo Router",
            device_type="router",
            ip_address="10.0.0.1",
            status="online",
        )
        session.add(created)
        session.commit()
        print("CREATE: Added DEMO-1 and committed it to the temporary SQLite database.")

    with DemoSession() as session:
        read = session.scalar(select(DeviceRow).where(DeviceRow.device_id == "DEMO-1"))
        print(f"READ: Retrieved device {read.name if read else 'not found'}.")

    with DemoSession() as session:
        read = session.scalar(select(DeviceRow).where(DeviceRow.device_id == "DEMO-1"))
        if read:
            read.status = "offline"
            session.commit()
            print("UPDATE: Changed DEMO-1 status to offline and committed the change.")

    with DemoSession() as session:
        read = session.scalar(select(DeviceRow).where(DeviceRow.device_id == "DEMO-1"))
        if read:
            session.delete(read)
            session.commit()
            print("DELETE: Used session.delete() to remove DEMO-1, then committed.")

    database_path.unlink()
    print("The temporary demo database was removed. Production and lab records were not changed.")


if __name__ == "__main__":
    run_demo()
