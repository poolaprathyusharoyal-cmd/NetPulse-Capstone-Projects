from sqlalchemy import select

from app.db.models import AlertRow, DeviceRow
from app.repositories.sqlalchemy_device_repository import SQLAlchemyDeviceRepository
from app.schemas.schemas import DeviceCreate, DeviceStatusUpdate
from app.services.device_service import DeviceService


def test_persistence_across_separate_sessions(temp_db):
    create = DeviceCreate(
        device_id="PERSIST-1",
        name="Persistent Router",
        device_type="router",
        ip_address="10.0.0.1",
        status="online",
    )

    with temp_db() as session:
        service = DeviceService(SQLAlchemyDeviceRepository(session))
        service.register_device(create)
        session.commit()

    with temp_db() as session:
        row = session.scalar(select(DeviceRow).where(DeviceRow.device_id == "PERSIST-1"))
        assert row is not None
        assert row.name == "Persistent Router"


def test_status_and_alert_roll_back_atomically(temp_db):
    create = DeviceCreate(
        device_id="ROLLBACK-1",
        name="Rollback Router",
        device_type="router",
        ip_address="10.0.0.2",
        status="online",
    )

    with temp_db() as session:
        service = DeviceService(SQLAlchemyDeviceRepository(session))
        service.register_device(create)
        session.commit()

    with temp_db() as session:
        repository = SQLAlchemyDeviceRepository(session)

        original_add_alert = repository.add_alert
        def failing_add_alert(device_id: str, message: str):
            original_add_alert(device_id, message)
            raise RuntimeError("simulated transaction failure")

        repository.add_alert = failing_add_alert
        service = DeviceService(repository)

        try:
            service.update_status("ROLLBACK-1", DeviceStatusUpdate(status="offline"))
        except RuntimeError:
            session.rollback()

        device = session.scalar(select(DeviceRow).where(DeviceRow.device_id == "ROLLBACK-1"))
        alerts = session.scalars(select(AlertRow).where(AlertRow.device_id == "ROLLBACK-1")).all()
        assert device.status == "online"
        assert alerts == []
