from typing import Generator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.pool import StaticPool
from sqlalchemy.orm import Session, sessionmaker

from src import crud
from src.main import app


@pytest.fixture()
def db_session() -> Generator[Session, None, None]:
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    crud.Base.metadata.create_all(bind=engine)

    session = TestingSessionLocal()
    try:
        yield session
    finally:
        session.close()
        crud.Base.metadata.drop_all(bind=engine)


@pytest.fixture()
def client(db_session: Session) -> Generator[TestClient, None, None]:
    def override_get_db() -> Generator[Session, None, None]:
        try:
            yield db_session
        finally:
            pass

    app.dependency_overrides[crud.get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


def test_ingest_and_get_processed_data(client: TestClient) -> None:
    payload = [
        {
            "invoice_no": "536365",
            "stock_code": "85123A",
            "description": "WHITE HANGING HEART T-LIGHT HOLDER",
            "quantity": 6,
            "invoice_date": "2010-12-01 08:26:00",
            "price": 2.55,
            "customer_id": 17850.0,
            "country": "United Kingdom",
        }
    ]

    ingest_response = client.post("/data/ingest", json=payload)
    assert ingest_response.status_code == 202
    assert ingest_response.json()["raw_records_saved"] == 1
    assert ingest_response.json()["processed_records_saved"] == 1

    fetch_response = client.get("/data/processed", params={"limit": 10, "offset": 0})
    assert fetch_response.status_code == 200
    rows = fetch_response.json()
    assert len(rows) == 1
    assert rows[0]["invoice_id"] == "536365"


def test_ingest_validation_error_returns_400(client: TestClient) -> None:
    invalid_payload = [
        {
            "invoice_no": "536365",
            "stock_code": "85123A",
            "description": "bad row",
            "quantity": 0,
            "invoice_date": "2010-12-01 08:26:00",
            "price": 2.55,
            "customer_id": 17850.0,
            "country": "United Kingdom",
        }
    ]

    response = client.post("/data/ingest", json=invalid_payload)
    assert response.status_code == 400


def test_get_processed_404_when_empty(client: TestClient) -> None:
    response = client.get("/data/processed", params={"limit": 10, "offset": 0})
    assert response.status_code == 404
