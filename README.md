# Data Ingestion and Feature Engineering Service

A production-style backend service that ingests retail transaction records, validates incoming payloads with Pydantic, performs data cleaning and feature engineering with Pandas, and persists both raw and processed data into separate relational tables using SQLAlchemy.

The implementation uses FastAPI for API delivery, SQLite by default for local development, PostgreSQL in Docker Compose for the containerized stack, and Pytest for automated testing.

## Tech Stack

- Python 3.11
- FastAPI
- Pydantic v2
- Pandas
- SQLAlchemy 2.0
- SQLite (default, configurable via `DATABASE_URL`)
- PostgreSQL (used by `docker-compose.yml`)
- Docker / Docker Compose
- Pytest

## Project Structure

```text
.
├── src/
│   ├── __init__.py
│   ├── api.py
│   ├── config.py
│   ├── crud.py
│   ├── main.py
│   ├── processing.py
│   └── schemas.py
├── tests/
│   ├── test_api.py
│   ├── test_processing.py
│   └── test_schemas.py
├── data/
│   └── online_retail_II.csv
├── .env.example
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
└── README.md
```

## Environment Variables

See `.env.example`.

- `DATABASE_URL`: SQLAlchemy DB URL. Default is `sqlite:///./data/app.db`
- `API_TITLE`: FastAPI title

## Setup and Installation

### Option A: Local (without Docker)

1. Create and activate a virtual environment.
2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Run the API:

```bash
uvicorn src.main:app --reload --host 0.0.0.0 --port 8000
```

4. Open API docs:

- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

### Option B: Docker Compose (recommended)

1. Build and run:

```bash
docker-compose up --build
```

2. Service endpoints:

- API: `http://localhost:8000`
- Health check: `http://localhost:8000/health`
- Docs: `http://localhost:8000/docs`

The Compose stack includes both the application container and a PostgreSQL database service. The app connects using:

`postgresql+psycopg2://retail_user:retail_password@db:5432/retail_ingestion`

3. Run tests inside container:

```bash
docker-compose exec app pytest tests/
```

## API Documentation

### 1) POST `/data/ingest`

Ingests a JSON array of raw transaction rows, validates with `RawDataItem`, transforms to engineered features, validates with `ProcessedDataItem`, and persists both raw and processed rows.

- Success: `202 Accepted`
- Validation error: `400 Bad Request`
- Internal failure: `500 Internal Server Error`

Request example:

```json
[
  {
    "invoice_no": "536365",
    "stock_code": "85123A",
    "description": "WHITE HANGING HEART T-LIGHT HOLDER",
    "quantity": 6,
    "invoice_date": "2010-12-01 08:26:00",
    "price": 2.55,
    "customer_id": 17850.0,
    "country": "United Kingdom"
  }
]
```

Response example:

```json
{
  "message": "Data ingestion and processing completed.",
  "raw_records_saved": 1,
  "processed_records_saved": 1
}
```

### 2) GET `/data/processed`

Returns processed data with pagination and optional filters.

Query params:

- `limit` (optional, default `100`, min `1`, max `5000`)
- `offset` (optional, default `0`)
- `customer_id` (optional)
- `product_id` (optional)

Responses:

- `200 OK` with list of `ProcessedDataItem`
- `404 Not Found` when no records match

Example:

```bash
curl "http://localhost:8000/data/processed?limit=10&offset=0&customer_id=17850"
```

## Pydantic Schemas

### RawDataItem

Used for strict input validation at the API boundary.

- `quantity > 0`
- `price > 0`
- required transactional identifiers and metadata

### ProcessedDataItem

Used to validate transformed output before persistence.

Core fields:

- `invoice_id`, `product_id`, `quantity`, `unit_price`, `total_price`, `invoice_datetime`, `customer_id`, `country`, `is_return`

Additional engineered features:

- `invoice_weekday`
- `invoice_hour`
- `customer_invoice_count`
- `product_purchase_count`

## Data Transformation and Feature Engineering

The transformation pipeline (`src/processing.py`) is vectorized and idempotent for repeated payload processing. Implemented operations include:

1. Text normalization and critical identifier sanitization.
2. Datetime parsing with invalid-row filtering.
3. Return identification from cancellation invoice prefix (`C...`).
4. Numeric normalization for quantity and price.
5. Standardized identifiers (`invoice_id`, `product_id`) using regex cleanup.
6. Monetary feature creation (`unit_price`, `total_price`).
7. Nullable customer ID normalization from float to string.
8. Temporal features (`invoice_weekday`, `invoice_hour`).
9. Aggregate behavioral features (`customer_invoice_count`, `product_purchase_count`).

## Database Design

Two separate tables are maintained:

- `raw_transactions`: stores validated incoming rows.
- `processed_features`: stores validated engineered rows.

This preserves lineage from input to transformed output and supports auditability.

## Testing

Run all tests:

```bash
pytest -q
```

Coverage in this submission:

- Schema validation tests (`tests/test_schemas.py`)
- Transformation logic tests (`tests/test_processing.py`)
- API integration tests (`tests/test_api.py`)

## Design Choices, Trade-offs, and Challenges

- FastAPI was selected for robust typing and Pydantic integration.
- SQLite is used by default for simplicity and portability; `DATABASE_URL` allows migration to PostgreSQL.
- Synchronous ingestion is intentionally used to keep architecture simple and readable; this could be extended to background jobs for high-throughput use cases.
- Strict output validation catches transformation regressions before persistence.
- The sample dataset in `data/online_retail_II.csv` is a compact subset for local testing. Replace it with the full UCI dataset for production-scale benchmarking.

## Using the UCI Online Retail II Dataset

- Source: UCI Machine Learning Repository, Online Retail II Data Set.
- Place your full `online_retail_II.csv` file under `data/`.
- The included file is a small development subset to keep local setup lightweight.

## Error Handling

- Request validation failures are mapped to `400` with detailed field-level errors.
- Missing processed results return `404`.
- Database and unexpected failures return `500` with descriptive details.

## Submission Checklist

- Source code in `src/`
- Automated tests in `tests/`
- `requirements.txt`
- `Dockerfile`
- `docker-compose.yml` with health check
- `.env.example`
- Dataset file under `data/online_retail_II.csv`
- Comprehensive README with architecture, setup, API docs, and transformation details
