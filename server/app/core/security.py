"""
Kelola.AI — Security & Authentication
=======================================

📚 PENJELASAN AUTH FLOW:
File ini adalah "gerbang keamanan" utama di backend Kelola.AI.
Semua endpoint yang membutuhkan login akan menggunakan fungsi di sini.

🔐 ALUR AUTENTIKASI (Step by Step):

   ┌─────────┐     ┌──────────┐     ┌──────────────┐     ┌──────────┐
   │  User   │────►│ Supabase │────►│ JWT Token    │────►│ Backend  │
   │  Login  │     │  Auth    │     │ (di header)  │     │ Validate │
   └─────────┘     └──────────┘     └──────────────┘     └──────────┘
                                                               │
                                                    ┌──────────▼──────────┐
                                                    │  UserContext        │
                                                    │  - user_id         │
                                                    │  - email           │
                                                    │  - business_id     │
                                                    │  - role, plan      │
                                                    └─────────────────────┘

🔄 UPGRADE dari Sprint 1:
Sprint 1: return raw dict (payload JWT)  → susah dipakai, tidak type-safe
Sprint 2: return UserContext (Pydantic)  → autocomplete, validasi, extensible
"""

import uuid
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
import jwt
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import get_settings
from app.schemas.auth import TokenPayload, UserContext
from app.db.session import AsyncSessionLocal

settings = get_settings()

# ─── HTTP Bearer Scheme ──────────────────────────────────
# 📚 PENJELASAN:
# HTTPBearer() otomatis extract token dari header:
#   Authorization: Bearer eyJhbGciOiJ...
# Jika header tidak ada, FastAPI langsung return 403 Forbidden
security = HTTPBearer()


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
) -> UserContext:
    """
    Dependency FastAPI utama untuk autentikasi.
    
    📚 CARA KERJA:
    1. Extract JWT token dari header Authorization
    2. Decode & validasi token menggunakan Supabase JWT Secret
    3. Ambil user_id dari claim 'sub'
    4. Lookup business_id dari database (tabel businesses)
    5. Return UserContext yang lengkap
    
    📚 KENAPA LOOKUP KE DATABASE?
    JWT dari Supabase hanya berisi info dasar (user_id, email, role).
    Tapi endpoint kita butuh business_id untuk multi-tenancy.
    Maka kita perlu query tabel businesses untuk mendapatkan mapping
    user_id → business_id.
    
    ⚡ OPTIMASI MASA DEPAN:
    - Cache mapping user→business di Redis (hindari DB hit per-request)
    - Atau simpan business_id sebagai custom claim di JWT
    
    Contoh penggunaan:
    ```python
    @router.get("/data")
    async def get_data(user: UserContext = Depends(get_current_user)):
        print(user.user_id)      # UUID user
        print(user.business_id)  # UUID bisnis aktif
        print(user.plan)         # 'starter' / 'growth' / 'scale'
    ```
    """
    token = credentials.credentials
    
    # ── STEP 1: Cek apakah JWT Secret sudah dikonfigurasi ──
    if not settings.SUPABASE_JWT_SECRET:
        if settings.DEBUG:
            # Development bypass: return user dummy agar bisa testing tanpa Supabase
            # ⚠️ JANGAN PERNAH aktif di production!
            print("⚠️ DEV MODE: SUPABASE_JWT_SECRET belum diset. Menggunakan user dummy.")
            return UserContext(
                user_id=uuid.UUID("00000000-0000-0000-0000-000000000001"),
                email="dev@kelola.ai",
                business_id=None,
                business_name=None,
                role="owner",
                plan="starter",
            )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Konfigurasi auth server belum lengkap (JWT Secret)"
        )
    
    # ── STEP 2: Decode & validasi JWT token ──
    try:
        # 📚 PENJELASAN jwt.decode():
        # - algorithms=["HS256"]: Supabase menggunakan HMAC-SHA256
        # - audience="authenticated": hanya terima token untuk user yang sudah login
        # - Jika signature tidak cocok → InvalidTokenError
        # - Jika token expired → ExpiredSignatureError
        payload_dict = jwt.decode(
            token, 
            settings.SUPABASE_JWT_SECRET, 
            algorithms=["HS256"], 
            audience="authenticated"
        )
        
        # Validasi payload menggunakan Pydantic (type-safe)
        token_data = TokenPayload(**payload_dict)
        
    except jwt.ExpiredSignatureError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token sudah kedaluwarsa. Silakan login ulang.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    except jwt.InvalidTokenError as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=f"Token tidak valid: {str(e)}",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # ── STEP 3: Lookup business info dari database ──
    user_id = uuid.UUID(token_data.sub)
    business_id = None
    business_name = None
    role = "owner"
    plan = "starter"
    
    try:
        # Import model di sini untuk menghindari circular import
        from app.models.business import Business
        
        async with AsyncSessionLocal() as session:
            # 📚 PENJELASAN QUERY:
            # Cari bisnis pertama yang owner_id-nya cocok dengan user yang login.
            # Di MVP, satu user = satu bisnis. Di masa depan bisa multi-bisnis.
            result = await session.execute(
                select(Business).where(Business.owner_id == user_id).limit(1)
            )
            business = result.scalar_one_or_none()
            
            if business:
                business_id = business.id
                business_name = business.name
                plan = business.plan
                
    except Exception as e:
        # Jika DB error, user tetap bisa login tapi tanpa business context
        # Ini penting agar halaman onboarding tetap accessible
        print(f"⚠️ Warning: gagal lookup business untuk user {user_id}: {e}")
    
    # ── STEP 4: Buat UserContext lengkap ──
    return UserContext(
        user_id=user_id,
        email=token_data.email,
        business_id=business_id,
        business_name=business_name,
        role=role,
        plan=plan,
    )


async def get_current_user_optional(
    credentials: HTTPAuthorizationCredentials | None = Depends(
        HTTPBearer(auto_error=False)
    ),
) -> UserContext | None:
    """
    Versi opsional dari get_current_user.
    
    📚 PENJELASAN:
    Beberapa endpoint bisa diakses baik dengan maupun tanpa login.
    Contoh: halaman landing bisa menampilkan info umum untuk guest,
    tapi menampilkan data personal jika user sudah login.
    
    Return None jika tidak ada token (bukan error).
    """
    if credentials is None:
        return None
    
    try:
        return await get_current_user(credentials)
    except HTTPException:
        return None
