---
phase: 02-ai-chat-intelligence
plan: 03
status: complete
completed: 2026-05-18
duration_minutes: ~85
---

# Plan 02-03: Conversation Sidebar + Suggested Questions — SUMMARY

## What Was Built

### Backend (Plan 02-03 Part A)

#### 1. `AIEngine.generate_suggestions()` — server/app/services/ai_engine.py (+72 line)

Method baru di class `AIEngine`:
```python
async def generate_suggestions(
    self,
    last_user_message: str,
    last_ai_response: str,
) -> list[str]
```

- Single-turn AI call (TIDAK pakai tools, max 300 tokens, temperature 0.6)
- Pakai `response_mime_type="application/json"` → Gemini langsung output JSON valid
- Parse JSON, ambil 3 strings pertama, truncate 120 char masing-masing
- Fallback `_fallback_suggestions()` (generic 3 questions) kalau:
  - API key missing (AIConfigError)
  - JSON parse error
  - List length < 3
  - Any other exception

#### 2. `POST /api/chat/suggestions` — server/app/api/chat.py (+72 line)

Endpoint baru:
- Request: `{conversation_id: UUID}`
- Response: `{suggestions: list[str]}` (0 atau 3 items)
- Flow: load conversation history → find last user msg + last AI msg → pass ke `ai_engine.generate_suggestions()`
- **NEVER raises** — feature opsional, AI failure tidak boleh break chat UX. Selalu return `SuggestionsResponse`.
- Auth: `require_business` (business_id dari JWT)

### Frontend (Plan 02-03 Part B & C)

#### 3. `useSuggestions(conversationId)` hook — useChat.ts (+18 line)

TanStack Query hook:
- Enabled only kalau `conversationId` truthy
- Cache 5 menit `staleTime`
- `retry: 0` (sekali fail, tidak retry — keep cheap)
- Auto-disabled saat streaming (caller pass `null` saat `streaming.streaming === true`)

#### 4. `SuggestedQuestions` component — client/src/components/chat/SuggestedQuestions.tsx (NEW, 67 line)

- Render kalau `suggestions.length > 0`, else `return null`
- 3 chips dengan sparkle icon "Saran:" label di depan
- Klik chip → call `onPick(question)` → parent submitMessage
- Hover state: border + text jadi primary color
- `disabled` prop untuk disable saat streaming

#### 5. `ConversationSidebar` component — client/src/components/chat/ConversationSidebar.tsx (NEW, 230 line)

- Pakai existing `useConversations()` (sudah ada dari Plan 01-03) — no new backend endpoint
- Header: "Percakapan" + close button (mobile)
- "+ Chat Baru" button → `onSelect(null)`, highlighted kalau no conversation active
- Scrollable list of `ConversationItem`:
  - First message preview (truncated, ellipsis)
  - Relative time via `date-fns/formatDistanceToNow` locale Indonesian ("5 menit yang lalu")
  - Message count
  - Trash icon on hover → confirm dialog → `useDeleteConversation()`
- Active state: primary-light background + primary border + bold text
- Delete active conversation → auto-reset ke null (mulai chat baru)

#### 6. Chat page integration

**Layout perubahan:**
- Container outermost dari `flex-column` jadi `flex-row` (sidebar + main panel)
- Header chat: hapus tombol "+ Chat Baru" lama (sekarang di sidebar) → tambah toggle sidebar button (`PanelLeft` icon)
- `submitMessage(raw)` helper refactor — bisa dipanggil dari form submit ATAU suggestion chip
- `useSuggestions(!streaming.streaming ? conversationId : null)` — auto-disable saat stream aktif
- `showSuggestions` computed: not streaming + last history msg adalah assistant + suggestions array non-empty
- `<SuggestedQuestions>` rendered SETELAH history map, SEBELUM streaming/error UI
- `sidebarOpen` state untuk mobile toggle (default true)

## Acceptance Criteria — All PASSED ✓

- [x] `POST /api/chat/suggestions` registered (verified — 7 routes total: `/`, `/stream`, `/suggestions`, `/messages`, conversations…)
- [x] `AIEngine.generate_suggestions` adalah coroutine function (verified)
- [x] Fallback returns 3 generic suggestions (verified)
- [x] `useSuggestions` hook hanya enabled saat conversationId truthy & not streaming
- [x] `SuggestedQuestions` returns null kalau suggestions empty
- [x] Klik chip → `submitMessage` dengan question text → auto-send
- [x] `ConversationSidebar` render list dari `useConversations`
- [x] Klik conversation → load history; klik trash → confirm → delete
- [x] Active state highlighted; delete active → reset ke null
- [x] Sidebar toggle button di header chat (mobile/desktop friendly)
- [x] TypeScript: zero errors (`npx tsc --noEmit` clean)
- [x] Linter: zero errors di 10 files

## Files Changed

| File | Lines | Change |
|------|-------|--------|
| `server/app/services/ai_engine.py` | +72 | `generate_suggestions()` + `_fallback_suggestions()` |
| `server/app/api/chat.py` | +72 | `POST /suggestions` endpoint + SuggestionsRequest/Response schemas |
| `client/src/hooks/useChat.ts` | +18 | `useSuggestions` hook |
| `client/src/components/chat/SuggestedQuestions.tsx` | NEW 67 | Follow-up chips component |
| `client/src/components/chat/ConversationSidebar.tsx` | NEW 230 | Multi-thread sidebar |
| `client/src/app/(dashboard)/chat/page.tsx` | refactor | Layout flex-row, sidebar+toggle, submitMessage helper, render SuggestedQuestions |

## Verification

```bash
# Backend
python -c "import inspect; from app.services.ai_engine import AIEngine; assert inspect.iscoroutinefunction(AIEngine.generate_suggestions)"
# OK

# Frontend
cd client && npx tsc --noEmit  # exit 0
# No errors
```

## End-to-End UX Flow

```
[User buka /chat]
  ↓
ConversationSidebar fetch /chat/conversations → list rendered (atau empty state)
  ↓
[User klik existing conversation]
  ↓
setConversationId(id) → useChatHistory fetch → bubbles rendered
useSuggestions fetch (last user + last AI dari history) → 3 chips muncul
  ↓
[User klik suggestion chip "Apa pengeluaran terbesar?"]
  ↓
submitMessage("Apa pengeluaran terbesar?") → streaming starts
streamingBubble + tool chips muncul → done → bubble final muncul
useSuggestions invalidated → fetch ulang → chips baru muncul
  ↓
[User klik trash di conversation lain di sidebar]
  ↓
confirm → useDeleteConversation → sidebar item hilang
```

## Phase 2 Closure

Plan 02-03 menutup Phase 2 — semua 5 CHAT requirements satisfied. Lihat `02-PHASE-SUMMARY.md`.

## Next

- Wave 3 Phase 3 (03-03) berjalan paralel dengan ini (selesai juga)
- Phase 4 (Daily Briefing) bisa dimulai — depends Phase 3 (done)
