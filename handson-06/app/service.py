from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from . import repository
from .schemas import DeviceCreate


class DuplicateDeviceError(Exception):
    pass


def register_device(db: Session, data: DeviceCreate):
    if repository.find_by_ip(db, data.ip_address):
        raise DuplicateDeviceError("A device with this IP address is already registered")

    try:
        return repository.create_device(db, data)
    except IntegrityError as exc:
        db.rollback()
        raise DuplicateDeviceError("A device with this IP address is already registered") from exc
