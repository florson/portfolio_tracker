from __future__ import annotations

from dataclasses import asdict

from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlalchemy.orm import Session
from fastapi.templating import Jinja2Templates

from app.core.config import get_settings
from app.db.session import get_db
from app.forms.cash_flows import CashFlowFormInput, build_cash_flow_form_input, validate_cash_flow_form
from app.forms.trades import TradeFormInput, build_trade_form_input, validate_trade_form
from app.models import AssetType, CashFlowType, TradeOperation
from app.services.ledger import (
    delete_cash_flow,
    delete_trade,
    get_cash_flow,
    get_trade,
    list_cash_flows,
    list_trades,
    save_cash_flow,
    save_trade,
)
from app.services.portfolio import InvalidSellError

router = APIRouter()
templates = Jinja2Templates(directory="app/templates")
settings = get_settings()


@router.get("/", response_class=HTMLResponse)
def dashboard(request: Request) -> HTMLResponse:
    context = {
        "request": request,
        "app_name": settings.app_name,
        "base_currency": settings.base_currency,
        "kpis": [
            {"label": "Portfolio Value", "value": "--"},
            {"label": "Cash Balance", "value": "--"},
            {"label": "Realized P/L", "value": "--"},
            {"label": "Unrealized P/L", "value": "--"},
        ],
        "positions": [],
        "transactions": [],
    }
    return templates.TemplateResponse(request, "dashboard.html", context)


@router.get("/trades", response_class=HTMLResponse)
def trade_list(request: Request, db: Session = Depends(get_db)) -> HTMLResponse:
    return _render_trade_list(
        request=request,
        trades=list_trades(db),
        form=TradeFormInput(),
        errors={},
        editing_trade=None,
    )


@router.get("/trades/new", response_class=HTMLResponse)
def trade_new(request: Request, db: Session = Depends(get_db)) -> HTMLResponse:
    return _render_trade_form(
        request=request,
        trades=list_trades(db),
        form=TradeFormInput(),
        errors={},
        editing_trade=None,
        page_title="New Trade",
    )


@router.post("/trades")
async def trade_create(request: Request, db: Session = Depends(get_db)):
    form_data = {key: value for key, value in (await request.form()).items()}
    form, payload, errors = validate_trade_form(form_data)
    if errors:
        return _render_trade_form(
            request=request,
            trades=list_trades(db),
            form=form,
            errors=errors,
            editing_trade=None,
            page_title="New Trade",
            status_code=422,
        )

    try:
        save_trade(db, payload)
    except InvalidSellError as exc:
        errors["non_field"] = str(exc)
        return _render_trade_form(
            request=request,
            trades=list_trades(db),
            form=form,
            errors=errors,
            editing_trade=None,
            page_title="New Trade",
            status_code=422,
        )

    return RedirectResponse(url="/trades", status_code=303)


@router.get("/trades/{trade_id}/edit", response_class=HTMLResponse)
def trade_edit(trade_id: int, request: Request, db: Session = Depends(get_db)) -> HTMLResponse:
    trade = get_trade(db, trade_id)
    if trade is None:
        raise HTTPException(status_code=404)
    form = build_trade_form_input(
        {
            "trade_date": trade.trade_date.isoformat(),
            "symbol": trade.instrument.symbol,
            "instrument_name": trade.instrument.name or "",
            "asset_type": trade.instrument.asset_type.value,
            "operation": trade.operation.value,
            "quantity": str(trade.quantity),
            "unit_price": str(trade.unit_price),
            "fee": str(trade.fee),
            "trade_currency": trade.trade_currency,
            "note": trade.note or "",
        }
    )
    return _render_trade_form(
        request=request,
        trades=list_trades(db),
        form=form,
        errors={},
        editing_trade=trade,
        page_title="Edit Trade",
    )


@router.post("/trades/{trade_id}")
async def trade_update(trade_id: int, request: Request, db: Session = Depends(get_db)):
    trade = get_trade(db, trade_id)
    if trade is None:
        raise HTTPException(status_code=404)

    form_data = {key: value for key, value in (await request.form()).items()}
    form, payload, errors = validate_trade_form(form_data)
    if errors:
        return _render_trade_form(
            request=request,
            trades=list_trades(db),
            form=form,
            errors=errors,
            editing_trade=trade,
            page_title="Edit Trade",
            status_code=422,
        )

    try:
        save_trade(db, payload, trade=trade)
    except InvalidSellError as exc:
        errors["non_field"] = str(exc)
        return _render_trade_form(
            request=request,
            trades=list_trades(db),
            form=form,
            errors=errors,
            editing_trade=trade,
            page_title="Edit Trade",
            status_code=422,
        )

    return RedirectResponse(url="/trades", status_code=303)


@router.post("/trades/{trade_id}/delete")
def trade_remove(trade_id: int, request: Request, db: Session = Depends(get_db)):
    trade = get_trade(db, trade_id)
    if trade is None:
        raise HTTPException(status_code=404)
    try:
        delete_trade(db, trade)
    except InvalidSellError as exc:
        return _render_trade_list(
            request=request,
            trades=list_trades(db),
            form=TradeFormInput(),
            errors={"non_field": str(exc)},
            editing_trade=None,
            status_code=409,
        )
    return RedirectResponse(url="/trades", status_code=303)


@router.get("/cash-flows", response_class=HTMLResponse)
def cash_flow_list(request: Request, db: Session = Depends(get_db)) -> HTMLResponse:
    return _render_cash_flow_list(
        request=request,
        cash_flows=list_cash_flows(db),
        form=CashFlowFormInput(),
        errors={},
        editing_cash_flow=None,
    )


