from datetime import datetime
import logging

from app.db.queries import get_all_views, get_table_count

# Configurar logging
logger = logging.getLogger(__name__)

# Cache en memoria
_last_counts = {}
_current_metrics = []
_last_error = None


def refresh_metrics(schema: str = "public"):
    """
    Consulta Redshift, calcula métricas y actualiza el cache.
    Esta función será llamada por el scheduler cada X segundos.
    """
    global _current_metrics, _last_counts, _last_error

    try:
        views = get_all_views(schema)
        metrics = []

        for v in views:
            count = get_table_count(schema, v)
            last = _last_counts.get(v)
            new_records = count - last if last is not None else 0

            _last_counts[v] = count

            metrics.append(
                {
                    "view": v,
                    "count": count,
                    "new_records": new_records,
                    "timestamp": datetime.utcnow().isoformat(),
                }
            )

        _current_metrics = metrics
        _last_error = None
        logger.info(f"✅ Metrics refreshed successfully: {len(metrics)} views")
        return _current_metrics
        
    except Exception as e:
        _last_error = str(e)
        logger.error(f"❌ Error refreshing metrics: {e}")
        # Si hay un error, mantener los datos anteriores (si existen)
        return _current_metrics


def get_metrics(schema: str = "public"):
    """
    Devuelve las métricas actuales desde el cache.
    Si aún no hay datos, hace un refresh inicial.
    """
    if not _current_metrics:
        return refresh_metrics(schema)
    return _current_metrics


def get_last_error():
    """
    Devuelve el último error capturado (si existe).
    """
    return _last_error
