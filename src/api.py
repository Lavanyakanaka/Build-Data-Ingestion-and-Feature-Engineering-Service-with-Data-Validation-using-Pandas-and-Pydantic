from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from src import crud
from src.processing import transform_data
from src.schemas import IngestResponse, ProcessedDataItem, RawDataItem

router = APIRouter(prefix="/data", tags=["data"])


@router.post("/ingest", response_model=IngestResponse, status_code=202)
def ingest_data(payload: List[RawDataItem], db: Session = Depends(crud.get_db)) -> IngestResponse:
    if not payload:
        raise HTTPException(status_code=400, detail="Payload cannot be empty.")

    try:
        raw_saved = crud.save_raw_items(db, payload)
        processed_items = transform_data(payload)
        processed_saved = crud.save_processed_items(db, processed_items)
        db.commit()
        return IngestResponse(
            message="Data ingestion and processing completed.",
            raw_records_saved=raw_saved,
            processed_records_saved=processed_saved,
        )
    except SQLAlchemyError as exc:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Database error: {exc}") from exc
    except ValueError as exc:
        db.rollback()
        raise HTTPException(status_code=400, detail=f"Transformation error: {exc}") from exc
    except Exception as exc:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Unexpected error: {exc}") from exc


@router.get("/processed", response_model=List[ProcessedDataItem])
def get_processed_data(
    limit: int = Query(100, ge=1, le=5000),
    offset: int = Query(0, ge=0),
    customer_id: Optional[str] = None,
    product_id: Optional[str] = None,
    db: Session = Depends(crud.get_db),
) -> List[ProcessedDataItem]:
    rows = crud.get_processed_items(
        db=db,
        limit=limit,
        offset=offset,
        customer_id=customer_id,
        product_id=product_id,
    )

    if not rows:
        raise HTTPException(status_code=404, detail="No processed data found for the given filters.")

    return [
        ProcessedDataItem(
            invoice_id=row.invoice_id,
            product_id=row.product_id,
            quantity=row.quantity,
            unit_price=row.unit_price,
            total_price=row.total_price,
            invoice_datetime=row.invoice_datetime,
            customer_id=row.customer_id,
            country=row.country,
            is_return=row.is_return,
            invoice_weekday=row.invoice_weekday,
            invoice_hour=row.invoice_hour,
            customer_invoice_count=row.customer_invoice_count,
            product_purchase_count=row.product_purchase_count,
        )
        for row in rows
    ]
