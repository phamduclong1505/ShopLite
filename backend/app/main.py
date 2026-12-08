from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .config import settings
from .logging_setup import request_logger, setup_logging
from .routers import auth, orders, payments, products, reviews

# Database schema is managed by Alembic: run `alembic upgrade head` before starting.
setup_logging()

app = FastAPI(title="ShopLite API", version="1.1.0")
app.middleware("http")(request_logger)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
for r in (auth, products, reviews, orders, payments):
    app.include_router(r.router)


@app.get("/api/health")
def health():
    return {"status": "ok"}
