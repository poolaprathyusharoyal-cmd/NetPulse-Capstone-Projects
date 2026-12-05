from sqlalchemy import case, func, or_, select
from sqlalchemy.orm import Session
from app.models import Device, Alert


class DeviceRepository:
    def __init__(self, db: Session):
        self.db = db

    def create(self, data) -> Device:
        device = Device(**data.model_dump())
        self.db.add(device)
        self.db.commit()
        self.db.refresh(device)
        return device

    def get_by_id(self, device_id: int) -> Device | None:
        return self.db.get(Device, device_id)

    def get_by_name_or_ip(self, name: str, ip_address: str) -> Device | None:
        stmt = select(Device).where(or_(Device.name == name, Device.ip_address == ip_address))
        return self.db.scalar(stmt)

    def list(self, search: str | None = None, status: str | None = None, device_type: str | None = None):
        stmt = select(Device)
        if search:
            pattern = f"%{search.lower()}%"
            stmt = stmt.where(or_(func.lower(Device.name).like(pattern), func.lower(Device.ip_address).like(pattern)))
        if status:
            stmt = stmt.where(Device.status == status)
        if device_type:
            stmt = stmt.where(Device.device_type == device_type)
        return list(self.db.scalars(stmt.order_by(Device.name.asc(), Device.id.asc())))

    def summary(self):
        row = self.db.execute(select(
            func.count(Device.id),
            func.sum(case((Device.status == "online", 1), else_=0)),
            func.sum(case((Device.status == "offline", 1), else_=0)),
        )).one()
        return {"total": row[0] or 0, "online": row[1] or 0, "offline": row[2] or 0}


class AlertRepository:
    def __init__(self, db: Session):
        self.db = db

    def list(self):
        stmt = select(Alert).join(Device, Alert.device_id == Device.id).order_by(Alert.created_at.desc(), Alert.id.desc())
        return list(self.db.scalars(stmt))
