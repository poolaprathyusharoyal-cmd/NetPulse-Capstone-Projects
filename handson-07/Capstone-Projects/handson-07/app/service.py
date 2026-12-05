import ipaddress
from fastapi import HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from app.repository import DeviceRepository
from app.schemas import DeviceCreate


class DeviceService:
    def __init__(self, db: Session):
        self.repository = DeviceRepository(db)
        self.db = db

    def register(self, data: DeviceCreate):
        try:
            ipaddress.IPv4Address(data.ip_address)
        except ipaddress.AddressValueError:
            raise HTTPException(status_code=422, detail="ip_address must be a valid IPv4 address")

        existing = self.repository.get_by_name_or_ip(data.name, data.ip_address)
        if existing:
            raise HTTPException(status_code=409, detail="Device name or IP address already exists")
        try:
            return self.repository.create(data)
        except IntegrityError:
            self.db.rollback()
            raise HTTPException(status_code=409, detail="Device name or IP address already exists")
