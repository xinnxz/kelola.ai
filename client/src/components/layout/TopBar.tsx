"use client";
// ============================================================
// PENJELASAN: TopBar — header atas dashboard.
//
// Menampilkan: judul halaman aktif + tombol aksi cepat
// (notifikasi, pencarian). 
//
// Judul halaman ditentukan otomatis dari pathname saat ini
// menggunakan `usePathname()`.
// ============================================================

import { usePathname } from "next/navigation";
import { Bell, Search } from "lucide-react";
import { useAuthStore } from "@/stores/authStore";

// Map pathname → judul halaman
const PAGE_TITLES: Record<string, string> = {
  "/dashboard": "Dashboard",
  "/transactions": "Transaksi",
  "/inventory": "Inventori",
  "/chat": "AI Chat",
};

export function TopBar() {
  const pathname = usePathname();
  const { user } = useAuthStore();

  // Cari judul yang cocok (exact atau prefix)
  const title =
    Object.entries(PAGE_TITLES).find(([key]) => pathname.startsWith(key))?.[1] ??
    "Kelola.AI";

  // Ambil greeting sesuai jam
  const hour = new Date().getHours();
  const greeting =
    hour < 12 ? "Selamat pagi" : hour < 15 ? "Selamat siang" : hour < 18 ? "Selamat sore" : "Selamat malam";

  return (
    <header
      style={{
        height: "60px",
        background: "var(--color-surface)",
        borderBottom: "1px solid var(--color-border)",
        display: "flex",
        alignItems: "center",
        justifyContent: "space-between",
        padding: "0 24px",
        position: "sticky",
        top: 0,
        zIndex: 40,
      }}
    >
      {/* Kiri: Judul halaman */}
      <div>
        <h1
          style={{
            fontSize: "16px",
            fontWeight: 600,
            color: "var(--color-text-primary)",
            lineHeight: 1.2,
          }}
        >
          {title}
        </h1>
        {title === "Dashboard" && user && (
          <p style={{ fontSize: "12px", color: "var(--color-text-muted)" }}>
            {greeting}, {user.business_name ?? user.email.split("@")[0]} 👋
          </p>
        )}
      </div>

      {/* Kanan: Action buttons */}
      <div style={{ display: "flex", alignItems: "center", gap: "8px" }}>
        {/* Search button */}
        <button
          id="topbar-search"
          style={{
            width: 36,
            height: 36,
            border: "1px solid var(--color-border)",
            borderRadius: "var(--radius-sm)",
            background: "transparent",
            cursor: "pointer",
            display: "flex",
            alignItems: "center",
            justifyContent: "center",
            color: "var(--color-text-muted)",
            transition: "all var(--transition)",
          }}
          onMouseEnter={(e) => {
            (e.currentTarget as HTMLButtonElement).style.background = "var(--color-bg)";
            (e.currentTarget as HTMLButtonElement).style.color = "var(--color-text-primary)";
          }}
          onMouseLeave={(e) => {
            (e.currentTarget as HTMLButtonElement).style.background = "transparent";
            (e.currentTarget as HTMLButtonElement).style.color = "var(--color-text-muted)";
          }}
          title="Cari"
        >
          <Search size={16} />
        </button>

        {/* Notification button */}
        <button
          id="topbar-notification"
          style={{
            width: 36,
            height: 36,
            border: "1px solid var(--color-border)",
            borderRadius: "var(--radius-sm)",
            background: "transparent",
            cursor: "pointer",
            display: "flex",
            alignItems: "center",
            justifyContent: "center",
            color: "var(--color-text-muted)",
            transition: "all var(--transition)",
            position: "relative",
          }}
          onMouseEnter={(e) => {
            (e.currentTarget as HTMLButtonElement).style.background = "var(--color-bg)";
            (e.currentTarget as HTMLButtonElement).style.color = "var(--color-text-primary)";
          }}
          onMouseLeave={(e) => {
            (e.currentTarget as HTMLButtonElement).style.background = "transparent";
            (e.currentTarget as HTMLButtonElement).style.color = "var(--color-text-muted)";
          }}
          title="Notifikasi"
        >
          <Bell size={16} />
          {/* Notification dot */}
          <span
            style={{
              position: "absolute",
              top: "8px",
              right: "8px",
              width: "6px",
              height: "6px",
              borderRadius: "50%",
              background: "var(--color-danger)",
              border: "1.5px solid white",
            }}
          />
        </button>
      </div>
    </header>
  );
}
