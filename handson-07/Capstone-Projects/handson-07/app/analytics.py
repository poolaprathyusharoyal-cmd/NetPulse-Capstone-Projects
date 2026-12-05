from sqlalchemy import and_, case, func, or_, select
from sqlalchemy.orm import Session
from app.models import Device, Alert


def get_device_analytics(db: Session):
    totals_row = db.execute(select(
        func.count(Device.id),
        func.sum(case((Device.status == "online", 1), else_=0)),
        func.sum(case((Device.status == "offline", 1), else_=0)),
    )).one()
    totals = {
        "total": totals_row[0] or 0,
        "online": totals_row[1] or 0,
        "offline": totals_row[2] or 0,
    }

    distribution_rows = db.execute(select(
        Device.device_type,
        func.sum(case((Device.status == "online", 1), else_=0)).label("online"),
        func.sum(case((Device.status == "offline", 1), else_=0)).label("offline"),
        func.count(Device.id).label("total"),
    ).group_by(Device.device_type).order_by(Device.device_type.asc())).all()

    distribution = []
    for row in distribution_rows:
        distribution.append({"device_type": row.device_type, "online": row.online or 0, "offline": row.offline or 0, "total": row.total or 0})
    for device_type in ("Router", "Switch", "Server"):
        if not any(item["device_type"] == device_type for item in distribution):
            distribution.append({"device_type": device_type, "online": 0, "offline": 0, "total": 0})
    distribution.sort(key=lambda item: ("Router", "Switch", "Server").index(item["device_type"]))

    total_alerts = db.scalar(select(func.count(Alert.id))) or 0

    alerts_per_rows = db.execute(select(
        Device.id,
        Device.name,
        Device.device_type,
        Device.status,
        func.count(Alert.id).label("alert_count"),
    ).select_from(Device).outerjoin(Alert, Alert.device_id == Device.id)
     .group_by(Device.id, Device.name, Device.device_type, Device.status)
     .order_by(Device.name.asc())).all()
    alerts_per_device = [
        {"device_id": row.id, "device_name": row.name, "device_type": row.device_type, "status": row.status, "alert_count": row.alert_count}
        for row in alerts_per_rows
    ]

    repeated_rows = db.execute(select(
        Device.id,
        Device.name,
        func.count(Alert.id).label("alert_count"),
        func.max(Alert.created_at).label("latest_alert"),
    ).join(Alert, Alert.device_id == Device.id)
     .group_by(Device.id, Device.name)
     .having(func.count(Alert.id) > 1)
     .order_by(func.count(Alert.id).desc(), Device.name.asc())).all()
    repeated = [
        {"device_id": row.id, "device_name": row.name, "alert_count": row.alert_count, "latest_alert": row.latest_alert}
        for row in repeated_rows
    ]

    latest_rows = db.execute(select(Alert, Device.name)
        .join(Device, Alert.device_id == Device.id)
        .order_by(Alert.created_at.desc(), Alert.id.desc()).limit(10)).all()
    latest_alerts = [
        {"alert_id": row.Alert.id, "device_id": row.Alert.device_id, "device_name": row.name,
         "message": row.Alert.message, "severity": row.Alert.severity,
         "created_at": row.Alert.created_at, "is_demo": row.Alert.is_demo}
        for row in latest_rows
    ]

    offline_critical_rows = db.execute(select(Device.id, Device.name, Alert.id, Alert.message, Alert.created_at)
        .join(Alert, and_(Alert.device_id == Device.id, Alert.severity == "critical"))
        .where(Device.status == "offline")
        .order_by(Alert.created_at.desc())).all()
    offline_critical = [
        {"device_id": row.id, "device_name": row.name, "alert_id": row[2], "message": row.message, "created_at": row.created_at}
        for row in offline_critical_rows
    ]

    high_or_critical = db.scalar(select(func.count(Alert.id)).where(or_(Alert.severity == "high", Alert.severity == "critical"))) or 0

    return {
        "device_totals": totals,
        "device_distribution": distribution,
        "total_alerts": total_alerts,
        "alerts_per_device": alerts_per_device,
        "repeated_alert_devices": repeated,
        "latest_alerts": latest_alerts,
        "offline_devices_with_critical_alerts": offline_critical,
        "high_or_critical_alert_count": high_or_critical,
    }
