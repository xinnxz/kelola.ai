---
phase: 03-financial-intelligence
plan: 01
status: complete
completed: 2026-05-18
duration_minutes: ~85
---

# Plan 03-01: InsightService — SUMMARY

## What Was Built

### 1. Pydantic Schemas (server/app/schemas/insight.py)

**6 models** untuk insight response payload:

| Schema | Purpose |
|--------|---------|
| `TrendInsight` | direction (up/down/flat) + change_pct + current/previous values + narrative |
| `ExpenseCategoryItem` | category, amount, share_pct |
| `TopExpensesInsight` | items + narrative |
| `HealthScoreBreakdown` | 4 komponen 0-100 (profit_margin, growth, expense_control, cash) |
| `HealthScoreInsight` | score 0-100 + label + breakdown + narrative |
| `RecommendationInsight` | title + narrative + optional action_label + action_chat_prompt |
| `InsightsBundle` | bundle 4 insight types |
| `InsightsResponse` | top-level: generated_at, period, from_cache, insights |

### 2. InsightService (server/app/services/insight_service.py — 535 lines)

**3 layer arsitektur:**

#### Layer A — Calculation (deterministic, testable)
- `_period_dates(period)` / `_prev_period_dates(period)` — date range untuk this_month/last_month/this_year + previous
- `has_data(db, business_id)` — quick existence check (COUNT > 0)
- `_calc_top_expenses(db, business_id, start, end, top_n)` — SQL GROUP BY category ORDER BY SUM DESC, hitung share_pct
- `_calc_trend(curr, prev) → dict` — direction + change_pct, handle div-zero (prev_profit ~0)
- `_calc_health_score(curr, prev, top_exp_total) → dict` — formula tertimbang:

  | Komponen | Bobot | Mapping |
  |----------|-------|---------|
  | profit_margin | 40% | margin*2 (50% margin → 100) |
  | revenue_growth | 30% | (growth_pct + 50), clamp 0-100 |
  | expense_control | 20% | 100 - ((exp_change+10)/60 * 100), clamp |
  | cash_position | 10% | profit/curr_exp * 100, clamp |

  Score → label mapping: <30 Bahaya / <50 Hati-hati / <70 Cukup / <85 Sehat / ≥85 Sangat Sehat

- `_pick_recommendation(trend, top_exp, health) → dict` — rule-based picker:
  - score < 50 → "Kendalikan Pengeluaran"
  - top_expense share > 35% → "Pengeluaran Terkonsentrasi"
  - direction=up & change_pct > 20 → "Momentum Positif"
  - direction=down → "Profit Menurun"
  - default → "Pertahankan Kinerja"

#### Layer B — AI Narrative (Gemini)
- `_build_narrative_model()` — fresh model TANPA tools (faster, cheaper), temperature 0.55, max_tokens 220
- 4 narrate methods (`_narrate_trend`, `_narrate_top_expenses`, `_narrate_health`, `_narrate_recommendation`)
- 4 fallback methods (template strings dengan angka) — dipakai kalau AI gagal
- Prompt template per insight: include angka spesifik + instruksi "max N kata, Bahasa Indonesia, HANYA narasi"

#### Layer C — Cache (in-memory)
- Class-level dict `_cache: dict[str, tuple[expires_at, InsightsBundle]]`
- TTL 1 jam (`_CACHE_TTL_SECONDS = 3600`)
- Key: `f"{business_id}:{period}"` (multi-tenancy enforced)
- `invalidate(business_id)` — clear semua entries untuk business tertentu

### 3. Public API — `generate_all()`

```python
@classmethod
async def generate_all(
    cls, db, business_id, period="this_month", use_cache=True,
) -> tuple[InsightsBundle, bool]:  # (bundle, from_cache)
```

**Internal flow:**
1. Cache hit check → return early kalau cached
2. `asyncio.gather()` parallel: curr_summary + prev_summary + top_expenses (3 DB queries)
3. Deterministic compute: trend + health + recommendation (no I/O)
4. `asyncio.gather()` parallel: 4 AI narratives concurrent (total wall-time = 1 AI call)
5. Build `InsightsBundle`, cache, return

