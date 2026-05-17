# Phase 03 Context: Inventory API — Implementation Decisions

> **Status:** 🔲 Pending — Decisions for upcoming implementation
> **Created:** 2026-05-17
>
> Dokumen ini mencatat KEPUTUSAN IMPLEMENTASI yang akan diikuti saat coding Phase 03.

---

## Architecture Decision Records

### ADR-09: Atomic Stock Adjustment (Single Transaction)

**Context:** Adjust stok harus update 2 tabel sekaligus: Inventory (stok terkini) + InventoryMovement (log).

**Decision:** Kedua operasi WAJIB dalam satu database transaction. Jika salah satu gagal, keduanya rollback.

**Rationale:**
- Konsistensi data: quantity di Inventory harus selalu = sum of all movements
- Mencegah "ghost movements" (log tanpa stok berubah)
- Mencegah "orphan stock" (stok berubah tanpa log)

**Implementation Pattern:**
```python
async def adjust_stock(self, product_id, business_id, data):
    async with self.db.begin():  # Transaction boundary
        # 1. Lock inventory row (SELECT FOR UPDATE)
        inventory = await self._get_inventory_for_update(product_id, business_id)
        
        # 2. Calculate new quantity
        new_qty = self._calculate_new_quantity(inventory.quantity, data.type, data.quantity)
        
        # 3. Validate (no negative stock)
        if new_qty < 0:
            raise InsufficientStockError(current=inventory.quantity, requested=data.quantity)
        
        # 4. Update inventory
        inventory.quantity = new_qty
        
        # 5. Create movement log
        movement = InventoryMovement(
            business_id=business_id,
            product_id=product_id,
            type=data.type,
            quantity=data.quantity,
            reference=data.reference
        )
        self.db.add(movement)
    # Auto-commit on exit, auto-rollback on exception
```

### ADR-10: Movement Types — Enum Validation

**Context:** Movement type saat ini adalah string di model. Perlu validasi ketat.

**Decision:** Buat Python Enum + Pydantic validation, tapi tetap simpan sebagai string di database.

**Rationale:**
- Enum di Python: type safety, IDE autocomplete
- String di database: fleksibel untuk extend tanpa migration
- Pydantic validation: reject invalid types di API layer

**Implementation:**
```python
class MovementType(str, Enum):
    IN = "in"
    OUT = "out"
    ADJUSTMENT = "adjustment"
    INITIAL = "initial"
```

### ADR-11: No Negative Stock Policy

**Context:** Apakah stok boleh negatif?

**Decision:** TIDAK — reject semua adjustment yang menghasilkan quantity < 0.

**Rationale:**
- UMKM F&B: stok negatif tidak masuk akal secara fisik (tidak bisa jual ayam yang tidak ada)
- Mencegah data integrity issues
- Jika ada kebutuhan "backorder", itu fitur terpisah (Future)

**Consequences:**
- ✅ Data selalu valid (quantity >= 0)
- ⚠️ Perlu handle error dengan baik ("Stok tidak cukup, sisa: 5")

### ADR-12: Immutable Movement Log

**Context:** Apakah movement log bisa diedit/dihapus?

**Decision:** TIDAK — InventoryMovement adalah immutable audit trail.

**Rationale:**
- Audit trail harus tidak bisa diubah (compliance)
- Kesalahan dikoreksi dengan movement baru type=adjustment
- Contoh: salah catat masuk 100 padahal 90 → buat adjustment -10

**Consequences:**
- ✅ Audit trail lengkap dan trustworthy
- ⚠️ Storage akan terus bertambah (tapi trade-off yang acceptable)

### ADR-13: InventoryService — Following FinanceService Pattern

**Context:** Mau pakai pattern yang sama atau berbeda dari Finance?

**Decision:** Ikuti exact same pattern: class-based service dengan db session injection.

**Rationale:**
- Konsistensi antar domain (developer expectations)
- Reusable oleh AI agent di Phase 04
- Testable dengan mock db

---

## File Plan

| File | Responsibility | Status |
|------|---------------|--------|
| `server/app/api/inventory.py` | HTTP router: endpoints, auth | 🔲 To create |
| `server/app/services/inventory_service.py` | Business logic: adjust, query, validate | 🔲 To create |
| `server/app/schemas/inventory.py` | Pydantic schemas: request/response | 🔲 To create |
| `server/app/models/inventory.py` | SQLAlchemy model (SUDAH ADA) | ✅ Existing |

## Schema Plan

```python
# server/app/schemas/inventory.py

class InventoryResponse(BaseModel):
    id: UUID
    product_id: UUID
    quantity: Decimal
    min_threshold: Decimal | None
    location: str | None
    is_low_stock: bool          # Computed: quantity < min_threshold
    product_name: str           # Joined from Product

class StockAdjustment(BaseModel):
    type: MovementType          # in | out | adjustment
    quantity: Decimal           # Must be > 0
    reference: str | None       # Optional note

class StockInitialize(BaseModel):
    product_id: UUID
    quantity: Decimal           # Initial quantity
    min_threshold: Decimal | None
    location: str | None

class MovementResponse(BaseModel):
    id: UUID
    type: str
    quantity: Decimal
    reference: str | None
    created_at: datetime

class MovementFilter(BaseModel):
    type: MovementType | None
    date_from: date | None
    date_to: date | None
```

---

*Created: 2026-05-17*
*Template: GSD context.md*
