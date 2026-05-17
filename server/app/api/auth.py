"""
Kelola.AI — Auth API Endpoints
================================

📚 PENJELASAN:
Router ini menyediakan endpoint-endpoint yang berhubungan dengan identitas user
dan onboarding bisnis. BUKAN untuk login/register (itu ditangani Supabase langsung).

🔐 KENAPA BUKAN LOGIN ENDPOINT DI SINI?
Login dan register user ditangani oleh Supabase Auth di frontend:
- Frontend memanggil supabase.auth.signUp() atau supabase.auth.signInWithPassword()
- Supabase mengembalikan JWT token
- Frontend kirim token itu ke backend di setiap request
- Backend hanya MEMVERIFIKASI token, tidak membuat token

Jadi endpoint di sini adalah:
- GET /me       → "Siapa saya?" (setelah sudah login via Supabase)
- POST /register-business → "Daftarkan bisnis saya" (onboarding)

🔄 FLOW LENGKAP USER:
1. User buka app → redirect ke login page
2. User login via Supabase → dapat JWT token
3. Frontend call GET /api/auth/me → cek apakah sudah punya bisnis
4. Jika belum → redirect ke onboarding → POST /api/auth/register-business
5. Selesai → user bisa akses dashboard
"""

import uuid
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select, text
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import get_current_user
from app.core.dependencies import get_db
from app.schemas.auth import (
    UserContext,
    BusinessRegisterRequest,
    BusinessRegisterResponse,
    BusinessInfo,
    MeResponse,
)

router = APIRouter()


@router.get("/me", response_model=MeResponse)
async def get_me(
    user: UserContext = Depends(get_current_user),
):
    """
    Mendapatkan profil user yang sedang login.
    
    📚 PENJELASAN:
    Endpoint ini adalah "checkpoint" pertama setelah login.
    Frontend menggunakannya untuk menentukan routing:
    
    - has_business = true  → redirect ke /dashboard
    - has_business = false → redirect ke /register-business
    
    📨 RESPONSE:
    ```json
    {
        "user_id": "abc-123-...",
        "email": "user@example.com",
        "has_business": true,
        "business": {
            "id": "def-456-...",
            "name": "Warung Makan Pak Budi",
            "business_type": "fnb",
            "plan": "starter"
        }
    }
    ```
    """
    business_info = None
    
    if user.business_id:
        business_info = BusinessInfo(
            id=user.business_id,
            name=user.business_name or "",
            business_type="",  # Akan diisi dari DB jika dibutuhkan
            plan=user.plan,
        )
    
    return MeResponse(
        user_id=user.user_id,
        email=user.email,
        has_business=user.business_id is not None,
        business=business_info,
    )


@router.post(
    "/register-business", 
    response_model=BusinessRegisterResponse,
    status_code=status.HTTP_201_CREATED,
)
async def register_business(
    request: BusinessRegisterRequest,
    user: UserContext = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Mendaftarkan bisnis baru untuk user yang sedang login.
    
    📚 PENJELASAN ONBOARDING:
    Ini adalah langkah terakhir dalam proses pendaftaran:
    1. User sudah punya akun Supabase (login berhasil)
    2. User belum punya bisnis (has_business = false)
    3. User mengisi form: nama bisnis + tipe bisnis
    4. Endpoint ini membuat record di tabel businesses
    5. User sekarang punya business_id → bisa akses semua fitur
    
    📝 VALIDASI:
    - User belum boleh punya bisnis (satu user = satu bisnis di MVP)
    - Nama bisnis wajib diisi (min 2 karakter)
    - Tipe bisnis harus salah satu: 'fnb', 'retail', 'service'
    
    🔒 SECURITY:
    - Endpoint ini terproteksi auth (harus login)
    - owner_id otomatis diisi dari JWT token (user tidak bisa fake)
    - UUID bisnis di-generate di database (gen_random_uuid)
    """
    # Cek: user sudah punya bisnis?
    if user.business_id is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Anda sudah memiliki bisnis terdaftar. Saat ini satu akun hanya bisa memiliki satu bisnis.",
        )
    
    # Validasi tipe bisnis
    valid_types = {"fnb", "retail", "service"}
    if request.business_type not in valid_types:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"Tipe bisnis harus salah satu dari: {', '.join(valid_types)}",
        )
    
    # Import model di sini untuk hindari circular import
    from app.models.business import Business
    
    # Buat record bisnis baru
    # 📚 PENJELASAN:
    # Kita menggunakan raw SQL approach (text()) untuk INSERT agar kompatibel
    # dengan server_default gen_random_uuid(). Alternatifnya bisa pakai ORM.
    new_business = Business(
        name=request.name,
        business_type=request.business_type,
        owner_id=user.user_id,
        settings=request.settings,
    )
    
    db.add(new_business)
    await db.commit()
    await db.refresh(new_business)  # Ambil ID yang di-generate database
    
    return BusinessRegisterResponse(
        message=f"Bisnis '{new_business.name}' berhasil didaftarkan! 🎉",
        business=BusinessInfo(
            id=new_business.id,
            name=new_business.name,
            business_type=new_business.business_type,
            plan=new_business.plan,
            created_at=new_business.created_at,
        ),
    )
