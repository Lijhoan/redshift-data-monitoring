import os
import logging

from apscheduler.schedulers.background import BackgroundScheduler
from fastapi import FastAPI

from app.services.metrics_service import refresh_metrics
from app.web.routes import router

# Configurar logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

app = FastAPI(title="Redshift Data Monitoring API")

app.include_router(router)

scheduler = BackgroundScheduler()


def start_scheduler():
    """
    Inicia el scheduler para refrescar métricas cada X segundos.
    """
    interval_seconds = int(os.getenv("METRICS_REFRESH_INTERVAL", "30"))
    schema = os.getenv("REDSHIFT_SCHEMA", "public")

    # Job que se ejecuta de forma periódica
    scheduler.add_job(
        lambda: refresh_metrics(schema=schema),
        "interval",
        seconds=interval_seconds,
        id="refresh_metrics_job",
        replace_existing=True,
    )

    scheduler.start()
    logger.info(f"⏰ Scheduler started: refreshing every {interval_seconds} seconds")


@app.on_event("startup")
def on_startup():
    schema = os.getenv("REDSHIFT_SCHEMA", "public")
    logger.info(f"🚀 Starting Data Monitoring Hub... (schema: {schema})")
    # Carga inicial de métricas
    logger.info("📊 Loading initial metrics...")
    result = refresh_metrics(schema=schema)
    logger.info(f"📈 Initial load result: {len(result)} metrics from schema '{schema}'")
    # Iniciar scheduler
    start_scheduler()


@app.on_event("shutdown")
def on_shutdown():
    logger.info("🛑 Shutting down scheduler...")
    scheduler.shutdown()


@app.get("/")
def root():
    return {"message": "Redshift Monitoring API Running"}
