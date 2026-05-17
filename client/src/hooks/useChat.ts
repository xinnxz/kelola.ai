// ============================================================
// PENJELASAN: Custom hook untuk AI Chat (TanStack Query).
//
// Hook ini menangani:
// - Ambil riwayat chat (GET /chat/history)
// - Kirim pesan baru (POST /chat/send)
//
// ALUR CHAT:
// 1. User kirim pesan → POST ke backend
// 2. Backend proses via Gemini AI (context: data bisnis user)
// 3. Response AI dikembalikan
// 4. Cache di-invalidasi → riwayat chat otomatis refresh
//
// Backend menyimpan konteks bisnis (transaksi, produk, stok)
// sehingga AI bisa menjawab pertanyaan spesifik seperti:
// "Berapa profit bulan ini?" atau "Produk mana yang stok rendah?"
// ============================================================

import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { api } from "@/lib/api";
import { ChatMessage } from "@/types";

// ── Ambil riwayat chat ───────────────────────────────────────
export function useChatHistory() {
  return useQuery<ChatMessage[]>({
    queryKey: ["chat-history"],
    queryFn: async () => {
      const res = await api.get("/chat/history");
      return res.data.messages ?? res.data;
    },
    // Tidak perlu refetch terlalu sering
    staleTime: 30 * 1000,
  });
}

// ── Kirim pesan ke AI ────────────────────────────────────────
export function useSendMessage() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: async (message: string) => {
      const res = await api.post("/chat/send", { message });
      return res.data as { reply: string; message_id: string };
    },
    onSuccess: () => {
      // Refresh riwayat chat setelah pesan terkirim
      queryClient.invalidateQueries({ queryKey: ["chat-history"] });
    },
  });
}
