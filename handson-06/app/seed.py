from .database import SessionLocal
from .models import Device


SAMPLE_DEVICES = [
    ("Chennai-Edge-Router", "Router", "192.168.80.10", "online"),
    ("Bangalore-Core-Router", "Router", "192.168.80.11", "online"),
    ("Branch-Router-02", "Router", "192.168.80.12", "offline"),
    ("Office-Switch-01", "Switch", "10.20.80.21", "online"),
    ("Lab-Switch-02", "Switch", "10.20.80.22", "offline"),
    ("App-Server-01", "Server", "172.16.80.31", "online"),
    ("Database-Server-02", "Server", "172.16.80.32", "offline"),
]


def seed():
    db = SessionLocal()
    try:
        for name, device_type, ip_address, status in SAMPLE_DEVICES:
            existing = db.query(Device).filter(Device.ip_address == ip_address).first()
            if not existing:
                db.add(Device(name=name, device_type=device_type,
                              ip_address=ip_address, status=status))
        db.commit()
    finally:
        db.close()


if __name__ == "__main__":
    seed()
