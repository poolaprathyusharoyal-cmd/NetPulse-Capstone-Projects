from sqlalchemy import func
from sqlalchemy.orm import Session

from app.models import Alert, Device


class DeviceRepository:
    def __init__(self, db: Session):
        self.db = db

    def create(self, name: str, device_type: str, ip_address: str, status: str) -> Device:
        device = Device(name=name, device_type=device_type, ip_address=ip_address, status=status)
        self.db.add(device)
        self.db.commit()
        self.db.refresh(device)
        return device

    def get_by_id(self, device_id: int) -> Device | None:
        return self.db.get(Device, device_id)

    def find_duplicate(self, name: str, ip_address: str) -> Device | None:
        return self.db.query(Device).filter((Device.name == name) | (Device.ip_address == ip_address)).first()

    def list_devices(self, status: str | None, device_type: str | None, search: str | None,
                     limit: int | None, offset: int) -> list[Device]:
        query = self.db.query(Device)
        if status:
            query = query.filter(func.lower(Device.status) == status.lower())
        if device_type:
            query = query.filter(func.lower(Device.device_type) == device_type.lower())
        if search:
            query = query.filter(func.lower(Device.name).contains(search.lower()))
        query = query.order_by(Device.id.asc())
        if offset:
            query = query.offset(offset)
        if limit is not None:
            query = query.limit(limit)
        return query.all()

    def update_status(self, device: Device, status: str) -> Device:
        device.status = status
        self.db.commit()
        self.db.refresh(device)
        return device

    def summary(self) -> dict:
        total = self.db.query(func.count(Device.id)).scalar() or 0
        online = self.db.query(func.count(Device.id)).filter(Device.status == "online").scalar() or 0
        offline = self.db.query(func.count(Device.id)).filter(Device.status == "offline").scalar() or 0
        return {"total_devices": total, "online_devices": online, "offline_devices": offline}


class AlertRepository:
    def __init__(self, db: Session):
        self.db = db

    def create_if_missing(self, device: Device) -> Alert:
        existing = self.db.query(Alert).filter(Alert.device_id == device.id).first()
        if existing:
            return existing
        alert = Alert(device_id=device.id, message=f"Device {device.name} went offline")
        self.db.add(alert)
        self.db.commit()
        self.db.refresh(alert)
        return alert

    def list_alerts(self) -> list[Alert]:
        return self.db.query(Alert).order_by(Alert.id.asc()).all()
