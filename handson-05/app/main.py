from fastapi import Depends, FastAPI, HTTPException, Query, status
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session

from app.database import Base, engine, get_db
from app.models import Device
from app.schemas import (
    AlertResponse,
    DeviceCreate,
    DeviceResponse,
    ProbeResponse,
    StatusUpdate,
    SummaryResponse,
)
from app.service import DeviceService, DuplicateDeviceError

Base.metadata.create_all(bind=engine)

app = FastAPI(title="NetPulse Network Device API", version="1.0.0")
DEFAULT_PAGE_SIZE = 20


@app.exception_handler(DuplicateDeviceError)
async def duplicate_device_handler(request, exc):
    return JSONResponse(status_code=409, content={"detail": str(exc)})


@app.get("/health")
def health():
    return {"status": "healthy", "service": "NetPulse"}


@app.post("/devices", response_model=DeviceResponse, status_code=status.HTTP_201_CREATED)
def create_device(payload: DeviceCreate, db: Session = Depends(get_db)):
    service = DeviceService(db)
    try:
        return service.create_device(payload.name, payload.device_type, payload.ip_address, payload.status)
    except DuplicateDeviceError as exc:
        raise HTTPException(status_code=409, detail=str(exc))


@app.get("/devices", response_model=list[DeviceResponse])
def list_devices(
    status: str | None = None,
    device_type: str | None = None,
    search: str | None = None,
    limit: int | None = Query(default=None, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
):
    if limit is None and offset > 0:
        limit = DEFAULT_PAGE_SIZE
    elif limit is None:
        limit = None
    return DeviceService(db).list_devices(status, device_type, search, limit, offset)


@app.get("/devices/summary", response_model=SummaryResponse)
def device_summary(db: Session = Depends(get_db)):
    return DeviceService(db).summary()


@app.get("/devices/{device_id}", response_model=DeviceResponse)
def get_device(device_id: int, db: Session = Depends(get_db)):
    device = DeviceService(db).get_device(device_id)
    if not device:
        raise HTTPException(status_code=404, detail="Device not found")
    return device


@app.patch("/devices/{device_id}/status", response_model=DeviceResponse)
def update_device_status(device_id: int, payload: StatusUpdate, db: Session = Depends(get_db)):
    service = DeviceService(db)
    device = service.get_device(device_id)
    if not device:
        raise HTTPException(status_code=404, detail="Device not found")
    return service.update_status(device, payload.status)


@app.get("/devices/{device_id}/probe", response_model=ProbeResponse)
def probe_device(device_id: int, db: Session = Depends(get_db)):
    service = DeviceService(db)
    device = service.get_device(device_id)
    if not device:
        raise HTTPException(status_code=404, detail="Device not found")
    return service.probe(device)


@app.get("/alerts", response_model=list[AlertResponse])
def list_alerts(db: Session = Depends(get_db)):
    return DeviceService(db).list_alerts()
