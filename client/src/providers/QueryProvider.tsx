"use client";
// ============================================================
// PENJELASAN: TanStack Query Provider.
//
// TanStack Query (React Query) mengelola server state:
// - Caching hasil API (data tidak di-fetch ulang jika belum stale)
// - Refetch otomatis saat window kembali fokus
// - Loading/error state otomatis
//
// `QueryClientProvider` harus membungkus seluruh app agar
// semua component bisa pakai hook `useQuery` dan `useMutation`.
//
// Karena ini client component ("use client"), kita pisahkan
// dari layout utama yang bisa jadi server component.
// ============================================================

import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { useState } from "react";

export function QueryProvider({ children }: { children: React.ReactNode }) {
  // `useState` agar setiap user punya instance QueryClient sendiri
  // (penting untuk SSR — menghindari state leak antar request)
  const [queryClient] = useState(
    () =>
      new QueryClient({
        defaultOptions: {
          queries: {
            // Data dianggap fresh selama 30 detik
            staleTime: 30 * 1000,
            // Retry 1x jika request gagal
            retry: 1,
          },
        },
      })
  );

  return (
    <QueryClientProvider client={queryClient}>{children}</QueryClientProvider>
  );
}
