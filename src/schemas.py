from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class RawDataItem(BaseModel):
    invoice_no: str
    stock_code: str
    description: Optional[str] = None
    quantity: int = Field(..., gt=0)
    invoice_date: str
    price: float = Field(..., gt=0.0)
    customer_id: Optional[float] = None
    country: str


class ProcessedDataItem(BaseModel):
    invoice_id: str
    product_id: str
    quantity: int = Field(..., gt=0)
    unit_price: float = Field(..., gt=0.0)
    total_price: float = Field(..., gt=0.0)
    invoice_datetime: datetime
    customer_id: Optional[str] = None
    country: str
    is_return: bool = Field(False)
    invoice_weekday: str
    invoice_hour: int = Field(..., ge=0, le=23)
    customer_invoice_count: int = Field(..., ge=1)
    product_purchase_count: int = Field(..., ge=1)


class IngestResponse(BaseModel):
    message: str
    raw_records_saved: int
    processed_records_saved: int