@router.get("/cash-flows/new", response_class=HTMLResponse)
def cash_flow_new(request: Request, db: Session = Depends(get_db)) -> HTMLResponse:
    return _render_cash_flow_form(
        request=request,
        cash_flows=list_cash_flows(db),
        form=CashFlowFormInput(),
        errors={},
        editing_cash_flow=None,
        page_title="New Cash Flow",
    )


@router.post("/cash-flows")
async def cash_flow_create(request: Request, db: Session = Depends(get_db)):
    form_data = {key: value for key, value in (await request.form()).items()}
    form, payload, errors = validate_cash_flow_form(form_data)
    if errors:
        return _render_cash_flow_form(
            request=request,
            cash_flows=list_cash_flows(db),
            form=form,
            errors=errors,
            editing_cash_flow=None,
            page_title="New Cash Flow",
            status_code=422,
        )

    save_cash_flow(db, payload)
    return RedirectResponse(url="/cash-flows", status_code=303)


@router.get("/cash-flows/{cash_flow_id}/edit", response_class=HTMLResponse)
def cash_flow_edit(
    cash_flow_id: int, request: Request, db: Session = Depends(get_db)
) -> HTMLResponse:
    cash_flow = get_cash_flow(db, cash_flow_id)
    if cash_flow is None:
        raise HTTPException(status_code=404)
    form = build_cash_flow_form_input(
        {
            "flow_date": cash_flow.flow_date.isoformat(),
            "flow_type": cash_flow.flow_type.value,
            "amount": str(cash_flow.amount),
            "currency": cash_flow.currency,
            "note": cash_flow.note or "",
        }
    )
    return _render_cash_flow_form(
        request=request,
        cash_flows=list_cash_flows(db),
        form=form,
        errors={},
        editing_cash_flow=cash_flow,
        page_title="Edit Cash Flow",
    )


@router.post("/cash-flows/{cash_flow_id}")
async def cash_flow_update(
    cash_flow_id: int, request: Request, db: Session = Depends(get_db)
):
    cash_flow = get_cash_flow(db, cash_flow_id)
    if cash_flow is None:
        raise HTTPException(status_code=404)

    form_data = {key: value for key, value in (await request.form()).items()}
    form, payload, errors = validate_cash_flow_form(form_data)
    if errors:
        return _render_cash_flow_form(
            request=request,
            cash_flows=list_cash_flows(db),
            form=form,
            errors=errors,
            editing_cash_flow=cash_flow,
            page_title="Edit Cash Flow",
            status_code=422,
        )

    save_cash_flow(db, payload, cash_flow=cash_flow)
    return RedirectResponse(url="/cash-flows", status_code=303)


@router.post("/cash-flows/{cash_flow_id}/delete")
def cash_flow_remove(cash_flow_id: int, db: Session = Depends(get_db)):
    cash_flow = get_cash_flow(db, cash_flow_id)
    if cash_flow is None:
        raise HTTPException(status_code=404)
    delete_cash_flow(db, cash_flow)
    return RedirectResponse(url="/cash-flows", status_code=303)


def _render_trade_list(
    request: Request,
    trades: list,
    form: TradeFormInput,
    errors: dict[str, str],
    editing_trade,
    status_code: int = 200,
) -> HTMLResponse:
    context = {
        "request": request,
        "app_name": settings.app_name,
        "base_currency": settings.base_currency,
        "page_title": "Trades",
        "trade_operations": [operation.value for operation in TradeOperation],
        "asset_types": [asset_type.value for asset_type in AssetType],
        "form": asdict(form),
        "errors": errors,
        "editing_trade": editing_trade,
        "trades": trades,
    }
    return templates.TemplateResponse(
        request, "trades/list.html", context, status_code=status_code
    )


def _render_trade_form(
    request: Request,
    trades: list,
    form: TradeFormInput,
    errors: dict[str, str],
    editing_trade,
    page_title: str,
    status_code: int = 200,
) -> HTMLResponse:
    context = {
        "request": request,
        "app_name": settings.app_name,
        "base_currency": settings.base_currency,
        "page_title": page_title,
        "trade_operations": [operation.value for operation in TradeOperation],
        "asset_types": [asset_type.value for asset_type in AssetType],
        "form": asdict(form),
        "errors": errors,
        "editing_trade": editing_trade,
        "trades": trades,
    }
    return templates.TemplateResponse(
        request, "trades/form.html", context, status_code=status_code
    )


def _render_cash_flow_list(
    request: Request,
    cash_flows: list,
    form: CashFlowFormInput,
    errors: dict[str, str],
    editing_cash_flow,
    status_code: int = 200,
) -> HTMLResponse:
    context = {
        "request": request,
        "app_name": settings.app_name,
        "base_currency": settings.base_currency,
        "page_title": "Cash Flows",
        "cash_flow_types": [flow_type.value for flow_type in CashFlowType],
        "form": asdict(form),
        "errors": errors,
        "editing_cash_flow": editing_cash_flow,
        "cash_flows": cash_flows,
    }
    return templates.TemplateResponse(
        request, "cash_flows/list.html", context, status_code=status_code
    )


def _render_cash_flow_form(
    request: Request,
    cash_flows: list,
    form: CashFlowFormInput,
    errors: dict[str, str],
    editing_cash_flow,
    page_title: str,
    status_code: int = 200,
) -> HTMLResponse:
    context = {
        "request": request,
        "app_name": settings.app_name,
        "base_currency": settings.base_currency,
        "page_title": page_title,
        "cash_flow_types": [flow_type.value for flow_type in CashFlowType],
        "form": asdict(form),
        "errors": errors,
        "editing_cash_flow": editing_cash_flow,
        "cash_flows": cash_flows,
    }
    return templates.TemplateResponse(
        request, "cash_flows/form.html", context, status_code=status_code
    )
