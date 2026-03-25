from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from decimal import Decimal, InvalidOperation

from app.models import AssetType, TradeOperation


@dataclass(slots=True)
class TradeFormInput:
    trade_date: str = ""
    symbol: str = ""
    instrument_name: str = ""
    asset_type: str = AssetType.STOCK.value
    operation: str = TradeOperation.BUY.value
    quantity: str = ""
    unit_price: str = ""
    fee: str = "0"
    trade_currency: str = ""
    note: str = ""


@dataclass(slots=True)
class TradePayload:
    trade_date: date
    symbol: str
    instrument_name: str | None
    asset_type: AssetType
    operation: TradeOperation
    quantity: Decimal
    unit_price: Decimal
    fee: Decimal
    trade_currency: str
    note: str | None


def build_trade_form_input(data: dict[str, str]) -> TradeFormInput:
    return TradeFormInput(
        trade_date=data.get("trade_date", "").strip(),
        symbol=data.get("symbol", "").strip().upper(),
        instrument_name=data.get("instrument_name", "").strip(),
        asset_type=data.get("asset_type", AssetType.STOCK.value).strip().upper(),
        operation=data.get("operation", TradeOperation.BUY.value).strip().upper(),
        quantity=data.get("quantity", "").strip(),
        unit_price=data.get("unit_price", "").strip(),
        fee=data.get("fee", "0").strip() or "0",
        trade_currency=data.get("trade_currency", "").strip().upper(),
        note=data.get("note", "").strip(),
    )


def validate_trade_form(data: dict[str, str]) -> tuple[TradeFormInput, TradePayload | None, dict[str, str]]:
    form = build_trade_form_input(data)
    errors: dict[str, str] = {}

    trade_date = _parse_date(form.trade_date, "trade_date", errors)
    operation = _parse_enum(TradeOperation, form.operation, "operation", errors)
    asset_type = _parse_enum(AssetType, form.asset_type, "asset_type", errors)
    quantity = _parse_positive_decimal(form.quantity, "quantity", errors)
    unit_price = _parse_positive_decimal(form.unit_price, "unit_price", errors)
    fee = _parse_non_negative_decimal(form.fee, "fee", errors)

    if not form.symbol:
        errors["symbol"] = "Symbol is required."

    if not form.trade_currency:
        errors["trade_currency"] = "Currency is required."
    elif len(form.trade_currency) != 3:
        errors["trade_currency"] = "Currency must be a 3-letter code."

    if errors:
        return form, None, errors

    payload = TradePayload(
        trade_date=trade_date,
        symbol=form.symbol,
        instrument_name=form.instrument_name or None,
        asset_type=asset_type,
        operation=operation,
        quantity=quantity,
        unit_price=unit_price,
        fee=fee,
        trade_currency=form.trade_currency,
        note=form.note or None,
    )
    return form, payload, {}


def _parse_date(value: str, field: str, errors: dict[str, str]) -> date | None:
    if not value:
        errors[field] = "Trade date is required."
        return None
    try:
        return date.fromisoformat(value)
    except ValueError:
        errors[field] = "Enter a valid date."
        return None


def _parse_positive_decimal(value: str, field: str, errors: dict[str, str]) -> Decimal | None:
    decimal_value = _parse_decimal(value, field, errors)
    if decimal_value is None:
        return None
    if decimal_value <= 0:
        errors[field] = "Value must be positive."
        return None
    return decimal_value


def _parse_non_negative_decimal(value: str, field: str, errors: dict[str, str]) -> Decimal | None:
    decimal_value = _parse_decimal(value, field, errors)
    if decimal_value is None:
        return None
    if decimal_value < 0:
        errors[field] = "Value cannot be negative."
        return None
    return decimal_value


def _parse_decimal(value: str, field: str, errors: dict[str, str]) -> Decimal | None:
    if not value:
        errors[field] = "This field is required."
        return None
    try:
        return Decimal(value)
    except InvalidOperation:
        errors[field] = "Enter a valid number."
        return None


def _parse_enum(enum_cls: type[AssetType] | type[TradeOperation], value: str, field: str, errors: dict[str, str]):
    try:
        return enum_cls(value)
    except ValueError:
        errors[field] = "Select a valid option."
        return None

