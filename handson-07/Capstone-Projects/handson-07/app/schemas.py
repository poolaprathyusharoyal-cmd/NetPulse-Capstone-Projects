from datetime import datetime
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field, IPvAnyAddress

DeviceType = Literal["Router", "Switch", "Server"]
DeviceStatus = Literal["online", "offline"]
Severity = Literal["low", "medium", "high", "critical"]


class DeviceCreate(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    device_type: DeviceType
    ip_address: str
    status: DeviceStatus


class DeviceRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    device_type: str
    ip_address: str
    status: str
    created_at: datetime


class AlertCreate(BaseModel):
    device_id: int
    message: str = Field(min_length=1, max_length=500)
    severity: Severity


class AlertRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    device_id: int
    device_name: str
    message: str
    severity: str
    created_at: datetime
    is_demo: bool


class DeviceSummary(BaseModel):
    total: int
    online: int
    offline: int


class DeviceDistribution(BaseModel):
    device_type: str
    online: int
    offline: int
    total: int


class AlertsPerDevice(BaseModel):
    device_id: int
    device_name: str
    device_type: str
    status: str
    alert_count: int


class RepeatedAlertDevice(BaseModel):
    device_id: int
    device_name: str
    alert_count: int
    latest_alert: datetime | None


class LatestAlert(BaseModel):
    alert_id: int
    device_id: int
    device_name: str
    message: str
    severity: str
    created_at: datetime
    is_demo: bool


class OfflineCriticalAlert(BaseModel):
    device_id: int
    device_name: str
    alert_id: int
    message: str
    created_at: datetime


class AnalyticsResponse(BaseModel):
    device_totals: DeviceSummary
    device_distribution: list[DeviceDistribution]
    total_alerts: int
    alerts_per_device: list[AlertsPerDevice]
    repeated_alert_devices: list[RepeatedAlertDevice]
    latest_alerts: list[LatestAlert]
    offline_devices_with_critical_alerts: list[OfflineCriticalAlert]
    high_or_critical_alert_count: int
