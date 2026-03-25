from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from decimal import Decimal, InvalidOperation

from app.models import CashFlowType


@dataclass(slots=True)
class CashFlowFormInput:
    flow_date: str = ""
    flow_type: str = CashFlowType.DEPOSIT.value
    amount: str = ""
    currency: str = ""
    note: str = ""


@dataclass(slots=True)
class CashFlowPayload:
    flow_date: date
    flow_type: CashFlowType
    amount: Decimal
    currency: str
    note: str | None


def build_cash_flow_form_input(data: dict[str, str]) -> CashFlowFormInput:
    return CashFlowFormInput(
        flow_date=data.get("flow_date", "").strip(),
        flow_type=data.get("flow_type", CashFlowType.DEPOSIT.value).strip().upper(),
        amount=data.get("amount", "").strip(),
        currency=data.get("currency", "").strip().upper(),
        note=data.get("note", "").strip(),
    )


def validate_cash_flow_form(
    data: dict[str, str],
) -> tuple[CashFlowFormInput, CashFlowPayload | None, dict[str, str]]:
    form = build_cash_flow_form_input(data)
    errors: dict[str, str] = {}

    if not form.flow_date:
        errors["flow_date"] = "Date is required."
        flow_date = None
    else:
        try:
            flow_date = date.fromisoformat(form.flow_date)
        except ValueError:
            flow_date = None
            errors["flow_date"] = "Enter a valid date."

    try:
        flow_type = CashFlowType(form.flow_type)
    except ValueError:
        flow_type = None
        errors["flow_type"] = "Select deposit or withdrawal."

    if not form.amount:
        amount = None
        errors["amount"] = "Amount is required."
    else:
        try:
            amount = Decimal(form.amount)
        except InvalidOperation:
            amount = None
            errors["amount"] = "Enter a valid number."
        else:
            if amount <= 0:
                amount = None
                errors["amount"] = "Amount must be positive."

    if not form.currency:
        errors["currency"] = "Currency is required."
    elif len(form.currency) != 3:
        errors["currency"] = "Currency must be a 3-letter code."

    if errors:
        return form, None, errors

    payload = CashFlowPayload(
        flow_date=flow_date,
        flow_type=flow_type,
        amount=amount,
        currency=form.currency,
        note=form.note or None,
    )
    return form, payload, {}

