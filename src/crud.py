from datetime import datetime
from typing import Generator, List, Optional

from sqlalchemy import Boolean, DateTime, Float, Integer, String, create_engine, select
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column, sessionmaker

from src.config import get_settings
from src.schemas import ProcessedDataItem, RawDataItem


class Base(DeclarativeBase):
    pass


settings = get_settings()
engine = create_engine(
    settings.database_url,
    connect_args={"check_same_thread": False} if settings.database_url.startswith("sqlite") else {},
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


class RawTransaction(Base):
    __tablename__ = "raw_transactions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    invoice_no: Mapped[str] = mapped_column(String, nullable=False)
    stock_code: Mapped[str] = mapped_column(String, nullable=False)
    description: Mapped[Optional[str]] = mapped_column(String, nullable=True)
    quantity: Mapped[int] = mapped_column(Integer, nullable=False)
    invoice_date: Mapped[str] = mapped_column(String, nullable=False)
    price: Mapped[float] = mapped_column(Float, nullable=False)
    customer_id: Mapped[Optional[str]] = mapped_column(String, nullable=True)
    country: Mapped[str] = mapped_column(String, nullable=False)


class ProcessedFeature(Base):
    __tablename__ = "processed_features"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    invoice_id: Mapped[str] = mapped_column(String, nullable=False, index=True)
    product_id: Mapped[str] = mapped_column(String, nullable=False, index=True)
    quantity: Mapped[int] = mapped_column(Integer, nullable=False)
    unit_price: Mapped[float] = mapped_column(Float, nullable=False)
    total_price: Mapped[float] = mapped_column(Float, nullable=False)
    invoice_datetime: Mapped[datetime] = mapped_column(DateTime, nullable=False, index=True)
    customer_id: Mapped[Optional[str]] = mapped_column(String, nullable=True, index=True)
    country: Mapped[str] = mapped_column(String, nullable=False)
    is_return: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    invoice_weekday: Mapped[str] = mapped_column(String, nullable=False)
    invoice_hour: Mapped[int] = mapped_column(Integer, nullable=False)
    customer_invoice_count: Mapped[int] = mapped_column(Integer, nullable=False)
    product_purchase_count: Mapped[int] = mapped_column(Integer, nullable=False)


def get_db() -> Generator[Session, None, None]:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def create_tables() -> None:
    Base.metadata.create_all(bind=engine)


def save_raw_items(db: Session, raw_items: List[RawDataItem]) -> int:
    rows = [
        RawTransaction(
            invoice_no=item.invoice_no,
            stock_code=item.stock_code,
            description=item.description,
            quantity=item.quantity,
            invoice_date=item.invoice_date,
            price=item.price,
            customer_id=str(int(item.customer_id)) if item.customer_id is not None else None,
            country=item.country,
        )
        for item in raw_items
    ]
    db.add_all(rows)
    db.flush()
    return len(rows)


def save_processed_items(db: Session, processed_items: List[ProcessedDataItem]) -> int:
    rows = [
        ProcessedFeature(
            invoice_id=item.invoice_id,
            product_id=item.product_id,
            quantity=item.quantity,
            unit_price=item.unit_price,
            total_price=item.total_price,
            invoice_datetime=item.invoice_datetime,
            customer_id=item.customer_id,
            country=item.country,
            is_return=item.is_return,
            invoice_weekday=item.invoice_weekday,
            invoice_hour=item.invoice_hour,
            customer_invoice_count=item.customer_invoice_count,
            product_purchase_count=item.product_purchase_count,
        )
        for item in processed_items
    ]
    db.add_all(rows)
    db.flush()
    return len(rows)


def get_processed_items(
    db: Session,
    limit: int,
    offset: int,
    customer_id: Optional[str] = None,
    product_id: Optional[str] = None,
) -> List[ProcessedFeature]:
    stmt = select(ProcessedFeature).offset(offset).limit(limit)

    if customer_id:
        stmt = stmt.where(ProcessedFeature.customer_id == customer_id)
    if product_id:
        stmt = stmt.where(ProcessedFeature.product_id == product_id)

    return list(db.scalars(stmt).all())
