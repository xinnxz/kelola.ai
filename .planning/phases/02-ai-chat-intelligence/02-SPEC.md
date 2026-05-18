# Phase 2: AI Chat Intelligence — Specification

**Created:** 2026-05-18
**Ambiguity score:** 0.12
**Requirements:** 5 locked (CHAT-01 through CHAT-05)

## Goal

Upgrade chat experience dari request-response (5 detik nunggu) menjadi **streaming token-by-token** seperti ChatGPT, plus tambah **conversation sidebar** untuk multi-thread management dan **suggested follow-up questions** untuk meningkatkan engagement.

## Background

Phase 1 sudah delivering Gemini + function calling response, tapi user experience masih sub-par:
- Setiap pesan butuh 3-5 detik nunggu (terasa lama)
- Tidak ada visual feedback saat AI sedang query database via tools
- Single thread per page load — kalau refresh, conversation hilang dari UI (meskipun tersimpan di DB)
- Tidak ada hint untuk follow-up question — user sering bingung mau tanya apa lagi

Stack sudah punya semua building blocks: FastAPI bisa `StreamingResponse`, Gemini SDK punya `stream=True`, frontend pakai React 19 + TanStack Query, backend punya endpoint `GET /chat/conversations` siap pakai.

## Requirements

1. **Streaming Response**: AI response delivered token-by-token, first token < 1 detik.
   - Current: Full response delivered setelah AI selesai (3-5 detik nunggu)
   - Target: `POST /api/chat/stream` endpoint dengan SSE; first token muncul di UI < 1 detik setelah klik send
   - Acceptance: User klik send → cursor "..." muncul → kata-kata muncul satu per satu seperti ChatGPT

2. **Tool Call Visibility**: User tahu saat AI sedang "mikir" atau "query data".
   - Current: Cuma typing indicator generic
   - Target: Event `{"type":"tool_call","name":"get_financial_summary"}` ditampilkan sebagai chip "📊 Membaca data keuangan..."
   - Acceptance: Saat AI panggil tool, UI tampilkan label tool yang sedang dipanggil

3. **Conversation Sidebar**: User bisa lihat & switch antar conversation history.
   - Current: Hanya single active thread; refresh page → mulai thread baru
   - Target: Sidebar list semua conversation (reuse `/chat/conversations`), klik item → load history
   - Acceptance: User punya 3 conversation, refresh, semua tetap accessible dari sidebar

4. **Suggested Follow-up Questions**: AI generate 3 saran pertanyaan setelah setiap response.
   - Current: Suggested questions hanya muncul di empty state
   - Target: Setelah AI response selesai, generate 3 chips di bawah AI bubble. Klik → auto-fill input
   - Acceptance: AI jawab "Profit bulan ini Rp X" → muncul chips: "Apa pengeluaran terbesar?", "Bandingkan bulan lalu", "Prediksi bulan depan"

5. **Persistent History**: Streaming response tetap tersimpan di DB sama seperti non-streaming.
   - Current: Non-streaming endpoint sudah save user msg + AI msg dengan metadata
   - Target: Streaming endpoint juga save full text setelah stream selesai (transactional)
   - Acceptance: Setelah stream selesai, message muncul di `GET /chat/conversations/{id}`

## Boundaries

**In scope:**
- `POST /api/chat/stream` endpoint dengan SSE
- `AIEngine.chat_stream()` method (async generator)
- Frontend `useStreamingMessage()` hook (fetch + ReadableStream)
- Chat UI streaming consumer (token-by-token rendering)
- Tool call status events + UI chip
- Suggested follow-up questions (separate non-streaming AI call)
- Conversation sidebar component + delete action
- "New Chat" button (reset conversation_id)

**Out of scope:**
- Voice input / TTS — v2+
- Stop generation button — defer ke 2.5
- Real-time collaboration (multiple users same thread) — v2+
- Image upload — Phase 5+ (OCR)
- Caching AI responses — premature
- Token usage dashboard — Phase 3+ (insight engine bisa cover)

## Constraints

- Streaming endpoint HARUS pakai SSE (bukan WebSocket) — simpler ops, HTTP-friendly
- Tetap async/await all the way (no blocking calls)
- `business_id` masih dari JWT (multi-tenancy enforced)
- Tidak boleh break non-streaming endpoint `POST /api/chat/` (backward compat)
- Frontend BUNDLE SIZE: jangan tambah dependency > 100KB gzipped (gunakan native APIs jika memungkinkan)

## Acceptance Criteria

- [ ] `POST /api/chat/stream` returns `text/event-stream` content-type
- [ ] First token visible di UI < 1 detik untuk simple prompt
- [ ] Tool call event muncul saat AI panggil function (visible sebagai chip di UI)
- [ ] Stream selesai → AI message tersimpan di chat_history (verifikasi via GET /chat/conversations/{id})
- [ ] Conversation sidebar menampilkan list dari `GET /chat/conversations`
- [ ] Klik conversation di sidebar → history loaded
- [ ] "New Chat" button reset conversation_id, message list cleared
- [ ] 3 suggested questions muncul setelah AI response (chips below AI bubble)
- [ ] Klik suggestion chip → auto-fill input + auto-submit
- [ ] Markdown rendering tetap bekerja setelah stream selesai
- [ ] Mobile responsive (sidebar collapse jadi hamburger menu)

## Ambiguity Report

| Dimension          | Score | Min  | Status | Notes                              |
|--------------------|-------|------|--------|------------------------------------|
| Goal Clarity       | 0.92  | 0.75 | ✓      | Specific: streaming + sidebar + suggestions |
| Boundary Clarity   | 0.88  | 0.70 | ✓      | Clear in/out scope                |
| Constraint Clarity | 0.85  | 0.65 | ✓      | SSE-only, no bundle bloat         |
| Acceptance Criteria| 0.92  | 0.70 | ✓      | 11 measurable criteria             |
| **Ambiguity**      | 0.12  | ≤0.20| ✓      |                                    |

## Interview Log

| Round | Perspective | Question                            | Decision locked                                  |
|-------|-------------|-------------------------------------|--------------------------------------------------|
| 1     | Researcher  | SSE vs WebSocket?                   | SSE — simpler, HTTP-friendly, one-way enough     |
| 2     | Boundary    | Replace non-streaming endpoint?     | No — keep both. /chat/ for batch, /chat/stream for UI |
| 3     | Simplifier  | Bundle size of streaming consumer?  | Native fetch + ReadableStream, no library needed |
| 4     | Failure     | What if stream interrupted?         | AI msg only saved when stream completes; user msg always saved |
| 5     | Researcher  | Suggestions API: separate call?     | Yes — separate non-stream call, single-turn, JSON response |

---

*Phase: 02-ai-chat-intelligence*
*Spec created: 2026-05-18*
