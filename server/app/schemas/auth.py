"""
Kelola.AI — Auth Schemas
=========================
Pydantic schemas untuk autentikasi dan otorisasi.

📚 PENJELASAN ARSITEKTUR AUTH:
Alur autentikasi Kelola.AI menggunakan Supabase JWT:

1. User login via Supabase Auth (email/password atau Google OAuth)
2. Supabase mengembalikan JWT token (access_token)
3. Frontend kirim token di header: Authorization: Bearer <token>
4. Backend decode token → extract user_id (sub claim)
5. Backend lookup business_id berdasarkan user_id
6. Endpoint menerima UserContext yang berisi semua info yang dibutuhkan

🔑 JWT CLAIMS (isi token dari Supabase):
{
    "sub": "uuid-user-id",          ← User ID (primary identifier)
    "email": "user@example.com",    ← Email user
    "role": "authenticated",        ← Role di Supabase
    "aud": "authenticated",         ← Audience
    "exp": 1234567890,              ← Expiry timestamp
    "iat": 1234567890               ← Issued at timestamp
}
"""

import uuid
from datetime import datetime
from pydantic import BaseModel, EmailStr, Field


# ═══════════════════════════════════════════════════════════════
# INTERNAL SCHEMAS (dipakai di dalam backend, bukan API response)
# ═══════════════════════════════════════════════════════════════

class TokenPayload(BaseModel):
    """
    Representasi isi JWT token setelah di-decode.
    
    📚 PENJELASAN:
    Saat kita decode JWT dari Supabase, hasilnya adalah dict Python.
    Schema ini mem-validasi bahwa dict tersebut punya field yang kita butuhkan.
    
    Contoh flow:
    1. jwt.decode(token) → {"sub": "abc-123", "email": "user@mail.com", ...}
    2. TokenPayload(**decoded) → object yang type-safe
    """
    sub: str = Field(..., description="User ID dari Supabase (UUID string)")
    email: str | None = Field(None, description="Email user")
    role: str = Field("authenticated", description="Role user di Supabase")
    exp: int | None = Field(None, description="Token expiry (Unix timestamp)")
    aud: str | None = Field(None, description="Token audience")


class UserContext(BaseModel):
    """
    Konteks user yang tersedia di setiap protected endpoint.
    
    📚 PENJELASAN:
    Ini adalah "identitas lengkap" user yang sedang login.
    Setiap endpoint yang butuh autentikasi akan menerima object ini.
    
    Kenapa bukan pakai raw JWT dict?
    1. Type safety → IDE bisa autocomplete (user.business_id)
    2. Validasi → kalau ada field yang kurang, error jelas
    3. Extensible → mudah tambah field baru (misalnya permissions)
    
    Contoh penggunaan di endpoint:
    ```python
    @router.get("/my-data")
    async def get_my_data(user: UserContext = Depends(get_current_user)):
        # user.user_id → UUID pemilik data
        # user.business_id → UUID bisnis yang sedang aktif
        # user.email → email untuk notifikasi
        data = await db.execute(
            select(Transaction).where(Transaction.business_id == user.business_id)
        )
    ```
    """
    user_id: uuid.UUID = Field(..., description="UUID user dari Supabase auth.users")
    email: str | None = Field(None, description="Email user")
    business_id: uuid.UUID | None = Field(
        None, 
        description="UUID bisnis aktif user. None jika belum register bisnis."
    )
    business_name: str | None = Field(None, description="Nama bisnis untuk display")
    role: str = Field("owner", description="Role user di bisnis: 'owner', 'staff', 'viewer'")
    plan: str = Field("starter", description="Plan subscription: 'starter', 'growth', 'scale'")


# ═══════════════════════════════════════════════════════════════
# API REQUEST SCHEMAS (data yang dikirim client ke server)
# ═══════════════════════════════════════════════════════════════

class BusinessRegisterRequest(BaseModel):
    """
    Request body untuk mendaftarkan bisnis baru.
    
    📚 PENJELASAN:
    Setelah user berhasil login (punya akun Supabase), langkah selanjutnya
    adalah mendaftarkan bisnis. Ini adalah proses "onboarding" — user mengisi
    nama bisnis dan tipe bisnis.
    
    Flow onboarding:
    1. User login → belum punya bisnis (business_id = None)
    2. Frontend redirect ke halaman register-business
    3. User isi form → POST /api/auth/register-business
    4. Backend buat record di tabel businesses
    5. User sekarang punya business_id → bisa akses fitur
    """
    name: str = Field(
        ..., 
        min_length=2, 
        max_length=255,
        description="Nama bisnis. Contoh: 'Warung Makan Pak Budi'",
        examples=["Warung Makan Pak Budi", "Toko Kelontong Bu Ani"]
    )
    business_type: str = Field(
        ..., 
        description="Tipe bisnis: 'fnb', 'retail', atau 'service'",
        examples=["fnb", "retail", "service"]
    )
    settings: dict = Field(
        default_factory=dict,
        description="Pengaturan awal bisnis (opsional)",
        examples=[{"currency": "IDR", "tax_rate": 11}]
    )


# ═══════════════════════════════════════════════════════════════
# API RESPONSE SCHEMAS (data yang dikembalikan server ke client)
# ═══════════════════════════════════════════════════════════════

class MeResponse(BaseModel):
    """
    Response untuk GET /api/auth/me — profil user yang sedang login.
    
    📚 PENJELASAN:
    Endpoint /me adalah cara frontend mengetahui siapa yang sedang login.
    Biasanya dipanggil saat:
    1. App pertama kali dibuka (cek apakah masih login)
    2. Setelah login berhasil (ambil data profil)
    3. Saat navigasi ke halaman yang butuh info user
    """
    user_id: uuid.UUID
    email: str | None = None
    has_business: bool = Field(
        ..., 
        description="True jika user sudah register bisnis. Digunakan frontend untuk routing."
    )
    business: "BusinessInfo | None" = Field(
        None,
        description="Info bisnis user. None jika belum register."
    )


class BusinessInfo(BaseModel):
    """Info ringkas bisnis untuk ditampilkan di header/sidebar."""
    id: uuid.UUID
    name: str
    business_type: str
    plan: str
    created_at: datetime | None = None

    model_config = {"from_attributes": True}


class BusinessRegisterResponse(BaseModel):
    """Response setelah berhasil mendaftarkan bisnis baru."""
    message: str = "Bisnis berhasil didaftarkan"
    business: BusinessInfo


# Resolve forward reference
MeResponse.model_rebuild()
