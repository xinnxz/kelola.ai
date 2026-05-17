-- ============================================================
-- Kelola.AI — Initial Database Schema Migration
-- Version: 001
-- Date: 2026-05-17
-- ============================================================
-- 
-- 📚 PENJELASAN MIGRATION:
-- File ini berisi SQL untuk membuat SEMUA tabel dari nol.
-- Dijalankan sekali saat setup awal database.
--
-- 🔄 CARA PAKAI:
-- 1. Pastikan PostgreSQL sudah running (docker compose up -d)
-- 2. Jalankan: docker exec -i kelola-postgres psql -U kelola -d kelola_db < server/app/db/migrations/001_initial_schema.sql
--
-- 🏢 MULTI-TENANCY:
-- Semua tabel (kecuali businesses) punya kolom business_id
-- yang menjadi foreign key ke tabel businesses.
-- Ini memastikan data ter-isolasi per UMKM.
-- ============================================================

-- Enable UUID generation (built-in di PostgreSQL 13+)
-- gen_random_uuid() menghasilkan UUID v4 yang random dan aman
CREATE EXTENSION IF NOT EXISTS "pgcrypto";

-- ============================================================
-- 1. BUSINESSES (Tenant / UMKM)
-- ============================================================
-- Tabel induk. Setiap UMKM yang mendaftar = 1 row di sini.
CREATE TABLE IF NOT EXISTS businesses (
    id            UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name          VARCHAR(255) NOT NULL,
    business_type VARCHAR(50) NOT NULL,       -- 'fnb', 'retail', 'service'
    owner_id      UUID,                        -- FK ke auth system (nanti)
    plan          VARCHAR(20) NOT NULL DEFAULT 'starter',
    settings      JSONB NOT NULL DEFAULT '{}',
    created_at    TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at    TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

COMMENT ON TABLE businesses IS 'Entitas bisnis UMKM (tenant utama)';
COMMENT ON COLUMN businesses.business_type IS 'Tipe: fnb, retail, service';
COMMENT ON COLUMN businesses.plan IS 'Subscription: starter, growth, scale';
COMMENT ON COLUMN businesses.settings IS 'Preferensi bisnis (currency, tax_rate, dll)';

-- ============================================================
-- 2. TRANSACTIONS (Keuangan)
-- ============================================================
-- Setiap pemasukan/pengeluaran dicatat di sini.
-- Sumber bisa: manual input, scan struk (OCR), atau bank feed.
CREATE TABLE IF NOT EXISTS transactions (
    id            UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    business_id   UUID NOT NULL REFERENCES businesses(id) ON DELETE CASCADE,
    type          VARCHAR(20) NOT NULL,        -- 'income', 'expense'
    amount        DECIMAL(15,2) NOT NULL,       -- Pakai DECIMAL bukan FLOAT!
    category      VARCHAR(100),
    description   TEXT,
    source        VARCHAR(50),                 -- 'manual', 'ocr', 'bank_feed'
    receipt_url   TEXT,
    metadata      JSONB NOT NULL DEFAULT '{}',
    recorded_at   TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    created_at    TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at    TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

COMMENT ON TABLE transactions IS 'Catatan keuangan (pemasukan & pengeluaran)';
COMMENT ON COLUMN transactions.amount IS 'DECIMAL(15,2) untuk presisi uang';
COMMENT ON COLUMN transactions.source IS 'Asal data: manual, ocr, bank_feed';

-- ============================================================
-- 3. PRODUCTS (Produk / Menu)
-- ============================================================
-- Katalog produk yang dijual oleh UMKM.
CREATE TABLE IF NOT EXISTS products (
    id            UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    business_id   UUID NOT NULL REFERENCES businesses(id) ON DELETE CASCADE,
    name          VARCHAR(255) NOT NULL,
    sku           VARCHAR(100),
    category      VARCHAR(100),
    sell_price    DECIMAL(15,2),
    cost_price    DECIMAL(15,2),
    unit          VARCHAR(20),                 -- 'pcs', 'kg', 'liter', 'porsi'
    is_active     BOOLEAN NOT NULL DEFAULT TRUE,
    created_at    TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at    TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

COMMENT ON TABLE products IS 'Katalog produk/menu UMKM';
COMMENT ON COLUMN products.cost_price IS 'Harga modal untuk analisis profit margin';

-- ============================================================
-- 4. INVENTORY (Stok Saat Ini)
-- ============================================================
-- Snapshot stok terkini per produk.
CREATE TABLE IF NOT EXISTS inventory (
    id            UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    business_id   UUID NOT NULL REFERENCES businesses(id) ON DELETE CASCADE,
    product_id    UUID NOT NULL REFERENCES products(id) ON DELETE CASCADE,
    quantity      DECIMAL(15,3) NOT NULL,       -- 3 desimal untuk gram precision
    min_threshold DECIMAL(15,3),               -- Alert jika stok < threshold
    location      VARCHAR(100),
    created_at    TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at    TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

COMMENT ON TABLE inventory IS 'Stok terkini per produk (snapshot)';
COMMENT ON COLUMN inventory.min_threshold IS 'Batas minimum sebelum alert stok rendah';

-- ============================================================
-- 5. INVENTORY MOVEMENTS (Log Pergerakan Stok)
-- ============================================================
-- Audit trail: setiap pergerakan stok dicatat permanen.
CREATE TABLE IF NOT EXISTS inventory_movements (
    id            UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    business_id   UUID NOT NULL REFERENCES businesses(id) ON DELETE CASCADE,
    product_id    UUID NOT NULL REFERENCES products(id) ON DELETE CASCADE,
    type          VARCHAR(20) NOT NULL,        -- 'in', 'out', 'adjustment'
    quantity      DECIMAL(15,3) NOT NULL,
    reference     TEXT,                        -- 'PO-2024-001', 'Invoice #123'
    created_at    TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at    TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

COMMENT ON TABLE inventory_movements IS 'Audit trail pergerakan stok (tidak pernah dihapus)';

-- ============================================================
-- 6. CHAT HISTORY (Riwayat AI Chat)
-- ============================================================
-- Menyimpan percakapan antara user dan AI Business Assistant.
CREATE TABLE IF NOT EXISTS chat_history (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    business_id     UUID NOT NULL REFERENCES businesses(id) ON DELETE CASCADE,
    user_id         UUID,
    conversation_id UUID NOT NULL DEFAULT gen_random_uuid(),
    role            VARCHAR(20) NOT NULL,      -- 'user', 'assistant', 'system', 'tool'
    content         TEXT NOT NULL,
    metadata        JSONB NOT NULL DEFAULT '{}',
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at      TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

COMMENT ON TABLE chat_history IS 'Riwayat percakapan AI per bisnis';

-- ============================================================
-- 7. PERFORMANCE INDEXES
-- ============================================================
-- Index mempercepat query yang sering dijalankan.
-- Tanpa index: database scan SEMUA row (lambat).
-- Dengan index: langsung lompat ke data yang dicari (cepat).

-- Transaksi: "Tampilkan semua transaksi bisnis X bulan ini"
CREATE INDEX IF NOT EXISTS idx_trx_business_date 
    ON transactions(business_id, recorded_at);

-- Transaksi: "Tampilkan pengeluaran kategori 'bahan baku'"
CREATE INDEX IF NOT EXISTS idx_trx_category 
    ON transactions(business_id, category);

-- Inventori: "Cek stok semua produk bisnis X"
CREATE INDEX IF NOT EXISTS idx_inventory_business_product 
    ON inventory(business_id, product_id);

-- Movement: "Riwayat pergerakan stok produk Y"
CREATE INDEX IF NOT EXISTS idx_movement_business_product 
    ON inventory_movements(business_id, product_id);

-- Chat: "Tampilkan riwayat chat bisnis X, terbaru dulu"
CREATE INDEX IF NOT EXISTS idx_chat_business_time 
    ON chat_history(business_id, created_at);

-- ============================================================
-- 8. SEED DATA (Data Awal untuk Testing)
-- ============================================================
-- Buat 1 bisnis contoh agar bisa langsung test API

INSERT INTO businesses (name, business_type, plan, settings) 
VALUES (
    'Warung Makan Pak Budi', 
    'fnb', 
    'starter',
    '{"currency": "IDR", "tax_rate": 11, "timezone": "Asia/Jakarta"}'::jsonb
)
ON CONFLICT DO NOTHING;

-- ============================================================
-- ✅ MIGRATION COMPLETE
-- ============================================================
-- Jalankan \dt di psql untuk verifikasi semua tabel sudah terbuat.
-- Expected output: businesses, transactions, products, inventory, 
--                  inventory_movements, chat_history
