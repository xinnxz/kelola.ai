"use client";
// ============================================================
// PENJELASAN: Sidebar navigasi utama dashboard.
//
// Sidebar berisi semua menu navigasi: Dashboard, Transaksi,
// Inventori, dan AI Chat. Menggunakan `usePathname()` dari
// Next.js untuk tahu halaman mana yang sedang aktif dan 
// menandainya dengan warna biru.
//
// Kenapa pakai CSS langsung dan bukan Tailwind class?
// → Konsistensi dengan design tokens di globals.css. User
//   bisa ganti satu variable dan seluruh app berubah.
// ============================================================

import Link from "next/link";
import { usePathname } from "next/navigation";
import { useAuthStore } from "@/stores/authStore";
import {
  LayoutDashboard,
  ArrowLeftRight,
  Package,
  MessageSquare,
  LogOut,
  ChevronRight,
  TrendingUp,
} from "lucide-react";

// ── Daftar menu navigasi ──────────────────────────────────────
const NAV_ITEMS = [
  {
    href: "/dashboard",
    label: "Dashboard",
    icon: <LayoutDashboard size={18} />,
    id: "nav-dashboard",
  },
  {
    href: "/transactions",
    label: "Transaksi",
    icon: <ArrowLeftRight size={18} />,
    id: "nav-transactions",
  },
  {
    href: "/inventory",
    label: "Inventori",
    icon: <Package size={18} />,
    id: "nav-inventory",
  },
  {
    href: "/chat",
    label: "AI Chat",
    icon: <MessageSquare size={18} />,
    id: "nav-chat",
  },
];

