"use client";
// ============================================================
// PENJELASAN: AIInsightCard — reusable card untuk AI-generated insights.
//
// Berbeda dari KpiCard (cuma angka), card ini punya:
// - Title + icon
// - Optional main value (e.g. "+12%", "Score 78") atau custom body
// - AI narrative (sparkle icon + 1-2 kalimat penjelasan)
// - Optional CTA button (untuk recommendation card)
//
// VARIAN:
// - "primary": untuk informational/recommendation
// - "success" : untuk trend up / health bagus
// - "danger"  : untuk trend down / health buruk
// - "warning" : untuk top expenses (cautionary)
// ============================================================

import { ReactNode } from "react";
import { Sparkles } from "lucide-react";

type AccentColor = "primary" | "success" | "danger" | "warning";

const ACCENT_MAP: Record<
  AccentColor,
  { bg: string; text: string }
> = {
  primary: { bg: "#eff6ff", text: "#3b82f6" },
  success: { bg: "#ecfdf5", text: "#10b981" },
  danger: { bg: "#fef2f2", text: "#ef4444" },
  warning: { bg: "#fffbeb", text: "#f59e0b" },
};

interface AIInsightCardProps {
  title: string;
  icon: ReactNode;
  accentColor: AccentColor;
  /** Main metric (e.g. "+12%", "Score 78"). Hide kalau pakai `body`. */
  mainValue?: ReactNode;
  /** Optional secondary subtitle below mainValue. */
  subtitle?: string;
  /** AI-generated narrative (sparkle marker + max 2 lines). */
  narrative: string;
  /** Custom body — overrides mainValue. Untuk card seperti top expenses list. */
  body?: ReactNode;
  /** Optional action click handler — make card clickable. */
  onAction?: () => void;
  /** Label tombol CTA. Kalau diisi, tampil tombol di bottom. */
  actionLabel?: string;
  isLoading?: boolean;
}

export function AIInsightCard({
  title,
  icon,
  accentColor,
  mainValue,
  subtitle,
  narrative,
  body,
  onAction,
  actionLabel,
  isLoading,
}: AIInsightCardProps) {
  const c = ACCENT_MAP[accentColor];

  if (isLoading) {
    return (
      <div
        className="card"
        style={{ padding: 16, minHeight: 180, display: "flex", flexDirection: "column", gap: 12 }}
      >
        <div style={{ display: "flex", gap: 12 }}>
          <div className="skeleton" style={{ width: 36, height: 36, borderRadius: 10 }} />
          <div style={{ flex: 1 }}>
            <div className="skeleton" style={{ height: 12, width: "60%", marginBottom: 8 }} />
            <div className="skeleton" style={{ height: 22, width: "40%" }} />
          </div>
        </div>
        <div className="skeleton" style={{ height: 60, width: "100%", borderRadius: 8 }} />
      </div>
    );
  }

  const isClickable = !!onAction;

  return (
    <div
      className="card"
      role={isClickable ? "button" : undefined}
      tabIndex={isClickable ? 0 : undefined}
      style={{
        padding: 16,
        display: "flex",
        flexDirection: "column",
        gap: 12,
        minHeight: 180,
        cursor: isClickable ? "pointer" : "default",
        transition: "transform 0.15s, box-shadow 0.15s",
      }}
      onClick={isClickable ? onAction : undefined}
      onKeyDown={(e) => {
        if (!isClickable) return;
        if (e.key === "Enter" || e.key === " ") {
          e.preventDefault();
          onAction!();
        }
      }}
      onMouseEnter={(e) => {
        if (!isClickable) return;
        (e.currentTarget as HTMLDivElement).style.transform = "translateY(-2px)";
        (e.currentTarget as HTMLDivElement).style.boxShadow = "var(--shadow-md)";
      }}
      onMouseLeave={(e) => {
        (e.currentTarget as HTMLDivElement).style.transform = "translateY(0)";
        (e.currentTarget as HTMLDivElement).style.boxShadow = "var(--shadow-sm)";
      }}
    >
      {/* Header */}
      <div style={{ display: "flex", gap: 12, alignItems: "flex-start" }}>
        <div
          style={{
            width: 36,
            height: 36,
            borderRadius: 10,
            background: c.bg,
            color: c.text,
            display: "flex",
            alignItems: "center",
            justifyContent: "center",
            flexShrink: 0,
          }}
        >
          {icon}
        </div>
        <div style={{ flex: 1, minWidth: 0 }}>
          <p
            style={{
              fontSize: 12,
              color: "var(--color-text-muted)",
              marginBottom: 4,
              fontWeight: 500,
            }}
          >
            {title}
          </p>
          {mainValue !== undefined && mainValue !== null && (
            <p
              style={{
                fontSize: 22,
                fontWeight: 700,
                color: "var(--color-text-primary)",
                lineHeight: 1.2,
                letterSpacing: "-0.3px",
                wordBreak: "break-word",
              }}
            >
              {mainValue}
            </p>
          )}
          {subtitle && (
            <p
              style={{
                fontSize: 11,
                color: "var(--color-text-muted)",
                marginTop: 2,
              }}
            >
              {subtitle}
            </p>
          )}
        </div>
      </div>

      {/* Optional custom body (e.g. expenses list) */}
      {body}

      {/* AI Narrative */}
      <div
        style={{
          display: "flex",
          gap: 6,
          alignItems: "flex-start",
          padding: 10,
          borderRadius: 8,
          background: "rgba(99,102,241,0.04)",
          fontSize: 12,
          color: "var(--color-text-secondary)",
          lineHeight: 1.5,
          flex: 1,
        }}
      >
        <Sparkles
          size={14}
          color="var(--color-primary)"
          style={{ flexShrink: 0, marginTop: 2 }}
        />
        <span>{narrative}</span>
      </div>

      {/* CTA */}
      {actionLabel && onAction && (
        <button
          type="button"
          style={{
            alignSelf: "flex-start",
            fontSize: 12,
            color: "var(--color-primary)",
            background: "transparent",
            border: "none",
            cursor: "pointer",
            padding: 0,
            fontWeight: 600,
          }}
          onClick={(e) => {
            e.stopPropagation();
            onAction();
          }}
        >
          {actionLabel} →
        </button>
      )}
    </div>
  );
}
