// ============================================================
// PENJELASAN: Custom hooks untuk data transaksi (TanStack Query).
//
// KONSEP:
// - `useQuery` → ambil data (GET) dengan caching otomatis
// - `useMutation` → kirim data (POST/PUT/DELETE) dan invalidasi cache
//
// KEUNTUNGAN pakai hook ini dibanding fetch langsung:
// 1. Cache: data tidak di-fetch ulang selama masih "fresh"
// 2. Refetch: otomatis refetch saat user kembali ke tab
// 3. Loading/error state: sudah diurus otomatis
// 4. Invalidation: setelah tambah transaksi → tabel otomatis update
//
// PENGGUNAAN:
//   const { data, isLoading } = useTransactions();
//   const { data: summary } = useFinancialSummary();
// ============================================================

import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { api } from "@/lib/api";
import {
  Transaction,
  TransactionCreate,
  PaginatedTransactions,
  FinancialSummary,
} from "@/types";

// ── Ambil semua transaksi (paginated) ─────────────────────────
export function useTransactions(page = 1, limit = 20, type?: string) {
  return useQuery<PaginatedTransactions>({
    // Query key: jika page/limit/type berubah → fetch ulang
    queryKey: ["transactions", page, limit, type],
    queryFn: async () => {
      const params: Record<string, string | number> = { page, limit };
      if (type) params.type = type;

      const res = await api.get("/finance/transactions", { params });
      return res.data;
    },
  });
}

// ── Ambil 5 transaksi terbaru (untuk dashboard) ──────────────
export function useRecentTransactions() {
  return useQuery<Transaction[]>({
    queryKey: ["transactions", "recent"],
    queryFn: async () => {
      const res = await api.get("/finance/transactions", {
        params: { page: 1, limit: 5 },
      });
      // API mengembalikan PaginatedTransactions, kita ambil items saja
      return res.data.items ?? res.data;
    },
  });
}

// ── Ambil ringkasan keuangan (total income, expense, profit) ──
export function useFinancialSummary() {
  return useQuery<FinancialSummary>({
    queryKey: ["financial-summary"],
    queryFn: async () => {
      const res = await api.get("/finance/summary");
      return res.data;
    },
  });
}

// ── Tambah transaksi baru ────────────────────────────────────
export function useCreateTransaction() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: async (data: TransactionCreate) => {
      const res = await api.post("/finance/transactions", data);
      return res.data as Transaction;
    },
    // Setelah berhasil tambah → invalidasi cache agar tabel refresh
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["transactions"] });
      queryClient.invalidateQueries({ queryKey: ["financial-summary"] });
    },
  });
}

// ── Hapus transaksi ──────────────────────────────────────────
export function useDeleteTransaction() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: async (id: string) => {
      await api.delete(`/finance/transactions/${id}`);
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["transactions"] });
      queryClient.invalidateQueries({ queryKey: ["financial-summary"] });
    },
  });
}
