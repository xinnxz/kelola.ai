---
phase: 01-ai-engine-core
plan: 02
status: complete
completed: 2026-05-18
duration_minutes: ~75
---

# Plan 01-02: Function Calling Tools — SUMMARY

## What Was Built

### `server/app/services/ai_tools.py` (NEW, 266 lines)

**5 function calling tools** yang memungkinkan AI baca data bisnis user real-time:

| Tool | Service Used | Purpose |
|------|--------------|---------|
| `get_transactions` | FinanceService.list_transactions | Daftar transaksi (filter by date, type) |
| `get_financial_summary` | FinanceService.get_financial_summary | Total revenue/expense/profit per period |
| `get_products` | ProductService.list_products | Katalog produk + harga |
| `get_inventory` | InventoryService.list_inventory | Stok + status (low/out/normal) |
| `get_top_products` | FinanceService (aggregated) | Produk terlaris by category |

### Architecture Decisions

1. **Period helper** — `_period_to_dates(period)` mapping: "today" / "this_week" / "this_month" / "last_month" / "this_year" → ISO date strings. AI tidak perlu bikin tanggal manual.
2. **Decimal → float conversion** — semua nilai uang di-convert ke float untuk JSON serialization.
3. **`business_id` enforcement** — setiap executor function menerima `business_id` sebagai param wajib. AI Engine yang inject ini dari JWT, BUKAN dari user input.
4. **TOOL_REGISTRY dict** — mapping `name → executor function` untuk dispatch dynamic.
5. **GEMINI_TOOLS list** — `genai.protos.Tool(function_declarations=[...])` format yang Gemini SDK butuhkan.

## Acceptance Criteria — All PASSED ✅

- [x] 5 tools defined with proper Gemini schema (FunctionDeclaration)
- [x] Each tool accepts `business_id` (multi-tenant enforced)
- [x] Tool executors use existing service layer (NO raw SQL)
- [x] All returns are JSON-serializable dicts (no SQLAlchemy objects leaked)
- [x] `TOOL_REGISTRY` has 5 entries
- [x] `GEMINI_TOOLS` exportable as list

## Verification

```bash
.venv\Scripts\python.exe -c "from app.services.ai_tools import TOOL_REGISTRY, GEMINI_TOOLS; print('Tools:', list(TOOL_REGISTRY.keys()))"
# Output: Tools: ['get_transactions', 'get_financial_summary', 'get_products', 'get_inventory', 'get_top_products'] ✅
```

## Files Changed

| File | Change |
|------|--------|
| `server/app/services/ai_tools.py` | NEW (266 lines) |

## Notes / Trade-offs

- `get_top_products` is **approximate** — aggregates by transaction category/description, bukan dari relasi product-transaction yang explicit. Cukup baik untuk Phase 1 demo. Bisa di-improve kalau ada transaction-line-item table di future phase.
- Setiap tool execution di-log dengan `logger.info(f"🔧 Tool: {fc.name}(...)")` — untuk debugging & cost monitoring.

## Next Plan
- 01-03: Wire AI Engine + Tools + Chat API endpoint
