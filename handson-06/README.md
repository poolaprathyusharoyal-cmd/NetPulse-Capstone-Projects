# NetPulse - React Device Management

A standalone beginner-friendly network device inventory built with FastAPI, SQLite, SQLAlchemy, Pydantic, React, and TypeScript.

## Business use case

IT administrators can register network devices and search/filter the inventory without editing or deleting existing devices.

## Technology stack

- Python 3.11+
- FastAPI and Uvicorn
- SQLite and SQLAlchemy 2.x
- Pydantic 2
- Pytest
- React 18 and TypeScript
- Vite
- Fetch API
- HTML and CSS

## Project structure

```text
Capstone-Projects/handson-06/
├── app/
├── frontend/src/
├── tests/
├── evidence/handson-06/
├── requirements.txt
└── README.md
```

## Linux/macOS setup

```bash
cd "Capstone-Projects/handson-06"
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

## PowerShell setup

```powershell
cd "Capstone-Projects/handson-06"
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

## SQLite database

The backend stores data in `netpulse.db` at the project root. Tables are created automatically. The database persists across backend restarts and is excluded by Git.

## Run the backend

Linux/macOS:

```bash
cd "Capstone-Projects/handson-06"
source .venv/bin/activate
python -m uvicorn app.main:app --reload --port 8000
```

PowerShell:

```powershell
cd "Capstone-Projects/handson-06"
.\.venv\Scripts\Activate.ps1
python -m uvicorn app.main:app --reload --port 8000
```

Swagger UI: `http://127.0.0.1:8000/docs`

Health check: `http://127.0.0.1:8000/health`

## Seed sample devices

```bash
python -m app.seed
```

The seed operation is idempotent and does not delete unrelated records.

## Run the React frontend

In a second terminal:

```bash
cd "Capstone-Projects/handson-06/frontend"
npm install
npm run dev
```

Open `http://127.0.0.1:5173`. Vite proxies `/devices` and `/health` to the backend at port 8000.

## Register a device

Use the **Add Device** button. Enter a device name, Router/Switch/Server type, valid IPv4 address, and online/offline status. Registration returns HTTP 201. A duplicate IP address returns HTTP 409.

## Search and filtering

- Search matches device names and IP addresses without case sensitivity.
- Status options are online and offline.
- Device type options are Router, Switch, and Server.
- Search and filters are combined in the FastAPI request.
- Clear Filters restores the complete inventory.
- Summary cards always reflect the full SQLite inventory.

## API endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/health` | Health check |
| POST | `/devices` | Register a device |
| GET | `/devices` | List/search/filter devices |
| GET | `/devices/{device_id}` | Retrieve one device |
| GET | `/devices/summary` | Return total, online, and offline counts |

Example list queries:

```text
GET /devices
GET /devices?search=Chennai
GET /devices?status=offline
GET /devices?device_type=router
GET /devices?status=online&device_type=router
GET /devices?search=Chennai&status=online&device_type=router
```

## Run tests

```bash
python -m pytest tests/ -q
```

Tests use a separate temporary SQLite database and never modify the normal application database.

## Production build

```bash
cd "Capstone-Projects/handson-06/frontend"
npm run build
npm run preview
```

The build output is created in `frontend/dist`.

## Expected behavior

An empty inventory is supported. Registration immediately refreshes the table and summary. Invalid fields return clear validation feedback, duplicate IP addresses return HTTP 409, and failed API requests show an error state.
