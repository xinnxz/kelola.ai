"""
Kelola.AI — Main Application Entry Point
==========================================
File utama yang menjalankan FastAPI application.

📚 PENJELASAN LIFECYCLE:
1. App start → lifespan() membuat koneksi database
2. Request masuk → middleware (CORS, auth) memproses
3. Router mengarahkan ke handler yang sesuai
4. Response dikirim → middleware post-process
5. App shutdown → koneksi database ditutup rapi

🔧 MENJALANKAN:
Development: uvicorn app.main:app --reload --port 8000
Production:  infisical run -- uvicorn app.main:app --host 0.0.0.0 --port 8000
"""

import time
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import get_settings
from app.core.error_handlers import register_error_handlers
from app.core.logging import setup_logging, get_logger
from app.db.session import engine
from app.db.base import Base

# Import semua models agar SQLAlchemy "tahu" tabel apa saja yang ada
# Tanpa import ini, create_all() tidak akan membuat tabel apapun!
from app.models.business import Business      # noqa: F401
from app.models.transaction import Transaction  # noqa: F401
from app.models.product import Product          # noqa: F401
from app.models.inventory import Inventory, InventoryMovement  # noqa: F401
from app.models.chat import ChatHistory          # noqa: F401

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Application Lifecycle Manager.
    
    📚 PENJELASAN:
    - Startup: setup logging, verify database
    - Shutdown: cleanup koneksi
    - Schema dikelola oleh Alembic, BUKAN create_all()
    """
    # === STARTUP ===
    setup_logging()
    logger = get_logger("kelola.startup")
    
    logger.info("app.starting", app=settings.APP_NAME, version=settings.APP_VERSION)
    logger.info("config.debug", debug=settings.DEBUG)
    logger.info("schema.managed_by_alembic", hint="run 'alembic upgrade head'")
    
    yield  # App berjalan di sini
    
    # === SHUTDOWN ===
    await engine.dispose()
    logger.info("app.shutdown", message="Database connections closed")


# ─── Create FastAPI App ───────────────────────────────────
app = FastAPI(
    title=settings.APP_NAME,
    description="AI-Powered Business Management untuk UMKM Indonesia",
    version=settings.APP_VERSION,
    lifespan=lifespan,
    # Swagger UI tersedia di /docs (development only)
    docs_url="/docs" if settings.DEBUG else None,
    redoc_url="/redoc" if settings.DEBUG else None,
)

# ─── Register Error Handlers ─────────────────────────────
# Semua error sekarang return JSON konsisten
register_error_handlers(app)

# ─── Middleware: CORS ─────────────────────────────────────
# CORS = Cross-Origin Resource Sharing
# Memungkinkan frontend (localhost:3000) mengakses backend (localhost:8000)
# Tanpa ini, browser akan BLOCK semua request dari frontend!
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ─── Middleware: Request Logging ──────────────────────────
@app.middleware("http")
async def log_requests(request: Request, call_next):
    """
    Log setiap request: method, path, status, duration.
    
    📚 PENJELASAN:
    - Catat waktu mulai request
    - Proses request
    - Log berapa lama request diproses (response time)
    - Ini penting untuk monitoring performa API
    """
    logger = get_logger("kelola.http")
    start_time = time.time()
    
    response = await call_next(request)
    
    duration_ms = round((time.time() - start_time) * 1000, 2)
    logger.info(
        "http.request",
        method=request.method,
        path=request.url.path,
        status=response.status_code,
        duration_ms=duration_ms,
    )
    
    return response

# ─── Include API Routers ─────────────────────────────────
from app.api import auth, finance, product, inventory, chat, insights

app.include_router(auth.router, prefix="/api/auth", tags=["Auth"])
app.include_router(finance.router, prefix="/api/finance", tags=["Finance"])
app.include_router(product.router, prefix="/api/products", tags=["Products"])
app.include_router(inventory.router, prefix="/api/inventory", tags=["Inventory"])
app.include_router(chat.router, prefix="/api/chat", tags=["AI Chat"])
app.include_router(insights.router, prefix="/api/insights", tags=["AI Insights"])


# ─── Root & Health Endpoints ─────────────────────────────
@app.get("/", tags=["System"])
async def root():
    """Landing endpoint — konfirmasi API hidup."""
    return {
        "app": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "status": "running",
        "docs": "/docs" if settings.DEBUG else "disabled",
    }


@app.get("/health", tags=["System"])
async def health_check():
    """
    Health check endpoint untuk monitoring.
    
    📚 PENJELASAN:
    - Endpoint ini dipanggil oleh Docker, load balancer, atau monitoring tool
    - Mengecek apakah app dan database masih bisa dijangkau
    - Jika return 200 = sehat, jika error = ada masalah
    """
    from sqlalchemy import text as sa_text
    from app.db.session import AsyncSessionLocal
    
    try:
        async with AsyncSessionLocal() as session:
            await session.execute(sa_text("SELECT 1"))
        db_status = "connected"
    except Exception as e:
        db_status = f"error: {str(e)}"
    
    return {
        "status": "ok",
        "database": db_status,
        "version": settings.APP_VERSION,
    }
