from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from app.forms.cash_flows import CashFlowPayload
from app.forms.trades import TradePayload
from app.models import CashFlow, Instrument, Trade
from app.services.portfolio import AccountingTrade, InvalidSellError, build_portfolio_state


def list_trades(db: Session) -> list[Trade]:
    statement = (
        select(Trade)
        .options(joinedload(Trade.instrument))
        .order_by(Trade.trade_date.desc(), Trade.id.desc())
    )
    return list(db.scalars(statement))


def get_trade(db: Session, trade_id: int) -> Trade | None:
    statement = (
        select(Trade)
        .options(joinedload(Trade.instrument))
        .where(Trade.id == trade_id)
    )
    return db.scalar(statement)


def save_trade(db: Session, payload: TradePayload, trade: Trade | None = None) -> Trade:
    _validate_trade_change(db, payload, existing_trade=trade)

    instrument = db.scalar(select(Instrument).where(Instrument.symbol == payload.symbol))
    if instrument is None:
        instrument = Instrument(
            symbol=payload.symbol,
            name=payload.instrument_name,
            asset_type=payload.asset_type,
            default_currency=payload.trade_currency,
        )
        db.add(instrument)
        db.flush()
    else:
        if payload.instrument_name:
            instrument.name = payload.instrument_name
        instrument.asset_type = payload.asset_type

    if trade is None:
        trade = Trade(instrument_id=instrument.id)
        db.add(trade)

    trade.instrument_id = instrument.id
    trade.trade_date = payload.trade_date
    trade.operation = payload.operation
    trade.quantity = payload.quantity
    trade.unit_price = payload.unit_price
    trade.fee = payload.fee
    trade.trade_currency = payload.trade_currency
    trade.note = payload.note

    db.commit()
    db.refresh(trade)
    return trade


def delete_trade(db: Session, trade: Trade) -> None:
    _validate_trade_deletion(db, trade)
    db.delete(trade)
    db.commit()


def list_cash_flows(db: Session) -> list[CashFlow]:
    statement = select(CashFlow).order_by(CashFlow.flow_date.desc(), CashFlow.id.desc())
    return list(db.scalars(statement))


def get_cash_flow(db: Session, cash_flow_id: int) -> CashFlow | None:
    return db.get(CashFlow, cash_flow_id)


def save_cash_flow(
    db: Session, payload: CashFlowPayload, cash_flow: CashFlow | None = None
) -> CashFlow:
    if cash_flow is None:
        cash_flow = CashFlow()
        db.add(cash_flow)

    cash_flow.flow_date = payload.flow_date
    cash_flow.flow_type = payload.flow_type
    cash_flow.amount = payload.amount
    cash_flow.currency = payload.currency
    cash_flow.note = payload.note

    db.commit()
    db.refresh(cash_flow)
    return cash_flow


def delete_cash_flow(db: Session, cash_flow: CashFlow) -> None:
    db.delete(cash_flow)
    db.commit()


def get_portfolio_state(db: Session):
    statement = (
        select(Trade)
        .options(joinedload(Trade.instrument))
        .order_by(Trade.trade_date.asc(), Trade.id.asc())
    )
    trades = list(db.scalars(statement))
    accounting_trades = [_to_accounting_trade(trade) for trade in trades]
    return build_portfolio_state(accounting_trades)


def _validate_trade_change(db: Session, payload: TradePayload, existing_trade: Trade | None) -> None:
    affected_symbols = {payload.symbol}
    existing_trade_id = None

    if existing_trade is not None:
        existing_trade_id = existing_trade.id
        affected_symbols.add(existing_trade.instrument.symbol)

    for symbol in affected_symbols:
        trades = _list_symbol_trades(db, symbol, exclude_trade_id=existing_trade_id)
        accounting_trades = [_to_accounting_trade(trade) for trade in trades]

        if payload.symbol == symbol:
            accounting_trades.append(
                AccountingTrade(
                    trade_id=existing_trade_id,
                    symbol=payload.symbol,
                    trade_date=payload.trade_date,
                    operation=payload.operation,
                    quantity=payload.quantity,
                    unit_price=payload.unit_price,
                    fee=payload.fee,
                    currency=payload.trade_currency,
                )
            )

        build_portfolio_state(accounting_trades)


def _validate_trade_deletion(db: Session, trade: Trade) -> None:
    trades = _list_symbol_trades(db, trade.instrument.symbol, exclude_trade_id=trade.id)
    accounting_trades = [_to_accounting_trade(item) for item in trades]
    build_portfolio_state(accounting_trades)


def _list_symbol_trades(
    db: Session, symbol: str, exclude_trade_id: int | None = None
) -> list[Trade]:
    statement = (
        select(Trade)
        .join(Trade.instrument)
        .options(joinedload(Trade.instrument))
        .where(Instrument.symbol == symbol)
        .order_by(Trade.trade_date.asc(), Trade.id.asc())
    )
    if exclude_trade_id is not None:
        statement = statement.where(Trade.id != exclude_trade_id)
    return list(db.scalars(statement))


def _to_accounting_trade(trade: Trade) -> AccountingTrade:
    return AccountingTrade(
        trade_id=trade.id,
        symbol=trade.instrument.symbol,
        trade_date=trade.trade_date,
        operation=trade.operation,
        quantity=trade.quantity,
        unit_price=trade.unit_price,
        fee=trade.fee,
        currency=trade.trade_currency,
    )
