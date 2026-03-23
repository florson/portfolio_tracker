from __future__ import annotations

from datetime import datetime
from decimal import Decimal

from sqlalchemy import DateTime, ForeignKey, Numeric, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class PortfolioSnapshot(Base):
    __tablename__ = "portfolio_snapshots"

    id: Mapped[int] = mapped_column(primary_key=True)
    snapshot_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), index=True, nullable=False)
    base_currency: Mapped[str] = mapped_column(String(3), nullable=False)
    total_market_value: Mapped[Decimal] = mapped_column(Numeric(18, 6), nullable=False)
    total_cash: Mapped[Decimal] = mapped_column(Numeric(18, 6), nullable=False)
    total_equity: Mapped[Decimal] = mapped_column(Numeric(18, 6), nullable=False)
    realized_pl: Mapped[Decimal] = mapped_column(Numeric(18, 6), nullable=False)
    unrealized_pl: Mapped[Decimal] = mapped_column(Numeric(18, 6), nullable=False)

    positions = relationship("SnapshotPosition", back_populates="snapshot")


class SnapshotPosition(Base):
    __tablename__ = "snapshot_positions"

    id: Mapped[int] = mapped_column(primary_key=True)
    snapshot_id: Mapped[int] = mapped_column(
        ForeignKey("portfolio_snapshots.id"), nullable=False
    )
    instrument_id: Mapped[int] = mapped_column(ForeignKey("instruments.id"), nullable=False)
    quantity: Mapped[Decimal] = mapped_column(Numeric(18, 6), nullable=False)
    market_value: Mapped[Decimal] = mapped_column(Numeric(18, 6), nullable=False)
    allocation_pct: Mapped[Decimal] = mapped_column(Numeric(10, 6), nullable=False)
    unrealized_pl: Mapped[Decimal] = mapped_column(Numeric(18, 6), nullable=False)

    snapshot = relationship("PortfolioSnapshot", back_populates="positions")
    instrument = relationship("Instrument", back_populates="snapshot_positions")

