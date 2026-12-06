from contextlib import asynccontextmanager

import structlog
from fastapi import Depends, FastAPI, Request
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session

from app.database import Base, engine, get_session
from app.logging_config import configure_logging
from app.middleware import RequestIDMiddleware
from app.models import Alert, Device
from app.repository import SQLAlchemyDeviceRepository
from app.schemas import (
    AlertResponse,
    DeviceCreate,
    DeviceResponse,
    DeviceSummary,
    ProbeResponse,
    StatusUpdate,
)
from app.service import DeviceNotFoundError, DeviceService, DuplicateDeviceError

configure_logging()


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(title="NetPulse", version="1.0.0", lifespan=lifespan)
app.add_middleware(RequestIDMiddleware)


def build_service(session: Session) -> DeviceService:
    repository = SQLAlchemyDeviceRepository(session)
    return DeviceService(repository)


@app.exception_handler(DuplicateDeviceError)
async def duplicate_device_handler(request: Request, exc: DuplicateDeviceError):
    logger = structlog.get_logger("app")
    logger.warning("duplicate_device", error_type="DuplicateDeviceError", device_id=exc.device_id)
    return JSONResponse(status_code=409, content={"detail": f"Device {exc.device_id} already exists"})


@app.exception_handler(DeviceNotFoundError)
async def device_not_found_handler(request: Request, exc: DeviceNotFoundError):
    logger = structlog.get_logger("app")
    logger.warning("device_not_found", error_type="DeviceNotFoundError", device_id=exc.device_id)
    return JSONResponse(status_code=404, content={"detail": f"Device {exc.device_id} not found"})


@app.get("/health")
async def health():
    return {"status": "ok", "service": "NetPulse"}


@app.post("/devices", response_model=DeviceResponse, status_code=201)
async def register_device(data: DeviceCreate, session: Session = Depends(get_session)):
    return build_service(session).register(data)


@app.get("/devices", response_model=list[DeviceResponse])
async def list_devices(session: Session = Depends(get_session)):
    return build_service(session).list_devices()


@app.get("/devices/summary", response_model=DeviceSummary)
async def device_summary(session: Session = Depends(get_session)):
    return build_service(session).summary()


@app.get("/devices/{device_id}", response_model=DeviceResponse)
async def get_device(device_id: str, session: Session = Depends(get_session)):
    return build_service(session).get_device(device_id)


@app.patch("/devices/{device_id}/status", response_model=DeviceResponse)
async def update_status(
    device_id: str,
    data: StatusUpdate,
    session: Session = Depends(get_session),
):
    return build_service(session).update_status(device_id, data)


@app.get("/devices/{device_id}/probe", response_model=ProbeResponse)
async def probe_device(device_id: str, session: Session = Depends(get_session)):
    return build_service(session).probe(device_id)


@app.get("/alerts", response_model=list[AlertResponse])
async def list_alerts(session: Session = Depends(get_session)):
    return build_service(session).list_alerts()
