from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from app.db.base import Base
from app.forms.trades import TradePayload
from app.models import AssetType, Instrument, Trade, TradeOperation
from app.services.ledger import save_trade
from app.services.portfolio import AccountingTrade, InvalidSellError, build_portfolio_state


def test_fifo_cost_basis_and_realized_pl_with_fees() -> None:
    trades = [
        AccountingTrade(
            trade_id=1,
            symbol="AAPL",
            trade_date=date(2024, 1, 10),
            operation=TradeOperation.BUY,
            quantity=Decimal("10"),
            unit_price=Decimal("100"),
            fee=Decimal("10"),
            currency="USD",
        ),
        AccountingTrade(
            trade_id=2,
            symbol="AAPL",
            trade_date=date(2024, 2, 1),
            operation=TradeOperation.BUY,
            quantity=Decimal("5"),
            unit_price=Decimal("120"),
            fee=Decimal("5"),
            currency="USD",
        ),
        AccountingTrade(
            trade_id=3,
            symbol="AAPL",
            trade_date=date(2024, 3, 1),
            operation=TradeOperation.SELL,
            quantity=Decimal("12"),
            unit_price=Decimal("150"),
            fee=Decimal("6"),
            currency="USD",
        ),
    ]

    state = build_portfolio_state(trades)

    assert len(state.realized_sales) == 1
    realized_sale = state.realized_sales[0]
    assert realized_sale.proceeds == Decimal("1794")
    assert realized_sale.cost_basis == Decimal("1252")
    assert realized_sale.realized_pl == Decimal("542")

    position = state.positions["AAPL"]
    assert position.quantity == Decimal("3")
    assert position.total_cost_basis == Decimal("363")
    assert position.average_cost == Decimal("121")


def test_invalid_sell_raises_when_quantity_exceeds_holdings() -> None:
    trades = [
        AccountingTrade(
            trade_id=1,
            symbol="AAPL",
            trade_date=date(2024, 1, 10),
            operation=TradeOperation.BUY,
            quantity=Decimal("5"),
            unit_price=Decimal("100"),
            fee=Decimal("0"),
            currency="USD",
        ),
        AccountingTrade(
            trade_id=2,
            symbol="AAPL",
            trade_date=date(2024, 1, 11),
            operation=TradeOperation.SELL,
            quantity=Decimal("6"),
            unit_price=Decimal("110"),
            fee=Decimal("0"),
            currency="USD",
        ),
    ]

    with pytest.raises(InvalidSellError, match="Sell quantity exceeds holdings for AAPL"):
        build_portfolio_state(trades)


def test_save_trade_blocks_sell_beyond_available_quantity() -> None:
    session = _make_session()
    instrument = Instrument(
        symbol="AAPL",
        name="Apple Inc.",
        asset_type=AssetType.STOCK,
        default_currency="USD",
    )
    session.add(instrument)
    session.flush()
    session.add(
        Trade(
            instrument_id=instrument.id,
            trade_date=date(2024, 1, 10),
            operation=TradeOperation.BUY,
            quantity=Decimal("5"),
            unit_price=Decimal("100"),
            fee=Decimal("0"),
            trade_currency="USD",
        )
    )
    session.commit()

    payload = TradePayload(
        trade_date=date(2024, 1, 11),
        symbol="AAPL",
        instrument_name="Apple Inc.",
        asset_type=AssetType.STOCK,
        operation=TradeOperation.SELL,
        quantity=Decimal("6"),
        unit_price=Decimal("110"),
        fee=Decimal("0"),
        trade_currency="USD",
        note=None,
    )

    with pytest.raises(InvalidSellError, match="Sell quantity exceeds holdings for AAPL"):
        save_trade(session, payload)


def _make_session() -> Session:
    engine = create_engine(
        "sqlite:///:memory:",
        future=True,
        connect_args={"check_same_thread": False},
    )
    Base.metadata.create_all(engine)
    session_factory = sessionmaker(bind=engine, autoflush=False, autocommit=False, future=True)
    return session_factory()
