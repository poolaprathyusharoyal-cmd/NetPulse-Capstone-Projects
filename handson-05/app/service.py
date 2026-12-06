from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models import Alert, Device
from app.repository import AlertRepository, DeviceRepository


class DuplicateDeviceError(Exception):
    pass


class DeviceService:
    def __init__(self, db: Session):
        self.db = db
        self.devices = DeviceRepository(db)
        self.alerts = AlertRepository(db)

    def create_device(self, name: str, device_type: str, ip_address: str, status: str) -> Device:
        duplicate = self.devices.find_duplicate(name, ip_address)
        if duplicate:
            raise DuplicateDeviceError("A device with this name or IP address already exists")
        try:
            device = self.devices.create(name, device_type, ip_address, status)
        except IntegrityError:
            self.db.rollback()
            raise DuplicateDeviceError("A device with this name or IP address already exists")
        return device

    def get_device(self, device_id: int) -> Device | None:
        return self.devices.get_by_id(device_id)

    def list_devices(self, status: str | None, device_type: str | None, search: str | None,
                     limit: int | None, offset: int) -> list[Device]:
        return self.devices.list_devices(status, device_type, search, limit, offset)

    def update_status(self, device: Device, status: str) -> Device:
        previous_status = device.status
        updated = self.devices.update_status(device, status)
        if previous_status == "online" and status == "offline":
            self.alerts.create_if_missing(updated)
        return updated

    def probe(self, device: Device) -> dict:
        return {
            "device_id": device.id,
            "name": device.name,
            "status": device.status,
            "reachable": device.status == "online",
        }

    def summary(self) -> dict:
        return self.devices.summary()

    def list_alerts(self) -> list[Alert]:
        return self.alerts.list_alerts()
