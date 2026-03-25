from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date
from decimal import Decimal

from app.models import TradeOperation


@dataclass(slots=True)
class AccountingTrade:
    trade_id: int | None
    symbol: str
    trade_date: date
    operation: TradeOperation
    quantity: Decimal
    unit_price: Decimal
    fee: Decimal
    currency: str


@dataclass(slots=True)
class Lot:
    quantity: Decimal
    unit_cost: Decimal


@dataclass(slots=True)
class PositionSummary:
    symbol: str
    quantity: Decimal
    total_cost_basis: Decimal
    average_cost: Decimal
    currency: str


@dataclass(slots=True)
class RealizedSale:
    trade_id: int | None
    symbol: str
    quantity: Decimal
    proceeds: Decimal
    cost_basis: Decimal
    realized_pl: Decimal
    currency: str


@dataclass(slots=True)
class PortfolioState:
    positions: dict[str, PositionSummary] = field(default_factory=dict)
    realized_sales: list[RealizedSale] = field(default_factory=list)


class InvalidSellError(ValueError):
    def __init__(self, symbol: str, requested_quantity: Decimal, available_quantity: Decimal) -> None:
        self.symbol = symbol
        self.requested_quantity = requested_quantity
        self.available_quantity = available_quantity
        message = (
            f"Sell quantity exceeds holdings for {symbol}. "
            f"Requested {requested_quantity}, available {available_quantity}."
        )
        super().__init__(message)


def build_portfolio_state(trades: list[AccountingTrade]) -> PortfolioState:
    state = PortfolioState()
    lots_by_symbol: dict[str, list[Lot]] = {}

    for trade in sorted(trades, key=_trade_sort_key):
        symbol_lots = lots_by_symbol.setdefault(trade.symbol, [])

        if trade.operation == TradeOperation.BUY:
            total_cost = (trade.quantity * trade.unit_price) + trade.fee
            symbol_lots.append(Lot(quantity=trade.quantity, unit_cost=total_cost / trade.quantity))
            continue

        available_quantity = sum(lot.quantity for lot in symbol_lots)
        if available_quantity < trade.quantity:
            raise InvalidSellError(
                symbol=trade.symbol,
                requested_quantity=trade.quantity,
                available_quantity=available_quantity,
            )

        remaining_to_sell = trade.quantity
        matched_cost_basis = Decimal("0")

        while remaining_to_sell > 0:
            current_lot = symbol_lots[0]
            matched_quantity = min(current_lot.quantity, remaining_to_sell)
            matched_cost_basis += matched_quantity * current_lot.unit_cost
            current_lot.quantity -= matched_quantity
            remaining_to_sell -= matched_quantity

            if current_lot.quantity == 0:
                symbol_lots.pop(0)

        net_proceeds = (trade.quantity * trade.unit_price) - trade.fee
        state.realized_sales.append(
            RealizedSale(
                trade_id=trade.trade_id,
                symbol=trade.symbol,
                quantity=trade.quantity,
                proceeds=net_proceeds,
                cost_basis=matched_cost_basis,
                realized_pl=net_proceeds - matched_cost_basis,
                currency=trade.currency,
            )
        )

    state.positions = {
        symbol: _build_position_summary(symbol, lots, _position_currency(trades, symbol))
        for symbol, lots in lots_by_symbol.items()
        if lots
    }
    return state


def _build_position_summary(symbol: str, lots: list[Lot], currency: str) -> PositionSummary:
    quantity = sum(lot.quantity for lot in lots)
    total_cost_basis = sum(lot.quantity * lot.unit_cost for lot in lots)
    average_cost = total_cost_basis / quantity if quantity else Decimal("0")
    return PositionSummary(
        symbol=symbol,
        quantity=quantity,
        total_cost_basis=total_cost_basis,
        average_cost=average_cost,
        currency=currency,
    )


def _position_currency(trades: list[AccountingTrade], symbol: str) -> str:
    for trade in reversed(sorted(trades, key=_trade_sort_key)):
        if trade.symbol == symbol:
            return trade.currency
    return ""


def _trade_sort_key(trade: AccountingTrade) -> tuple[date, int, int]:
    is_unsaved = 1 if trade.trade_id is None else 0
    trade_id = trade.trade_id or 0
    return (trade.trade_date, is_unsaved, trade_id)
