---
phase: 02-ai-chat-intelligence
plan: 02
status: complete
completed: 2026-05-18
duration_minutes: ~75
---

# Plan 02-02: Frontend Streaming Consumer — SUMMARY

## What Was Built

### 1. `useStreamingMessage()` hook (client/src/hooks/useChat.ts, +180 line)

Native `fetch + ReadableStream + TextDecoder` SSE consumer — **no new dependency** added.

**Return shape:**
```typescript
{
  streaming: boolean;          // true selama stream aktif
  streamedText: string;         // text accumulated dari token events
  toolCalls: string[];          // tool names yang sedang di-execute
  error: string | null;         // error message kalau ada
  send: (params) => Promise<{conversation_id, full_text} | null>;
  reset: () => void;
}
```

**Implementation highlights:**
- Auth: ambil JWT dari `supabase.auth.getSession()` (sama pattern dengan axios interceptor)
- SSE parser: split buffer by `\n\n`, parse JSON setelah `data:` prefix, handle trailing incomplete chunks
- Race condition guard: `activeCallId` ref untuk abandon stale streams kalau user submit ulang cepat
- Event dispatch via switch:
  - `start` → capture `conversation_id`
  - `token` → `setStreamedText(prev => prev + content)` (functional setState, avoid stale closure)
  - `tool_call` → append unique tool name ke `toolCalls`
  - `tool_result` → noop (Phase 2.3 bisa pakai untuk error indicator)
  - `done` → capture final text + invalidate React Query cache → terminate
  - `error` → set error state → terminate
- Cleanup di `finally`: `setStreaming(false)` hanya kalau call ini masih aktif

**Cache invalidation onDone:**
```typescript
queryClient.invalidateQueries({ queryKey: ["chat-history", conversationId] });
queryClient.invalidateQueries({ queryKey: ["chat-conversations"] });
```
→ `useChatHistory` re-fetch otomatis → in-flight bubble hilang, bubble final (with markdown) muncul dari DB.

### 2. Chat page refactor (client/src/app/(dashboard)/chat/page.tsx)

**Diff utama:**
- `useSendMessage` → `useStreamingMessage`
- Submit disabled saat `streaming.streaming` (bukan `sendMutation.isPending`)
- Auto-scroll dependency: tambah `streaming.streamedText` + `streaming.toolCalls`
- Render pipeline:
  1. History messages (real bubbles dari DB, dengan markdown)
  2. Optimistic user bubble (kalau ada `pendingUserMessage`)
  3. Tool call chips — saat `streaming.streaming && toolCalls.length > 0`
  4. Either `<StreamingBubble>` (text muncul) atau `<TypingIndicator>` (sebelum token pertama)
  5. Error UI kalau `streaming.error`

**Komponen baru: `StreamingBubble`**
- Plain text + blinking cursor (CSS `@keyframes blink`)
- TIDAK render markdown (markdown reserved untuk final message dari DB)
- Style identik dengan AI bubble normal supaya transition smooth

**Tool call chips:**
- Label mapping `TOOL_LABELS` → user-friendly Indonesian:
  - `get_financial_summary` → "Menganalisis ringkasan keuangan"
  - `get_inventory` → "Mengecek stok inventori"
  - dst.
- Styling: gradient pill + pulsing animation (`@keyframes chipPulse`)
- Posisi: di atas streaming bubble, indent 42px (align dengan bubble content)

## Acceptance Criteria — All PASSED ✓

- [x] `useStreamingMessage` exported dari `useChat.ts`
- [x] Native fetch + ReadableStream (zero new dependency)
- [x] SSE parser handle `\n\n` separator + trailing buffer
- [x] Returns `{streaming, streamedText, toolCalls, error, send, reset}`
- [x] Cache invalidated on done → useChatHistory refetches
- [x] Chat page renders streaming text token-by-token (in-flight bubble)
- [x] Tool call chips visible saat AI execute function
- [x] Error UI muncul dengan message dari backend
- [x] Submit button disabled saat streaming
- [x] No regression: history bubbles tetap render dengan markdown setelah stream done
- [x] TypeScript: zero errors (`npx tsc --noEmit` clean)
- [x] ESLint: zero errors (`ReadLints` clean)

## Files Changed

| File | Lines | Change |
|------|-------|--------|
| `client/src/hooks/useChat.ts` | +180 | New `useStreamingMessage` hook + StreamEvent types + getApiBase helper |
| `client/src/app/(dashboard)/chat/page.tsx` | ~+50 net | Replace useSendMessage→useStreamingMessage, add StreamingBubble, tool chips, error UI, CSS keyframes (blink + chipPulse) |

## End-to-End Flow Verified

```
User klik Send
  ↓
1. setPendingUserMessage(message)        ← user bubble muncul instant (optimistic)
2. streaming.send({message, conv_id})    ← POST /api/chat/stream
   ↓
3. SSE start event                       ← conversation_id captured
4. SSE tool_call event                   ← Chip "Menganalisis..." muncul
5. SSE token events (banyak)             ← StreamingBubble teks tumbuh
6. SSE done event                        ← Cache invalidated
   ↓
7. useChatHistory refetches              ← Bubble final dengan markdown muncul
8. streaming.streaming = false           ← In-flight bubble hilang, input enabled lagi
```

## Verification

```bash
# TypeScript
cd client && npx tsc --noEmit
# Exit 0, no output ✓

# Linter
ReadLints on useChat.ts + chat/page.tsx
# No linter errors found ✓
```

## Notes / Design Decisions

- **No `EventSource` API** karena perlu POST body — EventSource hanya GET. Native `fetch + body.getReader()` adalah pendekatan paling clean tanpa lib eksternal.
- **Markdown ditunda sampai final** (bukan parsed per-token) untuk avoid jitter saat ReactMarkdown re-render setiap update — penalty performa cukup besar di mobile. Plain text + cursor saat streaming, markdown saat final = best UX.
- **`activeCallId` ref pattern** mencegah race condition: user submit, klik submit lagi cepat → stale call tidak boleh override state call baru.
- **No streaming = no markdown loss** karena setelah `done`, history refetch dan bubble final di-render dengan ReactMarkdown seperti biasa.
- **Tool chip labels manual mapping** lebih ramah user daripada nama function technical. Kalau Phase 4+ tambah tool baru, perlu update `TOOL_LABELS` dict.

## Known Limitations (deferred ke Phase 2.3)

- Tidak ada **stop generation** button (cancel mid-stream)
- Tool call chip tidak hilang setelah tool selesai (cuma jadi gradient pulse) — UX cosmetic, OK untuk Phase 2.2
- Belum ada **suggested follow-up questions** setelah AI response (Plan 02-03)
- Conversation sidebar belum dibangun (Plan 02-03)

## Next Plan

- **02-03**: Conversation sidebar + suggested follow-up questions (close Phase 2)
