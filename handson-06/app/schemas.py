import ipaddress

from pydantic import BaseModel, ConfigDict, field_validator


class DeviceCreate(BaseModel):
    name: str
    device_type: str
    ip_address: str
    status: str

    @field_validator("name")
    @classmethod
    def validate_name(cls, value: str) -> str:
        value = value.strip()
        if len(value) < 2:
            raise ValueError("Device name must contain at least 2 characters")
        return value

    @field_validator("device_type")
    @classmethod
    def validate_device_type(cls, value: str) -> str:
        value = value.strip().lower()
        allowed = {"router": "Router", "switch": "Switch", "server": "Server"}
        if value not in allowed:
            raise ValueError("Device type must be Router, Switch, or Server")
        return allowed[value]

    @field_validator("ip_address")
    @classmethod
    def validate_ip(cls, value: str) -> str:
        value = value.strip()
        try:
            address = ipaddress.ip_address(value)
        except ValueError as exc:
            raise ValueError("IP address must be valid IPv4") from exc
        if address.version != 4:
            raise ValueError("IP address must be valid IPv4")
        return str(address)

    @field_validator("status")
    @classmethod
    def validate_status(cls, value: str) -> str:
        value = value.strip().lower()
        if value not in {"online", "offline"}:
            raise ValueError("Status must be online or offline")
        return value


class DeviceResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    device_type: str
    ip_address: str
    status: str


class DeviceSummary(BaseModel):
    total: int
    online: int
    offline: int
