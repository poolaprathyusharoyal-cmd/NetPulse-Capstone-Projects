# CommerceHub - Hands-on 02

CommerceHub is a small FastAPI order API demonstrating a layered architecture. It stores orders in memory, so saved data lasts only while the application process is running.

## Project structure

```text
.
├── app/
│   ├── __init__.py   Makes app an importable Python package.
│   ├── main.py       Creates the FastAPI app and defines its three HTTP routes.
│   ├── models.py     Defines and validates order request and response data.
│   ├── repository.py Stores orders in memory and assigns sequential IDs.
│   └── service.py    Applies order business rules and calculates totals.
├── tests/
│   └── test_service.py  Tests order calculation and repository behavior.
├── evidence/
│   └── handson-02/   Screenshots for the hands-on verification.
├── requirements.txt  Lists FastAPI, Uvicorn, and pytest dependencies.
└── README.md         Documents setup, API use, and architecture.
```

## Technologies

- Python 3.10 or later
- FastAPI for request validation and HTTP routes
- Pydantic for data models
- Uvicorn as the ASGI server

## Install and run

Run these commands from the `handson-02/` directory:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

Run the service tests:

```bash
python -m pytest
```

Start the application from the same directory:

```bash
python -m uvicorn app.main:app --reload
```

Swagger UI is available at [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs).

## API endpoints

| Method | Path | Successful status | Purpose |
| --- | --- | --- | --- |
| GET | `/health` | 200 | Returns `{"status":"ok"}`. |
| POST | `/orders` | 201 | Validates and saves a new order. |
| GET | `/orders` | 200 | Returns all orders saved in this process. |

An invalid request, such as an item with `quantity` equal to zero, returns HTTP 422.

### Sample request

```json
{
  "customer_name": "Anu",
  "items": [
    {"name": "Notebook", "quantity": 2, "unit_price": 50},
    {"name": "Pen", "quantity": 1, "unit_price": 20}
  ]
}
```

Expected response from a fresh server:

```json
{
  "order_id": 1,
  "customer_name": "Anu",
  "items": [
    {"name": "Notebook", "quantity": 2, "unit_price": 50.0},
    {"name": "Pen", "quantity": 1, "unit_price": 20.0}
  ],
  "total": 120.0
}
```

## Layered request flow

Swagger UI sends the HTTP request to a route in `app/main.py`. The route passes the validated Pydantic request to `app/service.py`, which applies the business rule and calculates `quantity × unit_price`, rounded to two decimal places. The service asks `app/repository.py` to save the resulting order; the repository stores it in memory and assigns its next ID. FastAPI serializes the returned response model as JSON.

## Testing

Run the app, then use Swagger UI to execute each endpoint. Check that the health request returns 200, the sample create request returns 201 with ID 1 and total 120.0, listing returns that order with 200, another valid order gets the next ID, and a request with quantity 0 returns 422. Restarting the process clears the in-memory orders.

## Evidence screenshots

Save genuine Hands-on 02 verification screenshots in `evidence/handson-02/`.