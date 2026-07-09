from src.processing import transform_data
from src.schemas import RawDataItem


def test_transform_data_generates_required_features() -> None:
    payload = [
        RawDataItem(
            invoice_no="536365",
            stock_code="85123A",
            description="WHITE HANGING HEART T-LIGHT HOLDER",
            quantity=6,
            invoice_date="2010-12-01 08:26:00",
            price=2.55,
            customer_id=17850.0,
            country="United Kingdom",
        ),
        RawDataItem(
            invoice_no="C536366",
            stock_code="71053",
            description="WHITE METAL LANTERN",
            quantity=1,
            invoice_date="2010-12-01 09:00:00",
            price=3.39,
            customer_id=17850.0,
            country="United Kingdom",
        ),
    ]

    processed = transform_data(payload)

    assert len(processed) == 2

    first = processed[0]
    assert first.total_price == 15.30
    assert first.invoice_id == "536365"
    assert first.product_id == "85123A"
    assert first.customer_id == "17850"
    assert first.invoice_weekday == "Wednesday"
    assert first.customer_invoice_count == 2
    assert first.product_purchase_count == 1

    second = processed[1]
    assert second.is_return is True
    assert second.invoice_hour == 9
