from __future__ import annotations

from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates

from app.core.config import get_settings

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
    return templates.TemplateResponse("dashboard.html", context)

