import logging
import time
import uuid

from fastapi import Request

from .config import settings

log = logging.getLogger("shoplite.request")


def setup_logging() -> None:
    logging.basicConfig(level=settings.log_level,
                        format="%(asctime)s %(levelname)s %(name)s %(message)s")
    if settings.sentry_dsn:
        import sentry_sdk
        sentry_sdk.init(dsn=settings.sentry_dsn, traces_sample_rate=0.1, send_default_pii=False)
        logging.getLogger("shoplite").info("Sentry enabled")


async def request_logger(request: Request, call_next):
    """Log every request with an id, status and duration; return the id in X-Request-ID."""
    rid = request.headers.get("X-Request-ID") or uuid.uuid4().hex[:12]
    start = time.perf_counter()
    try:
        response = await call_next(request)
    except Exception:
        log.exception("rid=%s %s %s -> 500", rid, request.method, request.url.path)
        raise
    ms = (time.perf_counter() - start) * 1000
    log.info("rid=%s %s %s -> %s %.1fms", rid, request.method, request.url.path, response.status_code, ms)
    response.headers["X-Request-ID"] = rid
    return response
