# Phase 2: AI Chat Intelligence - Context

**Gathered:** 2026-05-18
**Status:** Ready for planning

<domain>
## Phase Boundary

Phase 1 sudah memberikan kemampuan AI menjawab pertanyaan bisnis user via Gemini + Function Calling. Phase 2 fokus pada **UX layer**: bagaimana jawaban itu didelivery dengan rasa "alive" — streaming token-by-token, conversation history yang dapat dieksplor, dan suggested follow-up questions.

Phase 2 TIDAK menambah kapabilitas AI baru (no new tools, no new prompts). Tujuannya membuat chat existing terasa **professional dan responsive** seperti ChatGPT/Claude — bukan request-response yang nunggu 5 detik.

</domain>

<decisions>
## Implementation Decisions

### Streaming Architecture
- **D-01:** Server-Sent Events (SSE) untuk streaming — bukan WebSocket. Alasan: HTTP-based, simpler, built-in retry, cocok untuk one-way server-to-client.
- **D-02:** Endpoint baru: `POST /api/chat/stream` (returns `text/event-stream`). Endpoint lama `POST /api/chat/` tetap dipertahankan untuk backward compatibility & non-streaming use cases.
- **D-03:** Event format: `data: {"type":"token","content":"..."}\n\n` untuk token; `data: {"type":"done","conversation_id":"...","metadata":{...}}\n\n` untuk completion; `data: {"type":"error","detail":"..."}\n\n` untuk error.
- **D-04:** Gemini SDK pakai `generate_content_async(..., stream=True)` — return async iterator of chunks.

### Function Calling + Streaming
- **D-05:** Selama AI sedang memutuskan/execute tool, kirim event `{"type":"tool_call","name":"..."}` ke client untuk indikator UI ("AI sedang baca data transaksi...").
- **D-06:** Tool execution TIDAK di-stream — execute sekali, hasil di-feed ke model, lalu lanjut stream text response.
- **D-07:** Max 5 function calling iterations (sama dengan Phase 1).

### Persistence Strategy
- **D-08:** User message disimpan SEBELUM streaming dimulai.
- **D-09:** AI message disimpan SETELAH stream selesai (accumulate full text dulu). Trade-off: kalau koneksi putus mid-stream, AI message tidak tersimpan — acceptable untuk Phase 2.

### Frontend Streaming Consumer
- **D-10:** Pakai native `fetch()` + `ReadableStream` reader. Tidak pakai EventSource karena perlu POST body (EventSource hanya GET). Library `@microsoft/fetch-event-source` opsional kalau native parsing kelihatan rumit.
- **D-11:** Update UI per-token via React state — `useState<string>` untuk accumulating text, re-render setiap token append.
- **D-12:** Markdown rendered HANYA setelah stream selesai (atau on interval untuk avoid jitter). Selama stream: render as plain text dengan whitespace-pre-wrap.

### Suggested Follow-up Questions
- **D-13:** Setelah AI response selesai, generate 3 saran pertanyaan lanjutan via separate non-streaming AI call (cheap, single-turn). Response format: JSON array of 3 strings.
- **D-14:** Suggestions di-display sebagai chips di bawah last AI message. Klik chip → auto-fill input + auto-submit.
- **D-15:** Cache suggestions per AI message (tidak regenerate saat halaman di-reload).

### Conversation Sidebar
- **D-16:** Sidebar collapsible (toggle button), default-collapse di mobile.
- **D-17:** Reuse existing `GET /api/chat/conversations` (sudah ada dari Phase 0).
- **D-18:** Sidebar menampilkan: first_message preview, last_activity time, message_count, delete button.
- **D-19:** Klik conversation → load history via `useChatHistory(id)` (sudah ada).
- **D-20:** "New Chat" button → reset `conversationId` state ke null.

### Claude's Discretion
- Exact SSE keepalive interval
- Whether to throttle React re-renders for very fast streams (e.g. batch tokens per 16ms frame)
- CSS animation for "streaming cursor" indicator
- Exact suggestion prompt phrasing

</decisions>

<specifics>
## Specific Ideas

- Streaming HARUS terasa instant — first token < 1 detik (Gemini Flash spec).
- Saat AI sedang tool calling, jangan diam — kirim status update ke UI ("Sedang menganalisis transaksi...").
- Suggested questions HARUS relevan dengan context — bukan generic ("ada yang lain?"). Contoh: setelah AI jelaskan profit, suggestion: "Bandingkan dengan bulan lalu", "Apa pengeluaran terbesar?".
- Conversation sidebar item harus menampilkan **first user message** (bukan AI response) sebagai title — sudah implemented di backend ConversationSummary.

</specifics>

<canonical_refs>
## Canonical References

### Existing Files (modify)
- `server/app/api/chat.py` — add streaming endpoint
- `server/app/services/ai_engine.py` — add streaming method `chat_stream()`
- `client/src/hooks/useChat.ts` — add `useStreamingMessage()` hook
- `client/src/app/(dashboard)/chat/page.tsx` — wire streaming + sidebar + suggestions

### Existing Files (read-only references)
- `server/app/services/chat_service.py` — ChatService.save_message (used after stream done)
- `server/app/schemas/chat.py` — existing schemas
- `client/src/components/dashboard/*` — pattern for component design

### Phase 1 outputs (must work on top of)
- `server/app/services/ai_engine.py::AIEngine.chat()` — existing non-streaming method, keep as-is
- `server/app/services/ai_tools.py::TOOL_REGISTRY` — reused as-is for streaming function calls

</canonical_refs>

<code_context>
## Existing Code Insights

### Streaming-ready patterns in codebase
- FastAPI native support: `from fastapi.responses import StreamingResponse` — return async generator.
- Existing `chat.py` endpoint is `async def` → easy to wrap with StreamingResponse.

### Gotchas
- `await db.commit()` HARUS dilakukan SETELAH stream selesai untuk AI message — jangan commit di tengah stream loop.
- Frontend `axios` TIDAK support streaming response well. Use native `fetch()` for `/chat/stream` endpoint, keep axios for non-streaming endpoints.
- React 19 concurrent updates: pakai functional setState untuk avoid stale closure: `setText(prev => prev + token)`.

### Multi-tenancy reminder
- `business_id` masih harus di-inject dari JWT di setiap streaming request (sama seperti Phase 1).
- SSE stream tidak break multi-tenancy karena tiap request punya session sendiri.

</code_context>

<deferred>
## Deferred Ideas

- Voice input / TTS — bukan core, v2+
- Token usage live counter di UI — bisa, tapi noisy. Tunggu ada dashboard cost monitoring.
- Multi-modal (image upload untuk OCR struk) — masuk Phase 5+ scope (invoice/OCR).
- Stop generation button — mid-stream cancellation. Nice-to-have, defer ke Phase 2.5 jika user demand tinggi.

</deferred>

---

*Phase: 02-ai-chat-intelligence*
*Context gathered: 2026-05-18*
