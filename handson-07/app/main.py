from fastapi import Depends, FastAPI, Query, status
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import and_, func, or_, select
from sqlalchemy.orm import Session
from app.database import Base, engine, get_db
from app.models import Device, Alert
from app.schemas import (
    DeviceCreate, DeviceRead, DeviceSummary, AlertRead, AnalyticsResponse,
)
from app.service import DeviceService
from app.analytics import get_device_analytics

Base.metadata.create_all(bind=engine)

app = FastAPI(title="NetPulse Analytics", version="1.0.0")
app.add_middleware(CORS, allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"], allow_credentials=True, allow_methods=["*"], allow_headers=["*"])


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/devices", response_model=DeviceRead, status_code=status.HTTP_201_CREATED)
def register_device(data: DeviceCreate, db: Session = Depends(get_db)):
    return DeviceService(db).register(data)


@app.get("/devices", response_model=list[DeviceRead])
def list_devices(search: str | None = None, status: str | None = None, device_type: str | None = None, db: Session = Depends(get_db)):
    stmt = select(Device)
    if search:
        pattern = f"%{search.lower()}%"
        stmt = stmt.where(or_(func.lower(Device.name).like(pattern), func.lower(Device.ip_address).like(pattern)))
    if status:
        stmt = stmt.where(Device.status == status)
    if device_type:
        stmt = stmt.where(Device.device_type == device_type)
    return list(db.scalars(stmt.order_by(Device.name.asc(), Device.id.asc())))


@app.get("/devices/summary", response_model=DeviceSummary)
def device_summary(db: Session = Depends(get_db)):
    return DeviceService(db).repository.summary()


@app.get("/devices/{device_id}", response_model=DeviceRead)
def get_device(device_id: int, db: Session = Depends(get_db)):
    device = db.get(Device, device_id)
    if not device:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="Device not found")
    return device


@app.get("/alerts", response_model=list[AlertRead])
def list_alerts(db: Session = Depends(get_db)):
    stmt = select(Alert, Device.name).join(Device, Alert.device_id == Device.id).order_by(Alert.created_at.desc(), Alert.id.desc())
    rows = db.execute(stmt).all()
    return [
        {
            "id": row.Alert.id,
            "device_id": row.Alert.device_id,
            "device_name": row.name,
            "message": row.Alert.message,
            "severity": row.Alert.severity,
            "created_at": row.Alert.created_at,
            "is_demo": row.Alert.is_demo,
        }
        for row in rows
    ]


@app.get("/analytics/devices", response_model=AnalyticsResponse)
def analytics(db: Session = Depends(get_db)):
    return get_device_analytics(db)
