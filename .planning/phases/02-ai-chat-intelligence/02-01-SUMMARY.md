---
phase: 02-ai-chat-intelligence
plan: 01
status: complete
completed: 2026-05-18
duration_minutes: ~50
---

# Plan 02-01: Backend Streaming (SSE) — SUMMARY

## What Was Built

### 1. `AIEngine.chat_stream()` — async generator (server/app/services/ai_engine.py)

Method baru pada class `AIEngine` yang yield events sebagai dict:

| Event type | Payload | Kapan |
|------------|---------|-------|
| `token` | `{content: "..."}` | Setiap text token chunk dari Gemini |
| `tool_call` | `{name: "..."}` | Sebelum AI execute function calling tool |
| `tool_result` | `{name, ok: bool}` | Setelah tool selesai (success/fail) |
| `done` | `{full_text, metadata: {model, iterations}}` | Stream selesai sukses |
| `error` | `{detail: "..."}` | Terminal error |

**Implementation highlights:**
- Inner loop iterate `chunk in response_stream` (Gemini SDK `stream=True`)
- Outer loop max 5 iterations untuk handle multi-turn function calling
- `business_id` di-INJECT ke setiap tool call args (multi-tenancy enforced)
- Errors di-yield sebagai event (bukan raise), jadi caller dapat handle SSE-friendly
- Type hint: `AsyncIterator[dict]`

### 2. `POST /api/chat/stream` — SSE endpoint (server/app/api/chat.py)

Endpoint baru dengan `StreamingResponse(media_type="text/event-stream")`.

**Flow lengkap:**
1. Resolve `conversation_id` (baru atau existing)
2. Simpan **user message DULU** (sebelum stream) — kalau koneksi putus, user msg tetap tersimpan
3. Load chat history (skip pesan user terbaru)
4. `event_generator()` consume `ai_engine.chat_stream()` → convert ke SSE wire format `data: <json>\n\n`
5. Saat event `done`: simpan AI message ke DB dengan `metadata.streamed=True` + `latency_ms` + `iterations`
6. Augment `done` event dengan `conversation_id` sebelum kirim ke client
7. Fallback `done` event kalau generator selesai tanpa terminal event

**Response headers untuk production:**
- `Cache-Control: no-cache`
- `X-Accel-Buffering: no` (disable nginx/proxy buffering)
- `Connection: keep-alive`

**Backward compat:** endpoint `POST /api/chat/` (non-streaming) **tetap berfungsi** untuk batch use cases.

## Acceptance Criteria — All PASSED ✓

- [x] `chat_stream` adalah `inspect.isasyncgenfunction` (verified)
- [x] Route `/stream` terdaftar di chat router (verified — total 6 routes: `/`, `/stream`, `/messages`, `/conversations`, dst)
- [x] User message saved BEFORE stream starts
- [x] AI message saved on `done` event dengan `metadata.streamed=True`
- [x] Error events sent via SSE (tidak HTTP error mid-stream)
- [x] Multi-tenancy: `business_id` dari JWT, di-inject ke setiap tool call

## Files Changed

| File | Lines | Change |
|------|-------|--------|
| `server/app/services/ai_engine.py` | +146 | New method `chat_stream` + import `AsyncIterator` |
| `server/app/api/chat.py` | +160 | New `/stream` endpoint + `_sse_pack` helper + import `StreamingResponse, json` |

## Verification

```bash
PYTHONIOENCODING=utf-8 python -c "
import inspect
from app.services.ai_engine import AIEngine
from app.api import chat
assert inspect.isasyncgenfunction(AIEngine.chat_stream)
assert '/stream' in [r.path for r in chat.router.routes]
print('OK')
"
# Output: OK ✓
```

## SSE Event Specification (for FE consumer in 02-02)

```
data: {"type":"start","conversation_id":"<uuid>"}

data: {"type":"token","content":"Bulan "}

data: {"type":"token","content":"ini "}

data: {"type":"tool_call","name":"get_financial_summary"}

data: {"type":"tool_result","name":"get_financial_summary","ok":true}

data: {"type":"token","content":"profit "}

data: {"type":"done","full_text":"Bulan ini profit Anda Rp...","conversation_id":"<uuid>","metadata":{"model":"gemini-2.0-flash","latency_ms":2340,"iterations":2}}
```

## Notes / Design Decisions

- **Outer-loop pattern untuk multi-turn function calling**: tiap turn punya streaming, jika ada `function_call` di chunks → kumpulkan → execute → feed kembali sebagai `next_message` di iteration berikutnya. Max 5 iterations cegah runaway loops.
- **Tool execution TIDAK di-stream** — execute sync di event loop, hasil di-feed sebagai `Part(function_response=...)` ke turn berikutnya. Ini sesuai pattern Gemini SDK.
- **Persist AI msg saat `done`** (bukan inkremental tiap token) — kalau koneksi putus mid-stream, AI msg tidak tersimpan (acceptable trade-off untuk Phase 2).
- **`X-Accel-Buffering: no` header** krusial untuk Railway/nginx production — tanpa ini, proxy buffer semua tokens sampai response selesai (defeats streaming).

## Next Plan
- **02-02**: Frontend streaming consumer (`useStreamingMessage` hook + chat page refactor)
- **02-03**: Conversation sidebar + suggested follow-up questions
