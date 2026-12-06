import structlog

from app.repository import DeviceRepository
from app.schemas import DeviceCreate, StatusUpdate


class DuplicateDeviceError(Exception):
    def __init__(self, device_id: str):
        self.device_id = device_id


class DeviceNotFoundError(Exception):
    def __init__(self, device_id: str):
        self.device_id = device_id


class DeviceService:
    def __init__(self, repository: DeviceRepository):
        self.repository = repository
        self.logger = structlog.get_logger("app")

    def register(self, data: DeviceCreate):
        self.logger.info("device_registration_requested", device_id=data.device_id)
        if self.repository.get_device(data.device_id) is not None:
            raise DuplicateDeviceError(data.device_id)
        device = self.repository.create_device(data)
        self.logger.info("device_registered", device_id=device.device_id)
        return device

    def list_devices(self):
        return self.repository.list_devices()

    def get_device(self, device_id: str):
        device = self.repository.get_device(device_id)
        if device is None:
            raise DeviceNotFoundError(device_id)
        return device

    def update_status(self, device_id: str, data: StatusUpdate):
        device = self.get_device(device_id)
        previous_status = device.status
        changed = self.repository.update_status(device, data.status)

        if changed:
            self.logger.info(
                "device_status_changed",
                device_id=device_id,
                previous_status=previous_status,
                new_status=data.status,
            )
            if previous_status == "online" and data.status == "offline":
                alert = self.repository.create_alert(
                    device_id,
                    f"Device {device_id} changed from online to offline",
                )
                self.logger.warning(
                    "offline_alert_created",
                    device_id=device_id,
                    alert_id=alert.id,
                )
        return device

    def summary(self):
        return self.repository.get_summary()

    def probe(self, device_id: str):
        device = self.get_device(device_id)
        return {
            "device_id": device.device_id,
            "reachable": device.status == "online",
            "status": device.status,
        }

    def list_alerts(self):
        return self.repository.list_alerts()
