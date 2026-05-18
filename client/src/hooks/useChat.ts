// ============================================================
// PENJELASAN: Custom hooks untuk AI Chat (TanStack Query).
//
// Hook ini menangani full lifecycle chat dengan AI-COO Engine:
// - List conversations (sidebar)
// - Ambil history satu conversation (GET /chat/conversations/{id})
// - Kirim pesan ke AI Engine (POST /chat/)
// - Hapus conversation
//
// ALUR CHAT (end-to-end):
// 1. User ketik pesan + state conversation_id
// 2. POST /chat/ {message, conversation_id?}
// 3. Backend: simpan user msg → kirim ke ai_engine.chat() →
//    AI panggil tools (function calling) → simpan AI msg
// 4. Response: {response, conversation_id, metadata}
// 5. Frontend invalidate history cache untuk conversation tsb
//
// CATATAN PHASE 1:
// - Belum streaming (Phase 2)
// - Belum suggested questions (Phase 2/3)
// - AI sudah punya akses real-time ke data bisnis user via tools
// ============================================================

import { useCallback, useRef, useState } from "react";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { api } from "@/lib/api";
import { supabase } from "@/lib/supabase";
import { ChatMessage } from "@/types";

// ── Types yang match dengan backend AIChatResponse/ChatHistoryResponse ──

export interface AIChatResponse {
  response: string;
  conversation_id: string;
  metadata: Record<string, unknown>;
}

export interface ConversationSummary {
  conversation_id: string;
  first_message: string;
  message_count: number;
  last_activity: string;
}

interface ConversationHistoryResponse {
  conversation_id: string;
  items: ChatMessage[];
  total: number;
}

// ── List semua conversation thread (untuk sidebar di Phase 2) ───
export function useConversations(limit = 20) {
  return useQuery<ConversationSummary[]>({
    queryKey: ["chat-conversations"],
    queryFn: async () => {
      const res = await api.get("/chat/conversations", { params: { limit } });
      return (res.data?.items ?? []) as ConversationSummary[];
    },
    staleTime: 30 * 1000,
  });
}

// ── Ambil history satu conversation thread ──────────────────────
// Jika conversation_id null/undefined → return empty array (thread baru, belum ada history)
export function useChatHistory(conversationId: string | null | undefined) {
  return useQuery<ChatMessage[]>({
    queryKey: ["chat-history", conversationId],
    enabled: !!conversationId,
    queryFn: async () => {
      if (!conversationId) return [];
      const res = await api.get<ConversationHistoryResponse>(
        `/chat/conversations/${conversationId}`
      );
      return res.data?.items ?? [];
    },
    staleTime: 10 * 1000,
  });
}

// ── Kirim pesan ke AI Engine ────────────────────────────────────
// Setelah sukses: invalidate history cache → UI auto-refresh dengan reply AI.
export function useSendMessage() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: async (vars: {
      message: string;
      conversation_id?: string | null;
    }) => {
      const res = await api.post<AIChatResponse>("/chat/", {
        message: vars.message,
        conversation_id: vars.conversation_id ?? null,
      });
      return res.data;
    },
    onSuccess: (data) => {
      queryClient.invalidateQueries({
        queryKey: ["chat-history", data.conversation_id],
      });
      queryClient.invalidateQueries({ queryKey: ["chat-conversations"] });
    },
  });
}

// ── Suggested follow-up questions ───────────────────────────────
// Fetch 3 pertanyaan lanjutan berdasarkan last user msg + last AI msg.
// Hanya enabled jika ada conversationId aktif.
export function useSuggestions(conversationId: string | null | undefined) {
  return useQuery<string[]>({
    queryKey: ["chat-suggestions", conversationId],
    enabled: !!conversationId,
    queryFn: async () => {
      if (!conversationId) return [];
      const res = await api.post<{ suggestions: string[] }>(
        "/chat/suggestions",
        { conversation_id: conversationId }
      );
      return res.data?.suggestions ?? [];
    },
    staleTime: 5 * 60 * 1000, // 5 min — suggestions cached per conversation
    refetchOnWindowFocus: false,
    retry: 0,
  });
}

// ── Hapus conversation ──────────────────────────────────────────
export function useDeleteConversation() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: async (conversationId: string) => {
      await api.delete(`/chat/conversations/${conversationId}`);
      return conversationId;
    },
    onSuccess: (conversationId) => {
      queryClient.invalidateQueries({ queryKey: ["chat-conversations"] });
      queryClient.removeQueries({
        queryKey: ["chat-history", conversationId],
      });
    },
  });
}

// ════════════════════════════════════════════════════════════════
// STREAMING — Server-Sent Events consumer
// ════════════════════════════════════════════════════════════════
//
// useStreamingMessage() pakai native fetch + ReadableStream karena axios
// tidak support streaming response dengan baik di browser.
//
// SSE format dari backend (POST /api/chat/stream):
//   data: {"type":"start","conversation_id":"<uuid>"}\n\n
//   data: {"type":"token","content":"Bulan "}\n\n
//   data: {"type":"tool_call","name":"get_financial_summary"}\n\n
//   data: {"type":"tool_result","name":"...","ok":true}\n\n
//   data: {"type":"done","full_text":"...","conversation_id":"...","metadata":{...}}\n\n
//   data: {"type":"error","detail":"..."}\n\n
// ════════════════════════════════════════════════════════════════

