# Phase 03 Specification: Inventory API (Stock + Movement Tracking)

> **Status:** 🔲 Pending — Pilot GSD Workflow
> **Created:** 2026-05-17

---

## Goal

Product stock levels dapat di-track secara real-time, dengan setiap perubahan stok tercatat sebagai movement log yang immutable, dan alert otomatis saat stok di bawah threshold.

## Background

UMKM F&B kehilangan rata-rata 8-12% revenue karena food waste dan stockout. Kelola.AI membutuhkan sistem inventori yang:
1. Mencatat stok terkini per produk (snapshot)
2. Log setiap pergerakan stok (audit trail immutable)
3. Alert saat stok rendah (min_threshold)
4. Menjadi fondasi untuk AI demand prediction (Phase 04)

**User Story References:** INV-01, INV-02 (from PRD `docs/04_PRODUCT_REQUIREMENTS.md`)

## Requirements

### R-01: Inventory Record (Current Stock)

| Aspek | Detail |
|-------|--------|
| **Current** | Model `Inventory` ada di `server/app/models/inventory.py` tetapi belum ada API endpoint |
| **Target** | GET endpoint untuk melihat stok terkini per product, termasuk `is_low_stock` flag |
| **Acceptance** | `GET /api/v1/inventory?business_id=X` returns list of products with current quantity. `is_low_stock = true` saat `quantity < min_threshold`. Response includes pagination. |

### R-02: Stock Adjustment (Atomic Operation)

| Aspek | Detail |
|-------|--------|
| **Current** | Tidak ada mekanisme untuk adjust stok |
| **Target** | POST endpoint yang atomically: (1) update Inventory.quantity, (2) create InventoryMovement log |
| **Acceptance** | `POST /api/v1/inventory/{product_id}/adjust` with `{type: "in", quantity: 50, reference: "PO-001"}` → Inventory.quantity increases by 50 AND new InventoryMovement created. Both happen in same transaction (rollback jika salah satu gagal). |

### R-03: Movement History (Audit Trail)

| Aspek | Detail |
|-------|--------|
| **Current** | Model `InventoryMovement` ada tetapi belum ada API endpoint |
| **Target** | GET endpoint untuk melihat history pergerakan stok per product dengan pagination dan filter |
| **Acceptance** | `GET /api/v1/inventory/{product_id}/movements?type=in&limit=20` returns paginated movement history. Movements TIDAK BISA diedit atau dihapus (immutable log). |

### R-04: Low Stock Alert Flag

| Aspek | Detail |
|-------|--------|
| **Current** | Field `min_threshold` ada di model tetapi tidak ada logic yang menggunakannya |
| **Target** | Computed field `is_low_stock` di response dan dedicated endpoint untuk list semua produk low-stock |
| **Acceptance** | Saat `Inventory.quantity < Inventory.min_threshold`, response field `is_low_stock = true`. Endpoint `GET /api/v1/inventory/low-stock` returns hanya produk yang low-stock. |

### R-05: Initial Stock Setup

| Aspek | Detail |
|-------|--------|
| **Current** | Tidak ada cara set stok awal untuk produk baru |
| **Target** | Saat pertama kali set stok untuk produk, buat record Inventory + InventoryMovement(type="initial") |
| **Acceptance** | `POST /api/v1/inventory/initialize` with `{product_id, quantity, min_threshold}` → creates Inventory record + initial movement. Returns error jika Inventory sudah exist untuk product tersebut. |

## Boundaries

### In Scope ✅
- Inventory CRUD (read, initialize, adjust)
- InventoryMovement read (list, filter, paginate)
- Low stock detection (computed flag)
- Atomic stock adjustment (Inventory + Movement dalam 1 transaction)
- InventoryService layer (following FinanceService pattern)
- Pydantic schemas (InventoryResponse, StockAdjustment, MovementResponse, etc.)

### Out of Scope ❌
- AI demand forecasting/prediction (Phase 04)
- Marketplace sync (Tokopedia, Shopee) (Phase 05+)
- Auto-reorder dari supplier (Future)
- Multi-warehouse transfer (Future)
- Barcode/QR scanning (Future - frontend)
- Food waste analysis (Phase 04 - AI)
- Export inventory report to Excel/PDF (Phase 05)

## Ambiguity Report

| # | Ambiguity | Status | Resolution |
|---|-----------|--------|------------|
| 1 | Apakah quantity bisa negatif? | ✅ Resolved | TIDAK — validasi: quantity >= 0 setelah adjust. Reject adjustment yang bikin negatif. |
| 2 | Apakah movements bisa diedit/hapus? | ✅ Resolved | TIDAK — immutable log. Kesalahan dikoreksi dengan movement type=adjustment. |
| 3 | Apakah perlu cost_per_unit di movement? | ✅ Resolved | TIDAK untuk MVP — model sudah punya field, tapi skip di API. |
| 4 | Bagaimana handle product tanpa inventory? | ✅ Resolved | Product tanpa inventory = stok 0. Initialize wajib sebelum adjust. |
| 5 | Apakah "out" adjustment perlu alasan wajib? | ✅ Resolved | `reference` field OPSIONAL tapi di-encourage. Wajib dibuat nanti saat audit compliance. |

**Score:** 0.00 — All ambiguities resolved ✅

---

## API Endpoints Summary

| Method | Path | Description |
|--------|------|-------------|
| GET | `/api/v1/inventory` | List all inventory (with is_low_stock) |
| GET | `/api/v1/inventory/low-stock` | List only low-stock items |
| POST | `/api/v1/inventory/initialize` | Set initial stock for product |
| POST | `/api/v1/inventory/{product_id}/adjust` | Adjust stock (in/out/adjustment) |
| GET | `/api/v1/inventory/{product_id}/movements` | Movement history per product |
| PATCH | `/api/v1/inventory/{product_id}` | Update min_threshold, location |

---

*Created: 2026-05-17*
*Template: GSD spec.md*
*PRD refs: INV-01, INV-02 from docs/04_PRODUCT_REQUIREMENTS.md*
