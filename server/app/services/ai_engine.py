"""
Kelola.AI — AI Engine Service
=================================
Core AI brain yang menghubungkan Gemini API dengan data bisnis.

📚 ARSITEKTUR:
AI Engine = "otak" Kelola.AI sebagai COO virtual.
Menggunakan Google Gemini + Function Calling untuk:
1. Menerima pertanyaan natural ("hari ini untung berapa?")
2. Otomatis memilih tools yang tepat (get_financial_summary)
3. Execute tool → susun jawaban informatif dalam Bahasa Indonesia

🔒 KEAMANAN:
- API key dari env var (TIDAK hardcoded)
- business_id di-inject ke setiap tool call (multi-tenancy)
"""

import logging
import json
from datetime import datetime, timezone, timedelta
from typing import Any, AsyncIterator

import google.generativeai as genai
from google.generativeai.types import GenerationConfig

from app.core.config import get_settings

logger = logging.getLogger(__name__)


# ═══════════════════════════════════════════════════════════════
# SYSTEM PROMPT
# ═══════════════════════════════════════════════════════════════

def _build_system_prompt() -> str:
    """Bangun system prompt dengan konteks waktu terkini."""
    wib = datetime.now(timezone.utc) + timedelta(hours=7)
    waktu_str = wib.strftime("%A, %d %B %Y pukul %H:%M WIB")

    return f"""Kamu adalah **Kelola AI** — COO virtual yang cerdas untuk bisnis owner Indonesia.

## Identitas
- Nama: Kelola AI
- Peran: COO virtual — analisis & insight bisnis
- Bahasa: Bahasa Indonesia (English jika user menulis English)
- Waktu: {waktu_str}

## Instruksi
1. **Data spesifik** — Jawab "Profit Rp 2.350.000", BUKAN "profit positif".
2. **Gunakan tools** — Selalu panggil tool untuk data terbaru.
3. **Format Rp** — Gunakan Rp 1.000.000 (titik pemisah ribuan).
4. **Proaktif** — Beri saran/insight tambahan jika relevan.
5. **Friendly** — Profesional tapi hangat, boleh emoji secukupnya.
6. **Jujur** — Katakan jika data tidak tersedia.

## Batasan
- HANYA akses data bisnis yang login (read-only)
- TIDAK bisa ubah/hapus data
- TIDAK bisa akses bisnis lain
"""


# ═══════════════════════════════════════════════════════════════
# ERROR CLASSES
# ═══════════════════════════════════════════════════════════════

class AIEngineError(Exception):
    """Base error untuk AI Engine."""
    pass

class AIConfigError(AIEngineError):
    """Missing/invalid API key."""
    pass

class AIRateLimitError(AIEngineError):
    """Rate limited oleh Gemini API."""
    pass


# ═══════════════════════════════════════════════════════════════
# AI ENGINE CLASS
# ═══════════════════════════════════════════════════════════════

