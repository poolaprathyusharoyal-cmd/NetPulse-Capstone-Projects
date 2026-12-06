from fastapi import Depends, FastAPI, HTTPException, Query, status
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session

from . import repository, service
from .database import Base, engine, get_db
from .models import Device
from .schemas import DeviceCreate, DeviceResponse, DeviceSummary

Base.metadata.create_all(bind=engine)

app = FastAPI(title="NetPulse - Device Management", version="1.0.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/devices", response_model=DeviceResponse, status_code=status.HTTP_201_CREATED)
def register_device(data: DeviceCreate, db: Session = Depends(get_db)):
    try:
        return service.register_device(db, data)
    except service.DuplicateDeviceError as exc:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(exc)) from exc


@app.get("/devices/summary", response_model=DeviceSummary)
def device_summary(db: Session = Depends(get_db)):
    return repository.get_summary(db)


@app.get("/devices", response_model=list[DeviceResponse])
def list_devices(
    search: str | None = None,
    status: str | None = Query(default=None, pattern="^(online|offline)$"),
    device_type: str | None = Query(default=None, pattern="^(router|switch|server)$"),
    limit: int = Query(default=100, ge=1, le=1000),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
):
    return repository.get_devices(db, search, status, device_type, limit, offset)


@app.get("/devices/{device_id}", response_model=DeviceResponse)
def get_device(device_id: int, db: Session = Depends(get_db)):
    device = repository.get_device(db, device_id)
    if not device:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Device not found")
    return device
