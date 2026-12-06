# NetPulse

NetPulse is an independent FastAPI network device management application using persistent SQLite storage and SQLAlchemy 2.x.

## Business Scenario

A network operations team registers routers and switches, checks device status and summary information, changes status, and receives one alert when a device changes from online to offline. Probe checks are simulated and never alter the stored status.

## Technologies

- Python 3.11+
- FastAPI
- Uvicorn
- SQLAlchemy 2.x
- SQLite
- Pydantic
- pytest

## Installation

```bash
cd handson-03
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

## Run the Application

From the `handson-03` project root:

```bash
python -m uvicorn app.main:app --reload
```

Open Swagger UI at http://127.0.0.1:8000/docs.

## API Endpoints

| Method | Path | Description |
|---|---|---|
| POST | `/devices` | Register a device; returns 201 |
| GET | `/devices` | List devices |
| GET | `/devices/{device_id}` | Retrieve one device |
| PATCH | `/devices/{device_id}/status` | Update status |
| GET | `/alerts` | List alerts |
| GET | `/health` | Health check |
| GET | `/devices/summary` | Return totals, status counts, and device types |
| GET | `/devices/{device_id}/probe` | Run a simulated probe without changing data |

## SQLite and SQLAlchemy Architecture

`netpulse.db` is created in the project root. Device and alert tables are declarative SQLAlchemy models. `DeviceService` owns business rules, while `SQLAlchemyDeviceRepository` owns database operations. API routes perform no database commits and repository methods do not commit.

The FastAPI request dependency yields one function-scoped SQLAlchemy session. The dependency commits once after a successful route and rolls back both device updates and alert inserts if an exception occurs.

## CRUD Demonstration

Run:

```bash
python -m examples.sqlite_crud_demo
```

The demo uses `examples/netpulse_crud_demo.db`, prints create/read/update/delete steps, uses `session.delete()`, and removes the temporary database afterward. It does not touch production or lab records.

## Tests

```bash
python -m pytest -q
```

Tests use temporary SQLite database files and never modify `netpulse.db`. Coverage includes API operations, duplicate and missing devices, alerts, summary, probe behavior, persistence across sessions, and atomic rollback.

## ASGI versus WSGI

ASGI is the asynchronous server interface used by FastAPI and Uvicorn. ASGI applications can handle async request lifecycles, streaming, WebSockets, and concurrent coroutines.

WSGI is primarily a synchronous Python web interface used by older frameworks such as traditional Django and Flask deployments. A WSGI server invokes a synchronous application call; it is less suited to native async request handling.

ASGI supports asynchronous endpoints because Uvicorn executes application coroutines concurrently and advances them while awaiting I/O. Synchronous database calls should not block the async event loop; their blocking work should be delegated to an appropriate thread-based database driver or worker pattern. This project uses SQLAlchemy synchronous sessions in request dependencies because it is a compact learning implementation; FastAPI runs synchronous route functions in a worker thread and database work remains separate from async route coroutines.

## Persistence Verification

Stop Uvicorn, restart it without deleting `netpulse.db`, then use Swagger to execute `GET /devices`, `GET /alerts`, and `GET /devices/summary`. Saved data should remain available.

## Evidence

Place screenshots in `evidence/handson-03/`:

- `01_swagger_api_documentation.png`
- `02_device_registration.png`
- `03_device_summary.png`
- `04_offline_alert.png`
- `05_alert_listing.png`
- `06_device_probe.png`
- `07_persistence_after_restart.png`
- `08_pytest_results.png`
- `09_git_commit.png`
