# Phase 01 Context: Foundation — Implementation Decisions

> **Status:** ✅ Complete — Documented retroactively on 2026-05-17
> 
> Dokumen ini mencatat KEPUTUSAN IMPLEMENTASI yang dibuat selama Phase 01, bukan apa yang harus dibuat (itu di SPEC.md).

---

## Architecture Decision Records

### ADR-01: Supabase sebagai Auth Provider

**Context:** Perlu memilih auth system yang managed, support JWT, dan punya social login.

**Decision:** Gunakan Supabase Auth sebagai satu-satunya auth provider.

**Rationale:**
- Managed service — tidak perlu maintain auth server sendiri
- Native PostgreSQL (sama dengan database utama)
- Built-in JWT verification
- Social login (Google, GitHub) out of the box
- Free tier sangat generous (50K MAU)

**Consequences:**
- ✅ Zero auth maintenance
- ✅ Standardized JWT format
- ⚠️ Vendor lock-in untuk auth (tapi JWT standard bisa migrasi)

### ADR-02: UserContext Typed Model

**Context:** Auth dependency bisa return raw dict atau typed model.

**Decision:** Return typed Pydantic model `UserContext` dari auth dependency.

**Rationale:**
- Type safety di semua endpoint
- IDE autocomplete untuk business_id, user_id, email
- Mudah di-extend (tambah role, permissions, dll)
- Pydantic validation otomatis

**Implementation:**
```python
class UserContext(BaseModel):
    user_id: str
    email: str | None
    business_id: UUID
```

### ADR-03: 3-Layer Architecture

**Context:** Perlu memilih pattern untuk memisahkan concerns.

**Decision:** Strict 3-layer: API (router) → Service (business logic) → Model (data).

**Rationale:**
- API layer: hanya handle HTTP request/response, validation
- Service layer: business logic, database transactions
- Model layer: schema definition, relationships
- Memudahkan unit testing (mock service, test API)

**Consequences:**
- ✅ Clean separation of concerns
- ✅ Testable (mock di setiap layer)
- ⚠️ Sedikit lebih verbose dibanding monolithic

### ADR-04: Dev Bypass untuk Local Development

**Context:** Tidak semua developer punya Supabase credentials untuk development lokal.

**Decision:** Tambahkan `DEV_BYPASS_AUTH=true` yang skip JWT verification dan return mock UserContext.

**Rationale:**
- Mempercepat development cycle
- Memungkinkan testing tanpa internet
- Disabled by default di production

**Guard rails:**
- Hanya aktif jika `ENVIRONMENT != production`
- Log warning saat bypass aktif

---

## File Map

| File | Responsibility |
|------|---------------|
| `server/app/core/security.py` | JWT verification, UserContext creation, dev bypass |
| `server/app/core/config.py` | Supabase config (URL, ANON_KEY, JWT_SECRET) |
| `server/app/core/dependencies.py` | Database session + auth dependency injection |
| `server/app/schemas/auth.py` | UserContext Pydantic model |
| `server/app/models/*.py` | SQLAlchemy model definitions |
| `server/app/core/database.py` | Database engine + session factory |

## Key Patterns

### Pattern: Auth Dependency Injection
```python
@router.get("/protected")
async def endpoint(user: UserContext = Depends(get_current_user)):
    # user.business_id guaranteed to be present
    # all queries MUST filter by user.business_id
```

### Pattern: Multi-Tenancy Enforcement
```python
# EVERY query in service layer
query = select(Model).where(Model.business_id == business_id)
# NEVER expose raw model IDs without business_id check
```

---

*Created retroactively: 2026-05-17*
