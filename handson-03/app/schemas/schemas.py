from datetime import datetime
from enum import Enum

from pydantic import BaseModel, ConfigDict, Field, IPvAnyAddress


class DeviceStatus(str, Enum):
    online = "online"
    offline = "offline"


class DeviceCreate(BaseModel):
    device_id: str = Field(min_length=1, max_length=100)
    name: str = Field(min_length=1, max_length=200)
    device_type: str = Field(min_length=1, max_length=100)
    ip_address: str
    status: DeviceStatus = DeviceStatus.online


class DeviceStatusUpdate(BaseModel):
    status: DeviceStatus


class DeviceResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    device_id: str
    name: str
    device_type: str
    ip_address: str
    status: DeviceStatus


class AlertResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    device_id: str
    message: str
    timestamp: datetime


class DeviceSummary(BaseModel):
    total_devices: int
    online_count: int
    offline_count: int
    device_types: dict[str, int]


class ProbeResponse(BaseModel):
    device_id: str
    simulated: bool = True
    reachable: bool
    status: DeviceStatus
