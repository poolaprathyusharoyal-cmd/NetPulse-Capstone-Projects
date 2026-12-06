from collections import Counter

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.models import AlertRow, DeviceRow
from app.schemas.schemas import AlertResponse, DeviceCreate, DeviceResponse, DeviceSummary, DeviceStatus


class SQLAlchemyDeviceRepository:
    def __init__(self, session: Session):
        self.session = session

    @staticmethod
    def _device_response(row: DeviceRow) -> DeviceResponse:
        return DeviceResponse.model_validate(row)

    def create(self, data: DeviceCreate) -> DeviceResponse:
        row = DeviceRow(
            device_id=data.device_id,
            name=data.name,
            device_type=data.device_type,
            ip_address=data.ip_address,
            status=data.status.value,
        )
        self.session.add(row)
        self.session.flush()
        return self._device_response(row)

    def get(self, device_id: str) -> DeviceResponse | None:
        row = self.session.scalar(select(DeviceRow).where(DeviceRow.device_id == device_id))
        return self._device_response(row) if row else None

    def list_devices(self) -> list[DeviceResponse]:
        rows = self.session.scalars(select(DeviceRow).order_by(DeviceRow.device_id)).all()
        return [self._device_response(row) for row in rows]

    def update_status(self, device_id: str, status: str) -> DeviceResponse | None:
        row = self.session.scalar(select(DeviceRow).where(DeviceRow.device_id == device_id))
        if row is None:
            return None
        row.status = status
        self.session.flush()
        return self._device_response(row)

    def add_alert(self, device_id: str, message: str) -> AlertResponse:
        row = AlertRow(device_id=device_id, message=message)
        self.session.add(row)
        self.session.flush()
        return AlertResponse.model_validate(row)

    def list_alerts(self) -> list[AlertResponse]:
        rows = self.session.scalars(select(AlertRow).order_by(AlertRow.id)).all()
        return [AlertResponse.model_validate(row) for row in rows]

    def summarize(self) -> DeviceSummary:
        rows = self.session.scalars(select(DeviceRow)).all()
        counts = Counter(row.status for row in rows)
        type_counts = Counter(row.device_type for row in rows)
        return DeviceSummary(
            total_devices=len(rows),
            online_count=counts[DeviceStatus.online.value],
            offline_count=counts[DeviceStatus.offline.value],
            device_types=dict(sorted(type_counts.items())),
        )