export function Sidebar() {
  const pathname = usePathname();
  const { user, logout } = useAuthStore();

  return (
    <aside
      style={{
        width: "var(--sidebar-width)",
        height: "100vh",
        background: "var(--color-surface)",
        borderRight: "1px solid var(--color-border)",
        display: "flex",
        flexDirection: "column",
        position: "fixed",
        left: 0,
        top: 0,
        zIndex: 50,
      }}
    >
      {/* ── Logo ─────────────────────────────────────────────── */}
      <div
        style={{
          padding: "20px 18px",
          borderBottom: "1px solid var(--color-border)",
          display: "flex",
          alignItems: "center",
          gap: "10px",
        }}
      >
        <div
          style={{
            width: 34,
            height: 34,
            borderRadius: "8px",
            background: "var(--color-primary)",
            display: "flex",
            alignItems: "center",
            justifyContent: "center",
            color: "white",
            fontSize: "15px",
            fontWeight: 700,
            flexShrink: 0,
          }}
        >
          K
        </div>
        <div>
          <div
            style={{
              fontSize: "15px",
              fontWeight: 700,
              color: "var(--color-text-primary)",
              lineHeight: 1.2,
            }}
          >
            Kelola<span style={{ color: "var(--color-primary)" }}>.AI</span>
          </div>
          {user?.business_name && (
            <div
              style={{
                fontSize: "11px",
                color: "var(--color-text-muted)",
                marginTop: "2px",
                overflow: "hidden",
                textOverflow: "ellipsis",
                whiteSpace: "nowrap",
                maxWidth: "150px",
              }}
            >
              {user.business_name}
            </div>
          )}
        </div>
      </div>

      {/* ── Navigasi Utama ─────────────────────────────────── */}
      <nav style={{ flex: 1, padding: "12px 10px", overflowY: "auto" }}>
        <p
          style={{
            fontSize: "11px",
            fontWeight: 600,
            color: "var(--color-text-muted)",
            letterSpacing: "0.06em",
            textTransform: "uppercase",
            padding: "6px 8px",
            marginBottom: "4px",
          }}
        >
          Menu Utama
        </p>

        {NAV_ITEMS.map((item) => {
          const isActive = pathname === item.href || pathname.startsWith(item.href + "/");
          return (
            <Link
              key={item.href}
              id={item.id}
              href={item.href}
              style={{
                display: "flex",
                alignItems: "center",
                gap: "10px",
                padding: "9px 10px",
                borderRadius: "var(--radius-sm)",
                textDecoration: "none",
                marginBottom: "2px",
                background: isActive ? "var(--color-primary-light)" : "transparent",
                color: isActive
                  ? "var(--color-primary-hover)"
                  : "var(--color-text-secondary)",
                fontWeight: isActive ? 500 : 400,
                fontSize: "14px",
                transition: "all var(--transition)",
              }}
              onMouseEnter={(e) => {
                if (!isActive) {
                  (e.currentTarget as HTMLAnchorElement).style.background = "var(--color-bg)";
                  (e.currentTarget as HTMLAnchorElement).style.color = "var(--color-text-primary)";
                }
              }}
              onMouseLeave={(e) => {
                if (!isActive) {
                  (e.currentTarget as HTMLAnchorElement).style.background = "transparent";
                  (e.currentTarget as HTMLAnchorElement).style.color = "var(--color-text-secondary)";
                }
              }}
            >
              <span style={{ flexShrink: 0 }}>{item.icon}</span>
              <span style={{ flex: 1 }}>{item.label}</span>
              {isActive && (
                <ChevronRight size={14} style={{ flexShrink: 0, opacity: 0.5 }} />
              )}
            </Link>
          );
        })}

        {/* ── Divider ─────────────────────────────────────── */}
        <div
          style={{
            height: "1px",
            background: "var(--color-border)",
            margin: "12px 8px",
          }}
        />

        {/* ── Laporan (Coming Soon) ─────────────────────── */}
        <div
          style={{
            display: "flex",
            alignItems: "center",
            gap: "10px",
            padding: "9px 10px",
            borderRadius: "var(--radius-sm)",
            color: "var(--color-text-muted)",
            fontSize: "14px",
            opacity: 0.6,
          }}
        >
          <TrendingUp size={18} />
          <span style={{ flex: 1 }}>Laporan</span>
          <span
            style={{
              fontSize: "10px",
              fontWeight: 500,
              background: "var(--color-border)",
              color: "var(--color-text-muted)",
              padding: "2px 7px",
              borderRadius: "999px",
            }}
          >
            Soon
          </span>
        </div>
      </nav>

      {/* ── User Profile + Logout ──────────────────────────── */}
      <div
        style={{
          padding: "12px 10px",
          borderTop: "1px solid var(--color-border)",
        }}
      >
        {user && (
          <div
            style={{
              display: "flex",
              alignItems: "center",
              gap: "10px",
              padding: "8px 10px",
              borderRadius: "var(--radius-sm)",
              marginBottom: "4px",
            }}
          >
            {/* Avatar */}
            <div
              style={{
                width: 30,
                height: 30,
                borderRadius: "50%",
                background: "var(--color-primary-light)",
                color: "var(--color-primary)",
                display: "flex",
                alignItems: "center",
                justifyContent: "center",
                fontSize: "12px",
                fontWeight: 600,
                flexShrink: 0,
              }}
            >
              {user.email.charAt(0).toUpperCase()}
            </div>
            <div style={{ overflow: "hidden", flex: 1 }}>
              <div
                style={{
                  fontSize: "12px",
                  fontWeight: 500,
                  color: "var(--color-text-primary)",
                  overflow: "hidden",
                  textOverflow: "ellipsis",
                  whiteSpace: "nowrap",
                }}
              >
                {user.email}
              </div>
            </div>
          </div>
        )}

        <button
          id="btn-logout"
          onClick={logout}
          style={{
            display: "flex",
            alignItems: "center",
            gap: "10px",
            padding: "9px 10px",
            width: "100%",
            border: "none",
            background: "none",
            borderRadius: "var(--radius-sm)",
            cursor: "pointer",
            fontSize: "14px",
            color: "var(--color-text-muted)",
            transition: "all var(--transition)",
            fontFamily: "inherit",
          }}
          onMouseEnter={(e) => {
            (e.currentTarget as HTMLButtonElement).style.background = "#fee2e2";
            (e.currentTarget as HTMLButtonElement).style.color = "#991b1b";
          }}
          onMouseLeave={(e) => {
            (e.currentTarget as HTMLButtonElement).style.background = "none";
            (e.currentTarget as HTMLButtonElement).style.color = "var(--color-text-muted)";
          }}
        >
          <LogOut size={16} />
          Keluar
        </button>
      </div>
    </aside>
  );
}
