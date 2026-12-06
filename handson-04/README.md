# NetPulse

NetPulse is a standalone FastAPI network-device management API with SQLite persistence, structured JSON logging, request tracing, and offline alert tracking.

## Project structure

```text
handson-04/
├── app/
│   ├── __init__.py
│   ├── database.py
│   ├── logging_config.py
│   ├── main.py
│   ├── middleware.py
│   ├── models.py
│   ├── repository.py
│   ├── schemas.py
│   └── service.py
├── tests/
│   ├── conftest.py
│   ├── test_api.py
│   └── test_logging.py
├── evidence/handson-04/
├── requirements.txt
└── README.md
```

## Setup

Python 3.11 or newer is required.

```bash
cd "Capstone-Projects/handson-04"
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

On Windows PowerShell, activate with `.venv\Scripts\Activate.ps1`.

## Run the server

```bash
python -m uvicorn app.main:app --reload
```

Open Swagger UI at <http://127.0.0.1:8000/docs>. The health endpoint is <http://127.0.0.1:8000/health>.

## API endpoints

| Method | Path | Description |
|---|---|---|
| GET | `/health` | Application health |
| POST | `/devices` | Register a device; returns 201 |
| GET | `/devices` | List devices |
| GET | `/devices/summary` | Return total, online, and offline counts |
| GET | `/devices/{device_id}` | Retrieve a device |
| PATCH | `/devices/{device_id}/status` | Change a device status |
| GET | `/devices/{device_id}/probe` | Simulate reachability without changing status |
| GET | `/alerts` | List persisted offline alerts |

Duplicate IDs return 409. Unknown IDs return 404. Invalid Pydantic input returns 422. There is intentionally no public delete endpoint.

## SQLite persistence

The application uses `sqlite:///./netpulse.db`. Tables are created automatically at startup. Device and alert records remain in the database after server restarts and must not be deleted or reset during tests or demonstrations.

## Structured logs

Application events are emitted as one JSON object per line through structlog and standard Python logging. Common fields include:

```json
{"event":"request_completed","level":"info","timestamp":"2026-12-05T12:00:00Z","request_id":"lab-trace-401","method":"PATCH","path":"/devices/{device_id}/status","status_code":200,"duration_ms":2.1}
```

Events include `device_registration_requested`, `device_registered`, `device_status_changed`, `offline_alert_created`, `device_not_found`, `duplicate_device`, `request_completed`, and `request_failed`.

- INFO: normal application workflow.
- WARNING: device not found, duplicate registration, or an offline alert.
- ERROR: unexpected exceptions, with exception type and stack trace rather than raw secrets or payload data.

## Request IDs

For every request, middleware accepts a supplied `X-Request-ID` only when it is 1-64 ASCII letters, digits, underscores, or hyphens. Missing or invalid IDs are replaced with `uuid.uuid4().hex`. The same ID is returned in `X-Request-ID` and is automatically attached to structured events by context variables.

Example:

```bash
curl -i -X PATCH "http://127.0.0.1:8000/devices/RTR-401/status" \
  -H "Content-Type: application/json" \
  -H "X-Request-ID: lab-trace-401" \
  -d '{"status":"offline"}'
```

A `request_id` identifies one HTTP request and appears in multiple events. A `device_id` identifies a network device and is not a trace ID.

## Redaction

The structlog processor masks values for case-insensitive field names `password`, `token`, `api_key`, `authorization`, and `secret`, replacing them with `***`. It preserves fields such as `device_id`.

Redaction is only a safety net. Developers must still avoid logging request bodies, personal data, nested sensitive structures, real credentials, and raw exception strings that may contain secrets.

## Tests

```bash
python -m pytest -q
```

TestClient tests use a temporary SQLite file. The test fixture overrides the exact `get_session` dependency and clears dependency overrides afterward. Tests never reset or use the real `netpulse.db`.

## Offline alerts

An alert is created only when status changes from `online` to `offline`. Repeated `offline` updates do not create another alert. The probe endpoint reports a simulated result without changing the stored status.

## Synchronous SQLAlchemy and ASGI

This application uses synchronous SQLAlchemy sessions from FastAPI dependencies. FastAPI executes sync dependency and database work in a thread pool, keeping the event loop available while adding thread-handoff overhead. SQLite is suitable for this small standalone project; for high write concurrency or production workloads, a different database and tuned connection strategy would be appropriate.
