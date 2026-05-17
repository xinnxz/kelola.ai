// ============================================================
// PENJELASAN: KpiCard — kartu KPI di dashboard overview.
//
// Menampilkan satu metrik bisnis penting, misalnya:
// - Total Pemasukan: Rp 4,2jt  (↑ +12%)
// - Total Pengeluaran: Rp 1,8jt
// - Profit Bersih: Rp 2,4jt
//
// Props:
// - title: nama metrik
// - value: nilai formatnya (string, sudah diformat Rupiah)
// - subtitle: konteks tambahan (misal: "Bulan Mei 2026")
// - icon: ikon Lucide
// - trend: arah tren (+/-)
// - trendValue: persentase tren (misal: "+12%")
// - color: warna accent (success/danger/warning/primary)
// ============================================================

import { TrendingUp, TrendingDown } from "lucide-react";

type CardColor = "success" | "danger" | "warning" | "primary";

const COLOR_MAP: Record<
  CardColor,
  { bg: string; iconBg: string; iconColor: string }
> = {
  success: {
    bg: "var(--color-surface)",
    iconBg: "#d1fae5",
    iconColor: "#059669",
  },
  danger: {
    bg: "var(--color-surface)",
    iconBg: "#fee2e2",
    iconColor: "#dc2626",
  },
  warning: {
    bg: "var(--color-surface)",
    iconBg: "#fef3c7",
    iconColor: "#d97706",
  },
  primary: {
    bg: "var(--color-surface)",
    iconBg: "var(--color-primary-light)",
    iconColor: "var(--color-primary-hover)",
  },
};

interface KpiCardProps {
  title: string;
  value: string;
  subtitle?: string;
  icon: React.ReactNode;
  trend?: "up" | "down" | "neutral";
  trendValue?: string;
  color?: CardColor;
  isLoading?: boolean;
}

export function KpiCard({
  title,
  value,
  subtitle,
  icon,
  trend,
  trendValue,
  color = "primary",
  isLoading = false,
}: KpiCardProps) {
  const colors = COLOR_MAP[color];

  if (isLoading) {
    return (
      <div
        className="card"
        style={{ padding: "20px", display: "flex", flexDirection: "column", gap: "12px" }}
      >
        <div className="skeleton" style={{ height: "14px", width: "60%" }} />
        <div className="skeleton" style={{ height: "28px", width: "80%" }} />
        <div className="skeleton" style={{ height: "12px", width: "40%" }} />
      </div>
    );
  }

  return (
    <div
      className="card"
      style={{
        padding: "20px",
        background: colors.bg,
        transition: "box-shadow var(--transition), transform var(--transition)",
        cursor: "default",
      }}
      onMouseEnter={(e) => {
        (e.currentTarget as HTMLDivElement).style.boxShadow = "var(--shadow-md)";
        (e.currentTarget as HTMLDivElement).style.transform = "translateY(-1px)";
      }}
      onMouseLeave={(e) => {
        (e.currentTarget as HTMLDivElement).style.boxShadow = "var(--shadow-sm)";
        (e.currentTarget as HTMLDivElement).style.transform = "translateY(0)";
      }}
    >
      {/* Header row: judul + ikon */}
      <div
        style={{
          display: "flex",
          justifyContent: "space-between",
          alignItems: "flex-start",
          marginBottom: "12px",
        }}
      >
        <span
          style={{
            fontSize: "13px",
            fontWeight: 500,
            color: "var(--color-text-secondary)",
          }}
        >
          {title}
        </span>
        <div
          style={{
            width: 36,
            height: 36,
            borderRadius: "8px",
            background: colors.iconBg,
            color: colors.iconColor,
            display: "flex",
            alignItems: "center",
            justifyContent: "center",
            flexShrink: 0,
          }}
        >
          {icon}
        </div>
      </div>

      {/* Nilai utama */}
      <div
        style={{
          fontSize: "24px",
          fontWeight: 700,
          color: "var(--color-text-primary)",
          letterSpacing: "-0.5px",
          marginBottom: "6px",
        }}
      >
        {value}
      </div>

      {/* Subtitle + trend */}
      <div
        style={{
          display: "flex",
          alignItems: "center",
          justifyContent: "space-between",
          gap: "8px",
        }}
      >
        {subtitle && (
          <span style={{ fontSize: "12px", color: "var(--color-text-muted)" }}>
            {subtitle}
          </span>
        )}
        {trend && trendValue && (
          <div
            style={{
              display: "flex",
              alignItems: "center",
              gap: "3px",
              fontSize: "12px",
              fontWeight: 500,
              color:
                trend === "up"
                  ? "var(--color-success)"
                  : trend === "down"
                  ? "var(--color-danger)"
                  : "var(--color-text-muted)",
            }}
          >
            {trend === "up" ? (
              <TrendingUp size={13} />
            ) : trend === "down" ? (
              <TrendingDown size={13} />
            ) : null}
            {trendValue}
          </div>
        )}
      </div>
    </div>
  );
}
