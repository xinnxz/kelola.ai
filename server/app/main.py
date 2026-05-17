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

from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import get_settings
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
    - `async with engine.begin()` = buat koneksi, mulai transaksi
    - `Base.metadata.create_all()` = buat tabel jika belum ada
    - `yield` = app berjalan (melayani request)
    - Setelah yield = cleanup (tutup koneksi)
    
    ⚠️ NOTE:
    - create_all() hanya untuk development/testing
    - Di production, gunakan Alembic migrations untuk kontrol versi schema
    - create_all() TIDAK akan mengubah tabel yang sudah ada (safe)
    """
    # === STARTUP ===
    print(f"🚀 Starting {settings.APP_NAME} v{settings.APP_VERSION}")
    print(f"📊 Debug mode: {settings.DEBUG}")
    
    # Buat semua tabel yang belum ada di database
    # (menggunakan sync connection karena async create_all masih experimental)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    
    print("✅ Database tables verified/created")
    
    yield  # App berjalan di sini
    
    # === SHUTDOWN ===
    await engine.dispose()
    print("👋 Database connections closed. Goodbye!")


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

# ─── Include API Routers ─────────────────────────────────
from app.api import auth, finance, inventory, chat

app.include_router(auth.router, prefix="/api/auth", tags=["Auth"])
app.include_router(finance.router, prefix="/api/finance", tags=["Finance"])
app.include_router(inventory.router, prefix="/api/inventory", tags=["Inventory"])
app.include_router(chat.router, prefix="/api/chat", tags=["AI Chat"])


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
