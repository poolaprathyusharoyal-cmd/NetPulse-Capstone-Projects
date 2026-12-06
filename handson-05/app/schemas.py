from datetime import datetime

from pydantic import BaseModel, Field, IPvAnyAddress, field_validator


class DeviceCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    device_type: str = Field(min_length=1, max_length=50)
    ip_address: str
    status: str = "online"

    @field_validator("name", "device_type", "ip_address")
    @classmethod
    def trim_nonempty(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("must not be blank")
        return value

    @field_validator("ip_address")
    @classmethod
    def validate_ip(cls, value: str) -> str:
        return str(IPvAnyAddress(value))

    @field_validator("status")
    @classmethod
    def validate_status(cls, value: str) -> str:
        value = value.lower().strip()
        if value not in {"online", "offline"}:
            raise ValueError("status must be online or offline")
        return value


class DeviceResponse(BaseModel):
    id: int
    name: str
    device_type: str
    ip_address: str
    status: str

    model_config = {"from_attributes": True}


class StatusUpdate(BaseModel):
    status: str

    @field_validator("status")
    @classmethod
    def validate_status(cls, value: str) -> str:
        value = value.lower().strip()
        if value not in {"online", "offline"}:
            raise ValueError("status must be online or offline")
        return value


class ProbeResponse(BaseModel):
    device_id: int
    name: str
    status: str
    reachable: bool


class SummaryResponse(BaseModel):
    total_devices: int
    online_devices: int
    offline_devices: int


class AlertResponse(BaseModel):
    id: int
    device_id: int
    message: str
    created_at: datetime

    model_config = {"from_attributes": True}