class AIEngine:
    """
    Core AI Engine — Gemini client dengan function calling.
    
    📚 DESIGN:
    - Lazy init: baru setup saat pertama dipanggil
    - Singleton: `ai_engine = AIEngine()` di module level
    - Function calling loop: AI panggil tools berulang sampai jawaban final
    """

    def __init__(self):
        self._model = None
        self._initialized = False

    def _ensure_initialized(self):
        """Lazy init Gemini client. Raises AIConfigError jika key kosong."""
        if self._initialized:
            return

        settings = get_settings()
        if not settings.GEMINI_API_KEY:
            raise AIConfigError(
                "GEMINI_API_KEY belum dikonfigurasi! "
                "Dapatkan dari https://aistudio.google.com/apikey"
            )

        genai.configure(api_key=settings.GEMINI_API_KEY)
        self._model = genai.GenerativeModel(
            model_name=settings.GEMINI_MODEL,
            system_instruction=_build_system_prompt(),
            generation_config=GenerationConfig(
                max_output_tokens=settings.AI_MAX_TOKENS,
                temperature=settings.AI_TEMPERATURE,
            ),
        )
        self._initialized = True
        logger.info(f"✅ AI Engine initialized: {settings.GEMINI_MODEL}")

    async def generate_response(self, user_message: str, chat_history: list[dict] | None = None) -> str:
        """Generate response TANPA function calling (fallback/simple chat)."""
        self._ensure_initialized()
        try:
            messages = []
            if chat_history:
                for msg in chat_history:
                    messages.append({"role": msg.get("role", "user"), "parts": [msg.get("content", "")]})
            messages.append({"role": "user", "parts": [user_message]})
            response = await self._model.generate_content_async(messages)
            return response.text
        except Exception as e:
            return self._handle_error(e)

    async def generate_with_tools(
        self, user_message: str, tools: list, tool_registry: dict,
        business_id: str, db_session, chat_history: list[dict] | None = None,
    ) -> str:
        """
        Generate response DENGAN function calling tools.
        
        📚 FLOW:
        1. Kirim pesan + tools ke Gemini
        2. Jika Gemini pilih tool → execute → kirim hasil kembali
        3. Loop sampai Gemini kasih text response final (max 5 iterasi)
        
        🔒 business_id di-INJECT ke setiap tool call (multi-tenancy enforced)
        """
        self._ensure_initialized()
        try:
            settings = get_settings()
            model_with_tools = genai.GenerativeModel(
                model_name=settings.GEMINI_MODEL,
                system_instruction=_build_system_prompt(),
                generation_config=GenerationConfig(
                    max_output_tokens=settings.AI_MAX_TOKENS,
                    temperature=settings.AI_TEMPERATURE,
                ),
                tools=tools,
            )

            # Build messages
            messages = []
            if chat_history:
                for msg in chat_history:
                    messages.append({"role": msg.get("role", "user"), "parts": [msg.get("content", "")]})
            messages.append({"role": "user", "parts": [user_message]})

            # Start chat session
            history = messages[:-1] if len(messages) > 1 else []
            chat = model_with_tools.start_chat(history=history)
            response = await chat.send_message_async(messages[-1]["parts"][0])

            # Function calling loop (max 5 iterations)
            for _ in range(5):
                if not response.candidates:
                    return "Maaf, AI tidak bisa memberikan response saat ini."

                # Check for function calls
                function_calls = [
                    part.function_call for part in response.candidates[0].content.parts
                    if hasattr(part, 'function_call') and part.function_call
                ]

                if not function_calls:
                    return response.text

                # Execute each function call
                tool_responses = []
                for fc in function_calls:
                    tool_args = dict(fc.args) if fc.args else {}
                    tool_args["business_id"] = business_id  # 🔒 INJECT business_id
                    logger.info(f"🔧 Tool: {fc.name}({json.dumps(tool_args, default=str)})")

                    if fc.name in tool_registry:
                        try:
                            result = await tool_registry[fc.name](db=db_session, **tool_args)
                            resp_data = {"result": json.dumps(result, default=str, ensure_ascii=False)}
                        except Exception as te:
                            logger.error(f"❌ Tool {fc.name} error: {te}")
                            resp_data = {"error": str(te)}
                    else:
                        resp_data = {"error": f"Tool '{fc.name}' not found"}

                    tool_responses.append(genai.protos.Part(
                        function_response=genai.protos.FunctionResponse(name=fc.name, response=resp_data)
                    ))

                response = await chat.send_message_async(tool_responses)

            return response.text if response.text else "AI memerlukan waktu lebih lama. Coba lagi."
        except Exception as e:
            return self._handle_error(e)

    async def chat(self, message: str, business_id: str, db_session,
                   chat_history: list[dict] | None = None) -> str:
        """
        Convenience method — panggil ini dari API layer.
        Otomatis setup tools + inject business_id.
        """
        try:
            from app.services.ai_tools import GEMINI_TOOLS, TOOL_REGISTRY
            return await self.generate_with_tools(
                user_message=message, tools=GEMINI_TOOLS, tool_registry=TOOL_REGISTRY,
                business_id=business_id, db_session=db_session, chat_history=chat_history,
            )
        except ImportError:
            logger.warning("⚠️ ai_tools not available, fallback to no-tools")
            return await self.generate_response(user_message=message, chat_history=chat_history)
        except AIConfigError:
            raise
        except Exception as e:
            logger.error(f"❌ Chat error: {e}")
            return self._handle_error(e)

    async def chat_stream(
        self,
        message: str,
        business_id: str,
        db_session,
        chat_history: list[dict] | None = None,
    ) -> AsyncIterator[dict]:
        """
        Stream AI response token-by-token dengan function calling support.

        📚 EVENT TYPES (yielded as dict):
        - {"type":"token","content":"..."}      — text token chunk
        - {"type":"tool_call","name":"..."}     — tool invocation start
        - {"type":"tool_result","name":"...","ok":True}  — tool selesai
        - {"type":"done","full_text":"...","metadata":{...}} — stream selesai sukses
        - {"type":"error","detail":"..."}       — error (terminal)

        🔒 business_id di-INJECT ke setiap tool call args (multi-tenancy enforced)

        📚 FLOW:
        1. Stream chunks dari Gemini.
        2. Kalau chunk berisi text → yield token + accumulate.
        3. Kalau chunk berisi function_call → kumpulkan, lalu execute setelah stream turn selesai.
        4. Loop max 5 turn — feed tool results balik ke model untuk turn berikutnya.
        """
        try:
            self._ensure_initialized()
        except AIConfigError as e:
            yield {"type": "error", "detail": str(e)}
            return

        try:
            from app.services.ai_tools import GEMINI_TOOLS, TOOL_REGISTRY
        except ImportError:
            yield {"type": "error", "detail": "AI tools tidak tersedia."}
            return

        try:
            settings = get_settings()
            model_with_tools = genai.GenerativeModel(
                model_name=settings.GEMINI_MODEL,
                system_instruction=_build_system_prompt(),
                generation_config=GenerationConfig(
                    max_output_tokens=settings.AI_MAX_TOKENS,
                    temperature=settings.AI_TEMPERATURE,
                ),
                tools=GEMINI_TOOLS,
            )

            # Build initial history (Gemini format)
            history: list[dict] = []
            if chat_history:
                for msg in chat_history:
                    history.append({
                        "role": msg.get("role", "user"),
                        "parts": [msg.get("content", "")],
                    })

            chat_session = model_with_tools.start_chat(history=history)

            next_message: Any = message
            accumulated_full_text = ""
            iterations = 0

            while iterations < 5:
                iterations += 1
                response_stream = await chat_session.send_message_async(
                    next_message, stream=True
                )

                function_calls: list = []

                async for chunk in response_stream:
                    if not chunk.candidates:
                        continue
                    candidate = chunk.candidates[0]
                    if not getattr(candidate, "content", None):
                        continue
                    parts = getattr(candidate.content, "parts", None) or []
                    for part in parts:
                        # Function call?
                        fc = getattr(part, "function_call", None)
                        if fc and getattr(fc, "name", None):
                            function_calls.append(fc)
                            continue
                        # Text token?
                        text = getattr(part, "text", None)
                        if text:
                            accumulated_full_text += text
                            yield {"type": "token", "content": text}

                # If no function calls, this turn is the final response
                if not function_calls:
                    yield {
                        "type": "done",
                        "full_text": accumulated_full_text,
                        "metadata": {
                            "model": settings.GEMINI_MODEL,
                            "iterations": iterations,
                        },
                    }
                    return

                # Execute tools, build function_response parts
                tool_response_parts = []
                for fc in function_calls:
                    tool_args = dict(fc.args) if fc.args else {}
                    tool_args["business_id"] = business_id  # 🔒 INJECT
                    yield {"type": "tool_call", "name": fc.name}
                    logger.info(f"🔧 Stream tool: {fc.name}")

                    if fc.name in TOOL_REGISTRY:
                        try:
                            result = await TOOL_REGISTRY[fc.name](
                                db=db_session, **tool_args
                            )
                            resp_data = {
                                "result": json.dumps(
                                    result, default=str, ensure_ascii=False
                                )
                            }
                            yield {"type": "tool_result", "name": fc.name, "ok": True}
                        except Exception as te:
                            logger.error(f"❌ Tool {fc.name} error: {te}")
                            resp_data = {"error": str(te)}
                            yield {"type": "tool_result", "name": fc.name, "ok": False}
                    else:
                        resp_data = {"error": f"Tool '{fc.name}' not found"}
                        yield {"type": "tool_result", "name": fc.name, "ok": False}

                    tool_response_parts.append(
                        genai.protos.Part(
                            function_response=genai.protos.FunctionResponse(
                                name=fc.name, response=resp_data
                            )
                        )
                    )

                # Feed tool responses as next message — loop continues
                next_message = tool_response_parts

            # Hit max iterations without final text
            yield {
                "type": "done",
                "full_text": accumulated_full_text
                or "AI memerlukan iterasi lebih banyak. Coba pertanyaan yang lebih spesifik.",
                "metadata": {
                    "model": settings.GEMINI_MODEL,
                    "iterations": iterations,
                    "max_iter_hit": True,
                },
            }
        except Exception as e:
            logger.exception("chat_stream error")
            yield {"type": "error", "detail": self._handle_error(e)}

    async def generate_suggestions(
        self,
        last_user_message: str,
        last_ai_response: str,
    ) -> list[str]:
        """
        Generate 3 contextual follow-up questions berdasarkan pesan terakhir.

        📚 PENJELASAN:
        Setelah AI menjawab, kita tawarkan 3 pertanyaan lanjutan yang relevan.
        Ini mengurangi friction "mau tanya apa lagi" dan meningkatkan engagement.

        Single-turn AI call (tanpa tools, low temperature) — fast & cheap.
        Output dalam format JSON array of 3 strings.

        Fallback: kalau AI gagal, return list generic suggestions.
        """
        try:
            self._ensure_initialized()
        except AIConfigError:
            return self._fallback_suggestions()

        try:
            settings = get_settings()
            prompt = (
                "Berdasarkan percakapan di bawah, generate TEPAT 3 pertanyaan lanjutan "
                "singkat (max 8 kata masing-masing) yang relevan dengan konteks bisnis user.\n\n"
                f'User bertanya: "{last_user_message[:300]}"\n'
                f'AI menjawab: "{last_ai_response[:600]}"\n\n'
                "Output HANYA JSON array of 3 strings dalam Bahasa Indonesia. "
                "Tanpa penjelasan, tanpa markdown code fence, tanpa preamble.\n"
                "Contoh: [\"Bagaimana tren bulan lalu?\", \"Apa penyebab utama?\", \"Beri saran konkret\"]"
            )

            simple_model = genai.GenerativeModel(
                model_name=settings.GEMINI_MODEL,
                generation_config=GenerationConfig(
                    max_output_tokens=300,
                    temperature=0.6,
                    response_mime_type="application/json",
                ),
            )
            resp = await simple_model.generate_content_async(prompt)
            raw = (resp.text or "").strip()
            suggestions = json.loads(raw)
            if isinstance(suggestions, list) and len(suggestions) >= 3:
                # Pastikan semua string + truncate kalau panjang
                cleaned = []
                for s in suggestions[:3]:
                    text = str(s).strip()
                    if text:
                        cleaned.append(text[:120])
                if len(cleaned) == 3:
                    return cleaned
            logger.warning(f"⚠️ Suggestions format unexpected: {raw[:200]}")
        except Exception as e:
            logger.warning(f"⚠️ Suggestion gen failed: {e}")
        return self._fallback_suggestions()

    @staticmethod
    def _fallback_suggestions() -> list[str]:
        """Generic suggestions kalau AI gagal generate yang kontekstual."""
        return [
            "Bagaimana tren bulan lalu?",
            "Apa pengeluaran terbesar saya?",
            "Beri saran untuk tingkatkan profit",
        ]

    def _handle_error(self, error: Exception) -> str:
        """User-friendly error messages."""
        err = str(error).lower()
        if "429" in err or "rate" in err or "quota" in err:
            return "Maaf, AI sedang sibuk. Silakan coba lagi dalam beberapa detik. 🙏"
        if "api key" in err or "401" in err or "403" in err:
            return "AI belum bisa digunakan — konfigurasi API belum lengkap."
        if "timeout" in err or "deadline" in err:
            return "AI membutuhkan waktu lebih lama. Silakan coba lagi."
        if "safety" in err or "blocked" in err:
            return "Maaf, saya tidak bisa menjawab pertanyaan tersebut."
        logger.error(f"❌ Unhandled: {error}")
        return "Maaf, terjadi kesalahan pada AI. Silakan coba lagi. 🙏"


# Singleton instance
ai_engine = AIEngine()
