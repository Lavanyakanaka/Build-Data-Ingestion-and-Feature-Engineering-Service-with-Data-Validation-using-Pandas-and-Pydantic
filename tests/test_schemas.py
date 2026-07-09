import pytest
from pydantic import ValidationError

from src.schemas import ProcessedDataItem, RawDataItem


def test_raw_data_item_validates_successfully() -> None:
    item = RawDataItem(
        invoice_no="536365",
        stock_code="85123A",
        description="WHITE HANGING HEART T-LIGHT HOLDER",
        quantity=6,
        invoice_date="2010-12-01 08:26:00",
        price=2.55,
        customer_id=17850.0,
        country="United Kingdom",
    )

    assert item.quantity == 6
    assert item.price == 2.55


def test_raw_data_item_rejects_invalid_quantity() -> None:
    with pytest.raises(ValidationError):
        RawDataItem(
            invoice_no="536365",
            stock_code="85123A",
            description="desc",
            quantity=0,
            invoice_date="2010-12-01 08:26:00",
            price=2.55,
            customer_id=17850.0,
            country="United Kingdom",
        )


def test_processed_data_item_rejects_invalid_hour() -> None:
    with pytest.raises(ValidationError):
        ProcessedDataItem(
            invoice_id="536365",
            product_id="85123A",
            quantity=6,
            unit_price=2.55,
            total_price=15.30,
            invoice_datetime="2010-12-01T08:26:00",
            customer_id="17850",
            country="United Kingdom",
            is_return=False,
            invoice_weekday="Wednesday",
            invoice_hour=25,
            customer_invoice_count=1,
            product_purchase_count=1,
        )
