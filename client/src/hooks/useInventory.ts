// ============================================================
// PENJELASAN: Custom hooks untuk data inventori (TanStack Query).
//
// Hook ini menyediakan akses ke data produk dan stok, termasuk:
// - Daftar produk (paginated)
// - Summary inventori (total produk, low stock, dll)
// - Tambah produk baru
//
// Cache strategy: inventori jarang berubah, jadi staleTime
// bisa lebih lama (1 menit) dibanding transaksi.
// ============================================================

import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { api } from "@/lib/api";
import {
  Product,
  ProductCreate,
  PaginatedProducts,
  InventorySummary,
} from "@/types";

// ── Ambil semua produk (paginated) ───────────────────────────
export function useProducts(page = 1, limit = 20, search?: string) {
  return useQuery<PaginatedProducts>({
    queryKey: ["products", page, limit, search],
    queryFn: async () => {
      const params: Record<string, string | number> = { page, limit };
      if (search) params.search = search;

      const res = await api.get("/products", { params });
      return res.data;
    },
    staleTime: 60 * 1000, // 1 menit — inventori jarang berubah
  });
}

// ── Ambil ringkasan inventori ─────────────────────────────────
export function useInventorySummary() {
  return useQuery<InventorySummary>({
    queryKey: ["inventory-summary"],
    queryFn: async () => {
      const res = await api.get("/inventory/summary");
      return res.data;
    },
  });
}

// ── Tambah produk baru ───────────────────────────────────────
export function useCreateProduct() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: async (data: ProductCreate) => {
      const res = await api.post("/products", data);
      return res.data as Product;
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["products"] });
      queryClient.invalidateQueries({ queryKey: ["inventory-summary"] });
    },
  });
}

// ── Hapus produk ─────────────────────────────────────────────
export function useDeleteProduct() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: async (id: string) => {
      await api.delete(`/products/${id}`);
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["products"] });
      queryClient.invalidateQueries({ queryKey: ["inventory-summary"] });
    },
  });
}
