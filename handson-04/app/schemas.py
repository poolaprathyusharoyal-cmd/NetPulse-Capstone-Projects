from datetime import datetime

from pydantic import BaseModel, Field


class DeviceCreate(BaseModel):
    device_id: str = Field(min_length=1, max_length=64)
    name: str = Field(min_length=1, max_length=128)
    device_type: str = Field(min_length=1, max_length=64)
    ip_address: str = Field(min_length=1, max_length=64)
    status: str = Field(pattern="^(online|offline)$")


class StatusUpdate(BaseModel):
    status: str = Field(pattern="^(online|offline)$")


class DeviceResponse(BaseModel):
    device_id: str
    name: str
    device_type: str
    ip_address: str
    status: str
    created_at: datetime

    model_config = {"from_attributes": True}


class DeviceSummary(BaseModel):
    total: int
    online: int
    offline: int


class ProbeResponse(BaseModel):
    device_id: str
    reachable: bool
    status: str


class AlertResponse(BaseModel):
    id: int
    device_id: str
    message: str
    created_at: datetime

    model_config = {"from_attributes": True}
