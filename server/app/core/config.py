"""
Kelola.AI — Application Configuration
=======================================
File ini mengelola semua konfigurasi aplikasi menggunakan Pydantic Settings.

📚 PENJELASAN:
- `pydantic-settings` membaca environment variables secara otomatis
- Ini artinya kita TIDAK perlu hardcode password/API key di kode
- Saat development: baca dari `.env` file
- Saat production: Infisical inject env vars ke process

🔒 KEAMANAN:
- Database URL, API keys, dll dibaca dari environment
- Tidak ada secret yang tersimpan di source code
- `.env` file ada di .gitignore agar tidak ter-commit
"""

from pydantic_settings import BaseSettings, SettingsConfigDict
from functools import lru_cache


class Settings(BaseSettings):
    """
    Konfigurasi utama aplikasi.
    
    Setiap field di sini otomatis terbaca dari environment variable
    dengan nama yang sama (case-insensitive).
    
    Contoh: DATABASE_URL di .env → self.DATABASE_URL di Python
    """
    
    # ─── Application ───────────────────────────────────────
    APP_NAME: str = "Kelola.AI"
    APP_VERSION: str = "0.1.0"
    DEBUG: bool = True  # False di production
    
    # ─── Database (PostgreSQL) ─────────────────────────────
    # Format: postgresql+asyncpg://user:pass@host:port/dbname
    # asyncpg = driver async untuk performa tinggi
    DATABASE_URL: str = "postgresql+asyncpg://kelola:kelola_secret@localhost:5432/kelola_db"
    
    # Versi sync untuk Alembic migrations (alembic belum support async penuh)
    DATABASE_URL_SYNC: str = "postgresql+psycopg2://kelola:kelola_secret@localhost:5432/kelola_db"
    
    # ─── Redis ─────────────────────────────────────────────
    REDIS_URL: str = "redis://localhost:6379/0"
    
    # ─── Security ──────────────────────────────────────────
    SECRET_KEY: str = "CHANGE-THIS-IN-PRODUCTION-use-infisical"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # ─── CORS ──────────────────────────────────────────────
    CORS_ORIGINS: list[str] = ["http://localhost:3000"]
    
    # ─── Supabase Auth ────────────────────────────────────
    # 📚 PENJELASAN SUPABASE CONFIG:
    # - SUPABASE_URL: URL project Supabase (dari dashboard → Settings → API)
    # - SUPABASE_ANON_KEY: Public key untuk client-side auth (bukan secret!)
    # - SUPABASE_JWT_SECRET: Secret untuk MEMVERIFIKASI token di backend
    #   Dapatkan dari: Supabase Dashboard → Settings → API → JWT Secret
    #
    # ⚠️ PENTING: JWT_SECRET WAJIB diset di production!
    # Tanpa ini, backend tidak bisa memverifikasi apakah token valid.
    SUPABASE_URL: str = ""
    SUPABASE_ANON_KEY: str = ""
    SUPABASE_JWT_SECRET: str = ""
    
    # ─── AI Engine (AI-COO) ────────────────────────────────
    # 📚 PENJELASAN AI CONFIG:
    # - GEMINI_API_KEY: API key dari Google AI Studio (https://aistudio.google.com/apikey)
    # - GEMINI_MODEL: Model Gemini yang digunakan (gemini-2.0-flash = cepat & murah)
    # - AI_MAX_TOKENS: Maksimum token output AI (4096 ≈ ~3000 kata)
    # - AI_TEMPERATURE: Kreativitas AI (0.0=deterministik, 1.0=kreatif, 0.7=balanced)
    GEMINI_API_KEY: str = ""
    GEMINI_MODEL: str = "gemini-2.0-flash"
    AI_MAX_TOKENS: int = 4096
    AI_TEMPERATURE: float = 0.7
    
    model_config = SettingsConfigDict(
        # Baca dari file .env di root folder server/
        env_file=".env",
        # Jika env var sudah ada di system, prioritaskan itu (Infisical)
        env_file_encoding="utf-8",
        # Case-insensitive: DATABASE_URL = database_url
        case_sensitive=False,
    )


@lru_cache()
def get_settings() -> Settings:
    """
    Singleton pattern: Settings hanya di-load sekali lalu di-cache.
    
    📚 PENJELASAN @lru_cache:
    - Pertama kali dipanggil → buat Settings baru (baca .env)
    - Panggilan berikutnya → return yang sudah di-cache
    - Hemat resource karena tidak perlu baca .env berulang kali
    """
    return Settings()
