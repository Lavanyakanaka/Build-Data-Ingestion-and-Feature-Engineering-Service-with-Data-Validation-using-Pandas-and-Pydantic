from typing import List

import pandas as pd

from src.schemas import ProcessedDataItem, RawDataItem


def transform_data(raw_data: List[RawDataItem]) -> List[ProcessedDataItem]:
    if not raw_data:
        return []

    df = pd.DataFrame([item.model_dump() for item in raw_data])

    # 1) Normalize text fields and remove rows with empty critical identifiers.
    df["invoice_no"] = df["invoice_no"].astype(str).str.strip()
    df["stock_code"] = df["stock_code"].astype(str).str.strip().str.upper()
    df["country"] = df["country"].astype(str).str.strip()
    df = df[(df["invoice_no"] != "") & (df["stock_code"] != "")]

    # 2) Parse dates and remove rows where date parsing fails.
    df["invoice_datetime"] = pd.to_datetime(df["invoice_date"], errors="coerce", utc=False)
    df = df[df["invoice_datetime"].notna()]

    # 3) Enforce positive quantity/price for core metrics and create return flag.
    df["is_return"] = df["invoice_no"].str.startswith("C")
    df["quantity"] = pd.to_numeric(df["quantity"], errors="coerce")
    df["price"] = pd.to_numeric(df["price"], errors="coerce")
    df = df[(df["quantity"] > 0) & (df["price"] > 0)]

    # 4) Create standardized identifiers and monetary feature.
    df["invoice_id"] = df["invoice_no"].str.upper().str.replace(r"[^A-Z0-9]", "", regex=True)
    df["product_id"] = df["stock_code"].str.upper().str.replace(r"[^A-Z0-9]", "", regex=True)
    df["unit_price"] = df["price"].round(2)
    df["total_price"] = (df["quantity"] * df["unit_price"]).round(2)

    # 5) Convert customer id to nullable string and derive temporal/count features.
    customer_series = pd.to_numeric(df["customer_id"], errors="coerce")
    df["customer_id"] = customer_series.map(
        lambda value: str(int(value)) if pd.notna(value) else None
    )
    df["invoice_weekday"] = df["invoice_datetime"].dt.day_name()
    df["invoice_hour"] = df["invoice_datetime"].dt.hour
    df["customer_invoice_count"] = (
        df.groupby("customer_id")["invoice_id"].transform("count").fillna(1).astype(int)
    )
    df["product_purchase_count"] = df.groupby("product_id")["product_id"].transform("count").astype(int)

    processed_records = df[
        [
            "invoice_id",
            "product_id",
            "quantity",
            "unit_price",
            "total_price",
            "invoice_datetime",
            "customer_id",
            "country",
            "is_return",
            "invoice_weekday",
            "invoice_hour",
            "customer_invoice_count",
            "product_purchase_count",
        ]
    ].to_dict(orient="records")

    return [ProcessedDataItem(**record) for record in processed_records]