export interface StreamEvent {
  type: "start" | "token" | "tool_call" | "tool_result" | "done" | "error";
  content?: string;
  name?: string;
  ok?: boolean;
  full_text?: string;
  conversation_id?: string;
  detail?: string;
  metadata?: Record<string, unknown>;
}

export interface UseStreamingMessageResult {
  /** True ketika stream sedang aktif. */
  streaming: boolean;
  /** Text yang ter-accumulate dari token events (untuk in-flight bubble). */
  streamedText: string;
  /** List tool names yang sedang/sudah di-execute di turn ini. */
  toolCalls: string[];
  /** Error message kalau ada (terminal error). */
  error: string | null;
  /**
   * Mulai streaming. Returns {conversation_id, full_text} kalau sukses,
   * atau null kalau error.
   */
  send: (params: {
    message: string;
    conversation_id?: string | null;
  }) => Promise<{ conversation_id: string; full_text: string } | null>;
  /** Reset state ke kondisi awal (clear text, error, tool calls). */
  reset: () => void;
}

const getApiBase = () =>
  process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000/api";

export function useStreamingMessage(): UseStreamingMessageResult {
  const [streaming, setStreaming] = useState(false);
  const [streamedText, setStreamedText] = useState("");
  const [toolCalls, setToolCalls] = useState<string[]>([]);
  const [error, setError] = useState<string | null>(null);
  const queryClient = useQueryClient();
  // Track if current call is still active (avoid race conditions on rapid send)
  const activeCallId = useRef(0);

  const reset = useCallback(() => {
    setStreamedText("");
    setToolCalls([]);
    setError(null);
  }, []);

  const send = useCallback(
    async (params: {
      message: string;
      conversation_id?: string | null;
    }): Promise<{ conversation_id: string; full_text: string } | null> => {
      const myCallId = ++activeCallId.current;
      reset();
      setStreaming(true);

      let conversationId: string | null = params.conversation_id ?? null;
      let finalText = "";
      let terminated: "done" | "error" | null = null;

      try {
        const { data } = await supabase.auth.getSession();
        const token = data.session?.access_token;

        const res = await fetch(`${getApiBase()}/chat/stream`, {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
            ...(token ? { Authorization: `Bearer ${token}` } : {}),
          },
          body: JSON.stringify({
            message: params.message,
            conversation_id: params.conversation_id ?? null,
          }),
        });

        if (!res.ok || !res.body) {
          const body = await res.text().catch(() => "");
          throw new Error(
            `Stream gagal: ${res.status} ${res.statusText}. ${body.slice(0, 200)}`
          );
        }

        const reader = res.body.getReader();
        const decoder = new TextDecoder();
        let buffer = "";

        while (true) {
          const { value, done } = await reader.read();
          if (done) break;

          buffer += decoder.decode(value, { stream: true });

          // SSE events dipisahkan oleh "\n\n"
          const parts = buffer.split("\n\n");
          buffer = parts.pop() ?? ""; // sisa incomplete kembali ke buffer

          for (const part of parts) {
            const trimmed = part.trim();
            if (!trimmed) continue;
            const dataLine = trimmed
              .split("\n")
              .find((l) => l.startsWith("data:"));
            if (!dataLine) continue;

            const jsonText = dataLine.slice(5).trim();
            let ev: StreamEvent;
            try {
              ev = JSON.parse(jsonText) as StreamEvent;
            } catch {
              console.warn("Bad SSE event JSON:", jsonText);
              continue;
            }

            // Abandon if a newer send started
            if (activeCallId.current !== myCallId) return null;

            switch (ev.type) {
              case "start":
                if (ev.conversation_id) conversationId = ev.conversation_id;
                break;
              case "token":
                if (ev.content) {
                  setStreamedText((prev) => prev + ev.content);
                }
                break;
              case "tool_call":
                if (ev.name) {
                  setToolCalls((prev) =>
                    prev.includes(ev.name!) ? prev : [...prev, ev.name!]
                  );
                }
                break;
              case "tool_result":
                // Optional: bisa update UI kalau ok=false, untuk Phase 2 cukup di-noop
                break;
              case "done":
                finalText = ev.full_text ?? "";
                if (ev.conversation_id) conversationId = ev.conversation_id;
                terminated = "done";
                break;
              case "error":
                setError(ev.detail ?? "Terjadi kesalahan pada AI.");
                terminated = "error";
                break;
            }
            if (terminated) break;
          }
          if (terminated) break;
        }
      } catch (e) {
        if (activeCallId.current !== myCallId) return null;
        const msg = e instanceof Error ? e.message : "Terjadi kesalahan jaringan.";
        setError(msg);
        terminated = "error";
      } finally {
        if (activeCallId.current === myCallId) {
          setStreaming(false);
        }
      }

      if (terminated === "done" && conversationId) {
        // Invalidate cache → useChatHistory akan re-fetch dan render bubble final
        queryClient.invalidateQueries({
          queryKey: ["chat-history", conversationId],
        });
        queryClient.invalidateQueries({ queryKey: ["chat-conversations"] });
        return { conversation_id: conversationId, full_text: finalText };
      }

      return null;
    },
    [queryClient, reset]
  );

  return { streaming, streamedText, toolCalls, error, send, reset };
}
