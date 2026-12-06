from typing import Protocol

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models import Alert, Device


class DeviceRepository(Protocol):
    def create_device(self, data) -> Device: ...
    def get_device(self, device_id: str) -> Device | None: ...
    def list_devices(self) -> list[Device]: ...
    def update_status(self, device: Device, status: str) -> bool: ...
    def get_summary(self) -> dict[str, int]: ...
    def list_alerts(self) -> list[Alert]: ...
    def create_alert(self, device_id: str, message: str) -> Alert: ...


class SQLAlchemyDeviceRepository:
    def __init__(self, session: Session):
        self.session = session

    def create_device(self, data) -> Device:
        device = Device(**data.model_dump())
        self.session.add(device)
        self.session.flush()
        return device

    def get_device(self, device_id: str) -> Device | None:
        return self.session.get(Device, device_id)

    def list_devices(self) -> list[Device]:
        return list(self.session.scalars(select(Device).order_by(Device.device_id)))

    def update_status(self, device: Device, status: str) -> bool:
        changed = device.status != status
        if changed:
            device.status = status
        return changed

    def get_summary(self) -> dict[str, int]:
        total = self.session.scalar(select(func.count()).select_from(Device)) or 0
        online = self.session.scalar(
            select(func.count()).select_from(Device).where(Device.status == "online")
        ) or 0
        offline = self.session.scalar(
            select(func.count()).select_from(Device).where(Device.status == "offline")
        ) or 0
        return {"total": total, "online": online, "offline": offline}

    def list_alerts(self) -> list[Alert]:
        return list(self.session.scalars(select(Alert).order_by(Alert.id)))

    def create_alert(self, device_id: str, message: str) -> Alert:
        alert = Alert(device_id=device_id, message=message)
        self.session.add(alert)
        self.session.flush()
        return alert
