from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from typing import Annotated

from fastapi import Depends, FastAPI
from sqlalchemy.orm import Session

from app.db.database import Base, engine, get_session
from app.db import models  # noqa: F401 - import ORM tables before create_all
from app.repositories.sqlalchemy_device_repository import SQLAlchemyDeviceRepository
from app.services.device_service import DeviceService
from app.schemas.schemas import (
    AlertResponse,
    DeviceCreate,
    DeviceResponse,
    DeviceStatusUpdate,
    DeviceSummary,
    ProbeResponse,
)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(title="NetPulse", version="1.0.0", lifespan=lifespan)


def get_device_service(
    session: Annotated[Session, Depends(get_session, scope="function")],
) -> DeviceService:
    return DeviceService(SQLAlchemyDeviceRepository(session))


SessionService = Annotated[DeviceService, Depends(get_device_service)]


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/devices", response_model=DeviceResponse, status_code=201)
def register_device(data: DeviceCreate, service: SessionService) -> DeviceResponse:
    return service.register_device(data)


@app.get("/devices", response_model=list[DeviceResponse])
def list_devices(service: SessionService) -> list[DeviceResponse]:
    return service.list_devices()


@app.get("/devices/summary", response_model=DeviceSummary)
def device_summary(service: SessionService) -> DeviceSummary:
    return service.summarize()


@app.get("/devices/{device_id}/probe", response_model=ProbeResponse)
def probe_device(device_id: str, service: SessionService) -> ProbeResponse:
    return service.probe(device_id)


@app.get("/devices/{device_id}", response_model=DeviceResponse)
def get_device(device_id: str, service: SessionService) -> DeviceResponse:
    return service.get_device(device_id)


@app.patch("/devices/{device_id}/status", response_model=DeviceResponse)
def update_device_status(
    device_id: str,
    update: DeviceStatusUpdate,
    service: SessionService,
) -> DeviceResponse:
    return service.update_status(device_id, update)


@app.get("/alerts", response_model=list[AlertResponse])
def list_alerts(service: SessionService) -> list[AlertResponse]:
    return service.list_alerts()
