"""
Kelola.AI — Reusable FastAPI Dependencies
===========================================

📚 PENJELASAN DEPENDENCY INJECTION:
FastAPI menggunakan "Dependency Injection" untuk menyediakan data ke endpoint.
Bayangkan dependency seperti "bahan baku" yang disiapkan sebelum endpoint dijalankan.

Contoh: endpoint butuh database session + user yang login + pagination params.
Tanpa DI, kita harus tulis kode boilerplate yang sama di SETIAP endpoint.
Dengan DI, cukup deklarasikan satu kali dan FastAPI yang handle sisanya.

🏗️ DEPENDENCY CHAIN (rantai ketergantungan):
```
get_db()                          → AsyncSession (koneksi database)
get_current_user()                → UserContext (siapa yang login)
require_business()                → UserContext (HARUS punya bisnis)
require_business_owner()          → UserContext (HARUS owner bisnis)
PaginationParams                  → page, limit, sort (query params)
```

📝 PENGGUNAAN DI ENDPOINT:
```python
@router.get("/transactions")
async def list_transactions(
    user: UserContext = Depends(require_business),  # ← Harus punya bisnis
    pagination: PaginationParams = Depends(),        # ← Auto-inject dari query string
    db: AsyncSession = Depends(get_db),             # ← Auto-inject session
):
    ...
```
"""

from fastapi import Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import get_current_user
from app.schemas.auth import UserContext
from app.db.session import get_db  # noqa: F401 — re-export agar import dari satu tempat


# ═══════════════════════════════════════════════════════════════
# AUTH DEPENDENCIES
# ═══════════════════════════════════════════════════════════════

async def require_business(
    user: UserContext = Depends(get_current_user),
) -> UserContext:
    """
    Dependency: User HARUS sudah mendaftarkan bisnis.
    
    📚 PENJELASAN:
    Setelah login, user belum tentu punya bisnis. Bisa saja baru pertama kali
    masuk dan belum melalui onboarding (register-business).
    
    Dependency ini memastikan:
    - User sudah login ✅ (dari get_current_user)
    - User sudah punya bisnis ✅ (business_id tidak None)
    
    Jika belum punya bisnis → 403 Forbidden dengan pesan yang jelas,
    agar frontend bisa redirect ke halaman onboarding.
    
    Flow di frontend:
    1. User login → call GET /api/auth/me
    2. Response: has_business = false
    3. Frontend redirect ke /register-business
    4. User isi form → POST /api/auth/register-business
    5. Sekarang user punya business_id → bisa akses fitur
    """
    if user.business_id is None:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Anda belum mendaftarkan bisnis. Silakan lengkapi proses onboarding.",
            headers={"X-Kelola-Action": "redirect-onboarding"},
        )
    return user


async def require_business_owner(
    user: UserContext = Depends(require_business),
) -> UserContext:
    """
    Dependency: User HARUS owner dari bisnis.
    
    📚 PENJELASAN:
    Beberapa operasi sensitif hanya boleh dilakukan oleh owner:
    - Hapus bisnis
    - Ubah plan subscription
    - Invite/remove anggota tim
    - Akses pengaturan bisnis
    
    Di MVP ini, semua user otomatis jadi owner.
    Tapi dependency ini sudah disiapkan untuk masa depan
    ketika ada fitur multi-user per bisnis (owner, staff, viewer).
    """
    if user.role != "owner":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Hanya pemilik bisnis yang bisa melakukan aksi ini.",
        )
    return user


# ═══════════════════════════════════════════════════════════════
# PAGINATION & FILTERING
# ═══════════════════════════════════════════════════════════════

class PaginationParams:
    """
    Query parameters standar untuk endpoint yang mengembalikan list data.
    
    📚 PENJELASAN:
    Pagination = "membagi data jadi beberapa halaman" agar tidak mengirim
    ribuan record sekaligus (boros bandwidth + lambat).
    
    Contoh URL:
    GET /api/finance/transactions?page=1&limit=20&sort_by=recorded_at&sort_order=desc
    
    Ini akan mengembalikan 20 transaksi terbaru, halaman pertama.
    
    📊 KALKULASI:
    - offset = (page - 1) * limit
    - Page 1, limit 20 → offset 0  (record 1-20)
    - Page 2, limit 20 → offset 20 (record 21-40)
    - Page 3, limit 20 → offset 40 (record 41-60)
    """
    
    def __init__(
        self,
        page: int = Query(
            default=1, 
            ge=1, 
            description="Nomor halaman (mulai dari 1)"
        ),
        limit: int = Query(
            default=20, 
            ge=1, 
            le=100, 
            description="Jumlah item per halaman (max 100)"
        ),
        sort_by: str = Query(
            default="created_at",
            description="Kolom untuk sorting"
        ),
        sort_order: str = Query(
            default="desc",
            description="Urutan sort: 'asc' (kecil→besar) atau 'desc' (besar→kecil)"
        ),
    ):
        self.page = page
        self.limit = limit
        self.sort_by = sort_by
        self.sort_order = sort_order
    
    @property
    def offset(self) -> int:
        """
        Hitung offset untuk SQL query.
        
        📚 PENJELASAN:
        OFFSET di SQL = "lewati N baris pertama".
        Jadi kalau page=3, limit=20, offset=40:
        SELECT * FROM transactions ORDER BY date DESC LIMIT 20 OFFSET 40;
        → Lewati 40 baris pertama, ambil 20 baris berikutnya.
        """
        return (self.page - 1) * self.limit


# ═══════════════════════════════════════════════════════════════
# DATE RANGE FILTER
# ═══════════════════════════════════════════════════════════════

class DateRangeParams:
    """
    Query parameters untuk filter berdasarkan rentang tanggal.
    
    📚 PENJELASAN:
    Banyak endpoint keuangan dan inventori butuh filter tanggal:
    - "Tampilkan transaksi bulan ini"
    - "Laporan laba rugi minggu lalu"
    - "Pergerakan stok 7 hari terakhir"
    
    Contoh URL:
    GET /api/finance/transactions?date_from=2026-05-01&date_to=2026-05-31
    """
    
    def __init__(
        self,
        date_from: str | None = Query(
            None,
            description="Tanggal mulai (format: YYYY-MM-DD)",
            examples=["2026-05-01"],
        ),
        date_to: str | None = Query(
            None,
            description="Tanggal akhir (format: YYYY-MM-DD)",
            examples=["2026-05-31"],
        ),
    ):
        self.date_from = date_from
        self.date_to = date_to
