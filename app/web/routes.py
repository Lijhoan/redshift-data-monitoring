from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates

from app.services.metrics_service import get_metrics, get_last_error

router = APIRouter()

templates = Jinja2Templates(directory="app/web/templates")


import os

@router.get("/metrics")
def metrics():
    """Endpoint JSON (API)"""
    schema = os.getenv("REDSHIFT_SCHEMA", "public")
    return get_metrics(schema=schema)


@router.get("/dashboard", response_class=HTMLResponse)
def dashboard(request: Request):
    """Página principal del dashboard"""
    return templates.TemplateResponse("dashboard.html", {"request": request})


@router.get("/partials/metrics-table", response_class=HTMLResponse)
def metrics_table_partial(request: Request):
    """Parcial HTMX para la tabla de métricas"""
    schema = os.getenv("REDSHIFT_SCHEMA", "public")
    metrics = get_metrics(schema=schema)
    error = get_last_error()
    return templates.TemplateResponse(
        "partials/metrics_table.html",
        {"request": request, "metrics": metrics, "error": error},
    )


@router.get("/partials/stats-cards", response_class=HTMLResponse)
def stats_cards_partial(request: Request):
    """Parcial HTMX para las tarjetas de estadísticas"""
    schema = os.getenv("REDSHIFT_SCHEMA", "public")
    metrics = get_metrics(schema=schema)
    
    total_records = sum(m["count"] for m in metrics)
    total_new = sum(m["new_records"] for m in metrics)
    total_views = len(metrics)
    
    return templates.TemplateResponse(
        "partials/stats_cards.html",
        {
            "request": request,
            "total_records": total_records,
            "total_new": total_new,
            "total_views": total_views,
        },
    )