### 4. Empty State

`empty_state_bundle()` — placeholder InsightsBundle untuk business yang belum punya transaksi. Score netral 50 "Cukup", narrative edukatif ("Tambah transaksi pertama Anda...").

## Acceptance Criteria — All PASSED ✓

- [x] `InsightService.generate_all` adalah coroutine function (verified)
- [x] 5 calculation helpers exist (verified via hasattr)
- [x] `_CACHE_TTL_SECONDS == 3600` (verified)
- [x] `_calc_trend(curr=4M, prev=3M)` → direction="up", change_pct=33.3% (verified)
- [x] `_calc_health_score()` returns valid score (verified: 71 = "Sehat" untuk test case)
- [x] `empty_state_bundle()` returns valid InsightsBundle dengan score 50 "Cukup"
- [x] AI failures handled gracefully — fallback ke template strings dengan angka
- [x] Multi-tenancy: cache key include business_id

## Files Created

| File | Lines | Purpose |
|------|-------|---------|
| `server/app/schemas/insight.py` | 152 | Pydantic schemas untuk insight payload |
| `server/app/services/insight_service.py` | 535 | Core insight orchestrator |

## Verification

```bash
PYTHONIOENCODING=utf-8 python -c "
from app.services.insight_service import InsightService
import inspect
assert inspect.iscoroutinefunction(InsightService.generate_all)

# Trend test: profit 3M→4M = +33.3% = up
class S:
  def __init__(s, r,e,p):
    from decimal import Decimal
    s.total_revenue=Decimal(str(r));s.total_expense=Decimal(str(e));s.profit=Decimal(str(p))
t = InsightService._calc_trend(S(10_000_000,6_000_000,4_000_000), S(8_000_000,5_000_000,3_000_000))
assert t['direction']=='up' and abs(t['change_pct']-33.3)<0.1
print('Trend test PASS:', t)

h = InsightService._calc_health_score(S(10_000_000,6_000_000,4_000_000), S(8_000_000,5_000_000,3_000_000), 1_000_000)
assert 0<=h['score']<=100 and h['label'] in ('Bahaya','Hati-hati','Cukup','Sehat','Sangat Sehat')
print('Health test PASS:', h['score'], h['label'])
"
# Output:
# Trend test PASS: {'direction': 'up', 'change_pct': 33.3, ...}
# Health test PASS: 71 Sehat
```

## Design Decisions / Trade-offs

- **In-memory cache** (bukan Redis): cocok untuk single-instance MVP. Restart server = cache hilang (acceptable, warm-up minimal karena cold path < 8 detik). Pindah ke Redis di Phase 5+.
- **Calculation di Python, narrative di AI**: skor deterministik & testable; AI cuma "menerjemahkan" angka ke kalimat. Menghindari AI hallucination angka.
- **Parallel narrative gen** via `asyncio.gather`: total wall-time setara 1 AI call (~2-3 detik), bukan 4x sekuensial.
- **Fallback templates per insight**: kalau AI gagal (rate limit / config error), insight TETAP muncul dengan angka spesifik — UI tidak pernah kosong.
- **Rule-based recommendation picker**: simple, predictable, no hallucination. AI cuma polish kalimat dari "_seed" string.

## Edge Cases Handled

- `prev_profit ~ 0` (new business, no history) → change_pct = 100% (up) atau 0% (flat), tidak division error
- `prev_rev = 0` → growth = 50 (neutral) untuk bisnis baru
- `curr_exp = 0` → cash_position = 100 (no expense = healthy)
- `top_expenses_total = 0` → share_pct = 0 untuk semua items
- AI rate limit / config error → fallback template strings (never raise)
- Decimal type dari SQLAlchemy → converted to float via `_to_float()` helper

## Next Plan

- **03-02**: API endpoints — `GET /api/insights/`, `POST /api/insights/refresh` + register router di main.py
- **03-03**: Dashboard `AIInsightSection` (4-card grid) + `AIInsightCard` reusable component + integrate ke dashboard page
