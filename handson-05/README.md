# NetPulse Advanced FastAPI and React Dashboard

NetPulse is an independent hands-on project for managing network devices. The backend uses FastAPI, SQLAlchemy, SQLite, Pydantic, and pytest. The React dashboard uses TypeScript and Vite.

## Project structure

```text
handson-05/
├── app/
├── scripts/
├── tests/
├── frontend/
├── evidence/handson-05/
├── netpulse.db
├── requirements.txt
└── README.md
```

## Python setup and backend

```bash
cd Capstone-Projects/handson-05
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m pytest -q
python -m uvicorn app.main:app --reload
```

PowerShell:

```powershell
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m pytest -q
python -m uvicorn app.main:app --reload
```

Open Swagger UI at `http://127.0.0.1:8000/docs`.

## API endpoints

- `GET /health`
- `POST /devices`
- `GET /devices`
- `GET /devices/{device_id}`
- `PATCH /devices/{device_id}/status`
- `GET /devices/summary`
- `GET /devices/{device_id}/probe`
- `GET /alerts`

`POST /devices` accepts `name`, `device_type`, `ip_address`, and optional `status`. The API generates integer device IDs.

## Filters and pagination

```text
GET /devices?status=offline
GET /devices?device_type=router
GET /devices?search=Cisco
GET /devices?limit=5&offset=5
```

Filters can be combined. Results are sorted by database device ID. `limit` must be from 1 to 100. `offset` must be zero or greater. An offset without a limit uses `DEFAULT_PAGE_SIZE=20`. Without limit or offset, all matching devices are returned.

## Seed data

Create the original demonstration device through Swagger or the POST endpoint, then run:

```bash
python scripts/seed_devices.py
python scripts/seed_devices.py
```

The script identifies existing devices by name or IP address. Missing records are inserted and existing records are skipped, so it can run repeatedly without overwriting or duplicating data.

## SQLite persistence

SQLAlchemy stores records in `netpulse.db` at the project root. The database is created automatically and remains after FastAPI restarts. pytest uses a separate temporary in-memory SQLite database.

## React dashboard

```bash
cd frontend
npm install
npm run build
npm run dev
```

Vite proxies `/devices`, `/health`, and `/alerts` to `http://127.0.0.1:8000`, avoiding browser CORS issues. The dashboard fetches `GET /devices` on load and calculates total, online, and offline counts from the returned records. Refreshing the browser fetches current database-backed data again.

Open the exact URL printed by Vite, usually `http://localhost:5173/`.

## Testing and production build

```bash
python -m pytest -q
cd frontend
npm run build
```
