// ============================================================
// PENJELASAN: TanStack Query hooks untuk AI Insights di dashboard.
//
// Backend punya cache 1 jam in-memory (per business_id, period).
// Frontend punya additional staleTime 30 menit + refetchOnWindowFocus=false
// supaya tidak hit backend setiap kali user pindah tab.
//
// FLOW:
// useInsights()      → GET /api/insights/?period=...
//                       (kalau dari cache: < 100ms, kalau cold: ~5-8 detik)
// useRefreshInsights() → POST /api/insights/refresh
//                       (invalidate cache + regenerate fresh)
//
// Saat user create/update/delete transaksi (di Phase 3.5),
// kita bisa auto-invalidate insight cache via:
//   queryClient.invalidateQueries({ queryKey: ['insights'] })
// ============================================================

import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { api } from "@/lib/api";
import { InsightsResponse } from "@/types";

const INSIGHTS_KEY = "insights";

/** Fetch 4 AI insights (trend, top_expenses, health_score, recommendation). */
export function useInsights(period: string = "this_month") {
  return useQuery<InsightsResponse>({
    queryKey: [INSIGHTS_KEY, period],
    queryFn: async () => {
      const res = await api.get<InsightsResponse>("/insights/", {
        params: { period },
      });
      return res.data;
    },
    staleTime: 30 * 60 * 1000, // 30 menit FE cache
    refetchOnWindowFocus: false,
    retry: 1,
  });
}

/** Force refresh: invalidate backend cache + regenerate. */
export function useRefreshInsights() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: async (period: string = "this_month") => {
      const res = await api.post<InsightsResponse>(
        "/insights/refresh",
        null,
        { params: { period } }
      );
      return res.data;
    },
    onSuccess: (data) => {
      // Replace cache dengan data segar (tidak perlu refetch)
      qc.setQueryData([INSIGHTS_KEY, data.period], data);
    },
  });
}
