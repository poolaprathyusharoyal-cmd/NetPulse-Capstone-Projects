from fastapi import HTTPException, status

from app.repositories.device_repository import DeviceRepository
from app.schemas.schemas import (
    AlertResponse,
    DeviceCreate,
    DeviceResponse,
    DeviceStatus,
    DeviceStatusUpdate,
    DeviceSummary,
    ProbeResponse,
)


class DeviceService:
    def __init__(self, repository: DeviceRepository):
        self.repository = repository

    def register_device(self, data: DeviceCreate) -> DeviceResponse:
        if self.repository.get(data.device_id) is not None:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Device already exists")
        return self.repository.create(data)

    def list_devices(self) -> list[DeviceResponse]:
        return self.repository.list_devices()

    def get_device(self, device_id: str) -> DeviceResponse:
        device = self.repository.get(device_id)
        if device is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Device not found")
        return device

    def update_status(self, device_id: str, update: DeviceStatusUpdate) -> DeviceResponse:
        current = self.repository.get(device_id)
        if current is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Device not found")

        new_status = update.status.value
        if current.status == DeviceStatus.offline and new_status == DeviceStatus.offline:
            return current

        updated = self.repository.update_status(device_id, new_status)
        if updated is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Device not found")

        if current.status == DeviceStatus.online and new_status == DeviceStatus.offline:
            self.repository.add_alert(device_id, f"Device {device_id} changed from online to offline")

        return updated

    def list_alerts(self) -> list[AlertResponse]:
        return self.repository.list_alerts()

    def summarize(self) -> DeviceSummary:
        return self.repository.summarize()

    def probe(self, device_id: str) -> ProbeResponse:
        device = self.repository.get(device_id)
        if device is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Device not found")
        return ProbeResponse(device_id=device.device_id, simulated=True, reachable=True, status=device.status)
