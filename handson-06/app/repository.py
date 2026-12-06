from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from .models import Device


def create_device(db: Session, data) -> Device:
    device = Device(**data.model_dump())
    db.add(device)
    db.commit()
    db.refresh(device)
    return device


def find_by_ip(db: Session, ip_address: str) -> Device | None:
    return db.scalar(select(Device).where(Device.ip_address == ip_address))


def get_devices(db: Session, search: str | None, status: str | None,
                device_type: str | None, limit: int, offset: int) -> list[Device]:
    statement = select(Device)

    if search:
        pattern = f"%{search.lower()}%"
        statement = statement.where(
            or_(func.lower(Device.name).like(pattern), func.lower(Device.ip_address).like(pattern))
        )
    if status:
        statement = statement.where(Device.status == status)
    if device_type:
        type_map = {"router": "Router", "switch": "Switch", "server": "Server"}
        statement = statement.where(Device.device_type == type_map[device_type])

    statement = statement.order_by(Device.id.asc()).limit(limit).offset(offset)
    return list(db.scalars(statement).all())


def get_device(db: Session, device_id: int) -> Device | None:
    return db.scalar(select(Device).where(Device.id == device_id))


def get_summary(db: Session) -> dict:
    total = db.scalar(select(func.count(Device.id))) or 0
    online = db.scalar(select(func.count(Device.id)).where(Device.status == "online")) or 0
    offline = db.scalar(select(func.count(Device.id)).where(Device.status == "offline")) or 0
    return {"total": total, "online": online, "offline": offline}
