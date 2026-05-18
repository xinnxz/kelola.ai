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

import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { api } from "@/lib/api";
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
