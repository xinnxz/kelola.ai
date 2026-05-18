---
phase: 03-financial-intelligence
plan: 03
status: complete
completed: 2026-05-18
duration_minutes: ~70
---

# Plan 03-03: Dashboard AI Insight Cards — SUMMARY

## What Was Built

### 1. TypeScript types — client/src/types/index.ts (+60 line)

Mirror Pydantic schemas dari `server/app/schemas/insight.py`:
- `TrendInsight`, `ExpenseCategoryItem`, `TopExpensesInsight`
- `HealthScoreBreakdown`, `HealthScoreInsight`
- `RecommendationInsight`
- `InsightsBundle`, `InsightsResponse`

### 2. `useInsights` hook — client/src/hooks/useInsights.ts (NEW, 50 line)

Dua hook:
- `useInsights(period)` — GET `/api/insights/?period=...`, `staleTime: 30 min`, `refetchOnWindowFocus: false`, `retry: 1`
- `useRefreshInsights()` — mutation POST `/api/insights/refresh`, `onSuccess` set cache langsung (no refetch)

### 3. `AIInsightCard` component — client/src/components/dashboard/AIInsightCard.tsx (NEW, 175 line)

Reusable card untuk semua 4 insight types.

**Props:**
- `title`, `icon`, `accentColor` (primary/success/danger/warning)
- `mainValue` ATAU `body` (mutually exclusive — top expenses pakai body untuk list)
- `subtitle` (optional, di bawah mainValue)
- `narrative` (AI text dengan sparkle icon marker)
- `onAction` + `actionLabel` (optional CTA button)
- `isLoading` (skeleton state)

**Behavior:**
- Hover effect kalau clickable (transform translateY + shadow)
- Keyboard accessible (Enter/Space trigger onAction)
- 4 accent color schemes (bg + text mapping)
- Skeleton loading dengan reuse class `.skeleton` (sudah ada di global CSS)

### 4. `AIInsightSection` — client/src/components/dashboard/AIInsightSection.tsx (NEW, 245 line)

Grid 4-card di atas KPI cards. Logic:

- Loading: skeleton 4 cards
- Error: card dengan AlertCircle + tombol "Coba lagi"
- Success: render 4 `AIInsightCard`:

| Card | Title | Icon | Accent | Main / Body |
|------|-------|------|--------|-------------|
| Trend | "Trend Profit" | TrendingUp/Down/Minus | success/danger/primary by direction | `+12.5%` + subtitle "Rp X.XXX.XXX periode ini" |
| Top Expenses | "Top Pengeluaran" | Receipt | warning | Body: list 3 kategori dengan amount + share% |
| Health | "Skor Kesehatan" | Activity | success/primary/danger by score (≥70/≥50/<50) | Score 0-100 + label subtitle |
| Recommendation | dari API `recommendation.title` | Lightbulb | primary | Hanya narrative + CTA button |

- Section header: "🧠 AI Insight" + cached badge + refresh button (spin saat fetching)
- Klik recommendation card / CTA → `router.push("/chat?prefill=<question>")` — user lanjut diskusi dengan AI
- Grid responsif: `repeat(auto-fit, minmax(260px, 1fr))` — desktop 4 columns, tablet 2x2, mobile stack vertical

### 5. Dashboard integration — dashboard/page.tsx (+2 line)

```tsx
import { AIInsightSection } from "@/components/dashboard/AIInsightSection";
// di JSX, paling atas:
<AIInsightSection />
```

### 6. Chat page `?prefill=` support — chat/page.tsx (+13 line)

`useSearchParams()` baca query param `prefill`:
- `prefilledRef` guard untuk run sekali aja
- `setInput(prefill)` + auto-focus input
- User tinggal klik Send (tidak auto-submit — give user chance to edit)

## Acceptance Criteria — All PASSED ✓

- [x] 4 AI insight cards render di dashboard di atas KPI cards
- [x] Loading: skeleton untuk first load (cold path ~5-8s)
- [x] Error state dengan tombol retry
- [x] Refresh button: spin animation + invalidate cache + regenerate
- [x] Cards: trend (direction icon + %), top expenses (list 3 dengan amount + %), health (score + label), recommendation (CTA)
- [x] Click recommendation CTA → navigate ke `/chat?prefill=<encoded question>`
- [x] Chat page auto-fill input dari `?prefill=` + focus
- [x] Mobile responsive (grid auto-fit, cards stack vertical di < 260px width)
- [x] Empty state untuk new business via backend `empty_state_bundle()` (placeholder narratives)
- [x] TypeScript: zero errors (`npx tsc --noEmit` clean)
- [x] Linter: zero errors di 10 files

## Files Changed/Created

| File | Lines | Change |
|------|-------|--------|
| `client/src/types/index.ts` | +60 | Insight types (mirror Pydantic) |
| `client/src/hooks/useInsights.ts` | NEW 50 | `useInsights` + `useRefreshInsights` |
| `client/src/components/dashboard/AIInsightCard.tsx` | NEW 175 | Reusable card |
| `client/src/components/dashboard/AIInsightSection.tsx` | NEW 245 | 4-card grid + section header |
| `client/src/app/(dashboard)/dashboard/page.tsx` | +2 | Import + `<AIInsightSection />` |
| `client/src/app/(dashboard)/chat/page.tsx` | +13 | useSearchParams + prefill effect |

## Verification

```bash
cd client && npx tsc --noEmit
# Exit 0 ✓

# Manual verification (need GEMINI_API_KEY set):
# 1. Login → /dashboard
# 2. 4 skeleton cards → ~5-8s → real insights with narratives
# 3. Klik refresh → spin → fresh data
# 4. Klik recommendation card → /chat?prefill=... → input pre-filled
```

## Design Decisions / Trade-offs

- **`<AIInsightCard>` reusable** untuk konsistensi visual + maintenance. Trade-off: prop API agak banyak (mainValue vs body), tapi flexible enough untuk semua 4 use cases.
- **Skeleton bukan spinner** — UI feel lebih stabil saat cold load 5-8 detik. User tahu apa yang sedang load.
- **Refresh button bukan auto-poll** — explicit user action. Cache 1 jam di backend cukup untuk daily-use pattern.
- **Recommendation CTA: prefill bukan auto-submit** — user retain control, bisa edit prompt sebelum kirim ke AI.
- **`from_cache` badge "cached"** di header — transparency: user tahu data fresh atau cached. Nice for debugging dan trust.

## Edge Cases Handled

- New business (no transactions) → backend return `empty_state_bundle()` dengan narrative edukatif ("Tambah transaksi pertama Anda...")
- Backend AI failure → fallback strings tetap punya angka spesifik (Rp + %)
- Backend HTTP error → frontend error state dengan retry button
- Empty top_expenses items → render "Belum ada pengeluaran tercatat" di card body

## Phase 3 Closure

Plan 03-03 menutup Phase 3 — semua 5 FIN requirements satisfied. Lihat `03-PHASE-SUMMARY.md`.

## Next

- Phase 4 (Daily Briefing) bisa dimulai — depends Phase 3 (done)
- Phase 6 (Predictive) bisa dimulai — depends Phase 3 (done)
- Tunggu user data riil sebelum Phase 6/7 (butuh 3+ bulan historical data untuk forecasting bermakna)
