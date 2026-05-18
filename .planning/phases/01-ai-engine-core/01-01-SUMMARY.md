---
phase: 01-ai-engine-core
plan: 01
status: complete
completed: 2026-05-18
duration_minutes: ~90
---

# Plan 01-01: Gemini SDK + AI Engine Service — SUMMARY

## What Was Built

### 1. Dependency Setup
- `server/requirements.txt`: added `google-generativeai>=0.8.0`
- Installed via `pip install` in project venv (verified v0.7.0+ importable)

### 2. Config Update (`server/app/core/config.py`)
Added 4 AI-related settings to `Settings` class:
- `GEMINI_API_KEY: str = ""` — from Google AI Studio
- `GEMINI_MODEL: str = "gemini-2.0-flash"` — fast & cost-effective
- `AI_MAX_TOKENS: int = 4096` — max output tokens (~3000 words)
- `AI_TEMPERATURE: float = 0.7` — balanced creativity

### 3. AI Engine Service (`server/app/services/ai_engine.py`)
**254 lines.** Class `AIEngine` with:
- **Lazy init pattern** — `_ensure_initialized()` raises `AIConfigError` if API key missing
- **System prompt builder** — Bahasa Indonesia persona "Kelola AI" (COO virtual), waktu-aware via `datetime.now()`
- **`generate_response()`** — simple chat without tools (fallback)
- **`generate_with_tools()`** — function calling loop (max 5 iter), inject `business_id` into every tool call
- **`chat()`** — convenience wrapper (called from API layer)
- **Error classes**: `AIEngineError`, `AIConfigError`, `AIRateLimitError`
- **User-friendly error handling**: rate limit, timeout, safety, config errors → Bahasa Indonesia messages
- **Singleton instance**: `ai_engine = AIEngine()` exported at module level

## Acceptance Criteria — All PASSED ✅

- [x] `google-generativeai` installed & importable
- [x] `Settings` has `GEMINI_API_KEY`, `GEMINI_MODEL`, `AI_MAX_TOKENS`, `AI_TEMPERATURE`
- [x] `from app.services.ai_engine import ai_engine` works
- [x] System prompt in Bahasa Indonesia (verified: contains "Kelola AI", "COO virtual", "Bahasa Indonesia")
- [x] Error handling for: missing API key (AIConfigError), 429 rate limit, timeout, safety blocks
- [x] Async methods (`generate_response`, `generate_with_tools`, `chat`)

## Files Changed

| File | Change |
|------|--------|
| `server/requirements.txt` | +1 line (google-generativeai>=0.8.0) |
| `server/app/core/config.py` | +AI config block (~15 lines) |
| `server/app/services/ai_engine.py` | NEW (254 lines) |

## Verification

```bash
.venv\Scripts\python.exe -c "from app.services.ai_engine import ai_engine; print(type(ai_engine))"
# Output: <class 'app.services.ai_engine.AIEngine'> ✅
```

## Notes / Decisions

- Used **lazy init** so module imports don't crash if `GEMINI_API_KEY` missing — only fails when `_ensure_initialized()` called.
- Function calling loop max iter = 5 (prevents runaway tool calls).
- Singleton pattern via module-level `ai_engine = AIEngine()` — same instance reused across requests.

## Next Plan
- 01-02: Function calling tools (parallel, wave 1)
- 01-03: Integration + Chat API wiring (wave 2, depends on 01-01 + 01-02)
