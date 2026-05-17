"""
Kelola.AI — Database Session Management
=========================================
File ini mengelola koneksi ke PostgreSQL dan session management.

📚 PENJELASAN ARSITEKTUR:
- Engine = "mesin" yang membuat koneksi ke database
- SessionLocal = "pabrik" yang membuat session (satu session per request)
- get_db() = dependency injection untuk FastAPI endpoints

🔄 LIFECYCLE (Alur Hidup):
1. User hit API endpoint
2. FastAPI panggil get_db() → buat session baru
3. Endpoint pakai session untuk query database
4. Setelah response dikirim → session ditutup otomatis
5. Jika error → session di-rollback (batal semua perubahan)

⚡ ASYNC:
- Kita pakai async engine (asyncpg driver)
- Ini berarti server bisa handle banyak request bersamaan
- Satu request sedang tunggu database? Request lain tetap bisa diproses!
"""

from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from app.core.config import get_settings

settings = get_settings()

# ─── Engine: Koneksi ke PostgreSQL ─────────────────────────
# 
# 📚 PENJELASAN PARAMETER:
# - echo=DEBUG → print SQL queries ke console saat development (debug aid)
# - pool_size=20 → maksimal 20 koneksi aktif ke database
#   (cukup untuk MVP, naikkan saat user bertambah)
# - max_overflow=10 → boleh tambah 10 koneksi saat lonjakan traffic
# - pool_pre_ping=True → cek koneksi masih hidup sebelum dipakai
#   (mencegah error "connection closed" setelah database restart)
#
engine = create_async_engine(
    settings.DATABASE_URL,
    echo=settings.DEBUG,
    pool_size=20,
    max_overflow=10,
    pool_pre_ping=True,
)

# ─── Session Factory ──────────────────────────────────────
#
# 📚 PENJELASAN:
# - async_sessionmaker = pabrik yang membuat AsyncSession
# - expire_on_commit=False → data tetap bisa diakses setelah commit
#   (tanpa ini, akses attribute setelah commit akan trigger query baru)
#
AsyncSessionLocal = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
)


async def get_db() -> AsyncSession:
    """
    FastAPI Dependency: menyediakan database session per-request.
    
    📚 CARA PAKAI DI ENDPOINT:
    ```python
    @router.get("/items")
    async def get_items(db: AsyncSession = Depends(get_db)):
        result = await db.execute(select(Item))
        return result.scalars().all()
    ```
    
    🔄 ALUR:
    1. `async with` membuat session baru
    2. `yield` memberikan session ke endpoint
    3. Setelah endpoint selesai, session otomatis di-close
    4. Jika ada exception, perubahan di-rollback
    """
    async with AsyncSessionLocal() as session:
        try:
            yield session
        finally:
            await session.close()
