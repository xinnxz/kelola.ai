"use client";
// ============================================================
// PENJELASAN: Dashboard Layout — shell untuk semua halaman 
// di dalam area dashboard (/dashboard, /transactions, dll).
//
// STRUKTUR:
//   ┌──────────┬───────────────────────────────┐
//   │          │   TopBar (60px)               │
//   │ Sidebar  ├───────────────────────────────┤
//   │ (240px)  │   {children}                  │
//   │          │   (halaman masing-masing)     │
//   └──────────┴───────────────────────────────┘
//
// Proteksi route: jika user belum login → redirect ke /login
// Jika belum onboarding → redirect ke /onboarding
// ============================================================

import { useEffect } from "react";
import { useRouter } from "next/navigation";
import { Sidebar } from "@/components/layout/Sidebar";
import { TopBar } from "@/components/layout/TopBar";
import { useAuthStore } from "@/stores/authStore";
import { Loader2 } from "lucide-react";

export default function DashboardLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  const router = useRouter();
  const { user, isLoading, isInitialized, initialize } = useAuthStore();

  // Inisialisasi session Supabase saat layout pertama kali load
  useEffect(() => {
    initialize();
  }, [initialize]);

  // Setelah init selesai → cek auth state
  useEffect(() => {
    if (!isInitialized) return;

    if (!user) {
      // Belum login → paksa ke halaman login
      router.replace("/login");
    } else if (!user.business_id) {
      // Sudah login tapi belum setup bisnis → ke onboarding
      router.replace("/onboarding");
    }
  }, [isInitialized, user, router]);

  // Loading state — tampilkan spinner saat cek session
  if (isLoading || !isInitialized) {
    return (
      <div
        style={{
          minHeight: "100vh",
          display: "flex",
          alignItems: "center",
          justifyContent: "center",
          background: "var(--color-bg)",
        }}
      >
        <div style={{ display: "flex", flexDirection: "column", alignItems: "center", gap: "12px" }}>
          <Loader2
            size={32}
            color="var(--color-primary)"
            style={{ animation: "spin 1s linear infinite" }}
          />
          <p style={{ fontSize: "14px", color: "var(--color-text-muted)" }}>
            Memuat dashboard...
          </p>
        </div>
      </div>
    );
  }

  // Jika belum auth, jangan render konten (redirect sudah dipanggil)
  if (!user || !user.business_id) return null;

  return (
    <div style={{ display: "flex", minHeight: "100vh" }}>
      {/* Sidebar kiri — fixed position */}
      <Sidebar />

      {/* Konten utama — margin kiri sebesar lebar sidebar */}
      <div
        style={{
          marginLeft: "var(--sidebar-width)",
          flex: 1,
          display: "flex",
          flexDirection: "column",
          minHeight: "100vh",
          background: "var(--color-bg)",
        }}
      >
        {/* TopBar sticky */}
        <TopBar />

        {/* Page content */}
        <main
          style={{
            flex: 1,
            padding: "24px",
            overflowY: "auto",
          }}
        >
          {children}
        </main>
      </div>
    </div>
  );
}
