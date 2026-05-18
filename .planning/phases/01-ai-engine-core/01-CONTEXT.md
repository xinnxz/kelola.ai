# Phase 1: AI Engine Core - Context

**Gathered:** 2026-05-18
**Status:** Ready for planning

<domain>
## Phase Boundary

Integrate Gemini API as the core AI engine with function calling tools that read business data (transactions, products, inventory) per business_id. This phase builds the "brain" — the engine itself. Chat UI upgrade, dashboard insights, and streaming are separate phases.

</domain>

<decisions>
## Implementation Decisions

### Gemini SDK Setup
- **D-01:** Use `google-generativeai` Python SDK (official Google package)
- **D-02:** Model: `gemini-2.0-flash` — chosen for speed and cost-effectiveness
- **D-03:** API key loaded from `GEMINI_API_KEY` environment variable via Settings (Pydantic)
- **D-04:** Client initialized as singleton in `ai_engine.py` — lazy init pattern (not module-level)

### Function Calling Architecture
- **D-05:** Tools defined in separate `ai_tools.py` file — clean separation from engine logic
- **D-06:** Each tool function receives `business_id` as mandatory parameter — multi-tenancy enforced at tool level
- **D-07:** Tools use existing service layer (FinanceService, ProductService, InventoryService) — no direct SQL
- **D-08:** Tool return format: JSON-serializable dict, not raw SQLAlchemy objects

### System Prompt Design
- **D-09:** Persona: "Kelola AI — COO virtual yang membantu bisnis owner Indonesia"
- **D-10:** Language: Default Bahasa Indonesia, bisa switch ke English jika user menulis dalam English
- **D-11:** Tone: Profesional tapi friendly, seperti partner bisnis yang kompeten
- **D-12:** System prompt includes current date/time context untuk time-aware responses

### Error Handling
- **D-13:** Missing API key → raise clear ConfigurationError at startup, not runtime
- **D-14:** API timeout → retry once with backoff, then return friendly error message
- **D-15:** Rate limit → return "AI sedang sibuk, coba lagi dalam beberapa detik"
- **D-16:** Invalid response → log error, return generic fallback message

### Claude's Discretion
- Exact retry backoff timing
- Gemini safety settings configuration
- Token limit configuration
- Logging verbosity level

</decisions>

<specifics>
## Specific Ideas

- AI harus bisa menjawab pertanyaan natural seperti "hari ini aku untung berapa?" tanpa user perlu tahu format query
- Function calling harus seamless — user tidak perlu tahu bahwa AI sedang "query database"
- Response harus include angka-angka spesifik, bukan generalisasi ("profit Rp 2.350.000" bukan "profit Anda positif")

</specifics>

<canonical_refs>
## Canonical References

### Existing Services (data layer)
- `server/app/services/finance_service.py` — FinanceService with get_transactions, get_dashboard_summary, aggregation methods
- `server/app/services/product_service.py` — ProductService with get_products, product CRUD
- `server/app/services/inventory_service.py` — InventoryService with get_inventory, stock tracking

### Existing Models (database schema)
- `server/app/models/transaction.py` — Transaction model (amount, type, category, date, business_id)
- `server/app/models/product.py` — Product model (name, price, category, business_id)
- `server/app/models/inventory.py` — Inventory model (product_id, quantity, movements, business_id)

### Configuration
- `server/app/core/config.py` — Settings class (Pydantic) where GEMINI_API_KEY will be added

### Previous GSD docs
- `.planning/PROJECT.md` — Core value, constraints, key decisions
- `.planning/REQUIREMENTS.md` §AI Engine — Requirements AI-01 through AI-05

</canonical_refs>

<code_context>
## Existing Code Insights

### Reusable Assets
- `FinanceService.get_dashboard_summary()` — Returns revenue, expenses, profit, count. Perfect for `get_financial_summary` tool
- `FinanceService.get_transactions()` — Already supports filtering by date range, type. Wrap as tool
- `ProductService.get_products()` — Returns product list with pagination. Wrap as tool
- `InventoryService.get_inventory_items()` — Returns stock with product details. Wrap as tool

### Established Patterns
- **Service layer pattern**: All business logic in `services/` — AI engine should follow same pattern
- **Multi-tenancy**: Every service method takes `business_id` parameter — AI tools must do the same
- **Async/await**: All services are async — AI engine must be async too
- **Pydantic Settings**: Config loaded via `server/app/core/config.py` — add GEMINI_API_KEY there

### Integration Points
- `ai_engine.py` will be called by `chat_service.py` (Phase 2) — design interface now
- `ai_tools.py` calls existing service methods — needs database session access
- Config needs new `GEMINI_API_KEY: str` field in Settings class

</code_context>

<deferred>
## Deferred Ideas

- Streaming AI responses — Phase 2 (chat UI upgrade)
- Caching AI tool results — premature optimization, revisit after Phase 3
- Custom fine-tuning — v2+ feature, not worth complexity now
- Multi-model support (GPT-4, Claude) — Gemini-only for now, abstract later if needed

</deferred>

---

*Phase: 01-ai-engine-core*
*Context gathered: 2026-05-18*
