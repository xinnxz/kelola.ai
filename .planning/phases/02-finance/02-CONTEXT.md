# Phase 02 Context: Finance API — Implementation Decisions

> **Status:** ✅ Complete — Documented retroactively on 2026-05-17
>
> Dokumen ini mencatat KEPUTUSAN IMPLEMENTASI yang dibuat selama Phase 02.

---

## Architecture Decision Records

### ADR-05: FinanceService Pattern

**Context:** Business logic bisa langsung di router atau di service layer terpisah.

**Decision:** Buat class `FinanceService` yang meng-encapsulate semua business logic keuangan.

**Rationale:**
- Isolasi business logic dari HTTP layer
- Reusable oleh AI agent di Phase 04 (agent bisa call service langsung)
- Testable dengan mock database session
- Consistent pattern untuk semua domain (InventoryService, dll)

**Implementation:**
```python
class FinanceService:
    def __init__(self, db: AsyncSession):
        self.db = db
    
    async def create_transaction(self, business_id: UUID, data: TransactionCreate):
        # business logic here
```

### ADR-06: Schema Separation Strategy

**Context:** Satu schema vs multiple schema untuk CRUD operations?

**Decision:** 4 schema terpisah per domain: Create, Update, Response, Filter.

**Rationale:**
- `Create`: field yang required saat buat baru (amount, type, source wajib)
- `Update`: semua field optional (partial update via PATCH)
- `Response`: includes id, timestamps, computed fields
- `Filter`: query parameters untuk listing (type, date_from, date_to)
- Mencegah data leak (response schema kontrol apa yang di-expose)

**Consequences:**
- ✅ Precise validation per operation
- ✅ Prevents accidental data exposure
- ⚠️ More files to maintain (4 schema classes per domain)

### ADR-07: Decimal(15,2) untuk Monetary Values

**Context:** Floating point (float/double) vs Decimal untuk uang.

**Decision:** Gunakan `Decimal(15,2)` di database dan Pydantic.

**Rationale:**
- Float: `0.1 + 0.2 = 0.30000000000000004` — TIDAK BOLEH untuk uang
- Decimal: presisi tepat, cocok untuk kalkulasi keuangan
- Decimal(15,2): support hingga 999 triliun rupiah (lebih dari cukup)
- Pydantic serialize ke string di JSON (aman dari precision loss)

### ADR-08: Hard-Delete untuk MVP

**Context:** Soft-delete (is_deleted flag) vs hard-delete (actually remove row).

**Decision:** Hard-delete untuk MVP. Soft-delete akan diimplementasikan saat ada audit trail requirement.

**Rationale:**
- Simpler implementation
- Less storage overhead
- MVP fokus velocity over completeness
- Akan migrasi ke soft-delete saat compliance requirement muncul (Phase 04+)

**Consequences:**
- ✅ Simple implementation
- ⚠️ Data tidak bisa di-recover setelah delete
- 📝 TODO: Migrate to soft-delete before production launch

---

## File Map

| File | Responsibility |
|------|---------------|
| `server/app/api/finance.py` | HTTP router: request/response handling, auth dependency |
| `server/app/services/finance_service.py` | Business logic: CRUD, filtering, pagination |
| `server/app/schemas/finance.py` | Pydantic schemas: Create, Update, Response, Filter |
| `server/app/models/transaction.py` | SQLAlchemy model: Transaction table |

## Key Patterns

### Pattern: Service Layer Injection
```python
@router.post("/transactions")
async def create(
    data: TransactionCreate,
    user: UserContext = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    service = FinanceService(db)
    return await service.create_transaction(user.business_id, data)
```

### Pattern: Atomic Transaction
```python
async def create_transaction(self, business_id, data):
    transaction = Transaction(business_id=business_id, **data.model_dump())
    self.db.add(transaction)
    await self.db.commit()
    await self.db.refresh(transaction)
    return transaction
```

### Pattern: Partial Update (PATCH)
```python
async def update_transaction(self, id, business_id, data):
    update_data = data.model_dump(exclude_unset=True)  # only sent fields
    for key, value in update_data.items():
        setattr(transaction, key, value)
```

---

*Created retroactively: 2026-05-17*
