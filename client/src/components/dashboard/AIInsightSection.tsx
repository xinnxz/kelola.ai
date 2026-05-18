"use client";
// ============================================================
// PENJELASAN: AIInsightSection — bagian "wow moment" di dashboard.
//
// Render 4 AI insight cards di atas KPI cards:
// 1. Trend Profit (direction up/down/flat + change_pct)
// 2. Top Pengeluaran (top 3 kategori + share %)
// 3. Skor Kesehatan (0-100 + label)
// 4. Saran Tindakan (recommendation + CTA "Tanya AI")
//
// Klik card recommendation → navigate ke /chat?prefill=<question>
// supaya user bisa lanjut diskusi dengan AI tentang saran tersebut.
//
// LOADING: skeleton 4 cards (saat first cold load ~5-8 detik)
// ERROR  : friendly banner dengan tombol retry
// EMPTY  : backend return placeholder bundle dengan narrative edukatif
// ============================================================

import { useRouter } from "next/navigation";
import {
  useInsights,
  useRefreshInsights,
} from "@/hooks/useInsights";
import { AIInsightCard } from "./AIInsightCard";
import { formatIDR } from "@/lib/utils";
import {
  TrendingUp,
  TrendingDown,
  Minus,
  Receipt,
  Activity,
  Lightbulb,
  RefreshCw,
  AlertCircle,
  Brain,
} from "lucide-react";

export function AIInsightSection() {
  const router = useRouter();
  const { data, isLoading, isError, refetch, isFetching } = useInsights();
  const refresh = useRefreshInsights();

  // Error state
  if (isError) {
    return (
      <div
        className="card"
        style={{
          padding: 16,
          display: "flex",
          alignItems: "center",
          gap: 10,
        }}
      >
        <AlertCircle size={20} color="var(--color-danger)" />
        <span style={{ flex: 1, fontSize: 13, color: "var(--color-text-secondary)" }}>
          Gagal memuat AI insight. Cek konfigurasi GEMINI_API_KEY atau koneksi.
        </span>
        <button
          onClick={() => refetch()}
          className="btn-secondary"
          style={{ fontSize: 12, padding: "6px 12px" }}
        >
          Coba lagi
        </button>
      </div>
    );
  }

  const showSkeleton = isLoading && !data;
  const i = data?.insights;
  const isRefreshing = refresh.isPending || isFetching;

  return (
    <section style={{ display: "flex", flexDirection: "column", gap: 12 }}>
      {/* Section header dengan refresh button */}
      <div
        style={{
          display: "flex",
          alignItems: "center",
          justifyContent: "space-between",
          gap: 12,
        }}
      >
        <h2
          style={{
            fontSize: 14,
            fontWeight: 600,
            color: "var(--color-text-secondary)",
            display: "flex",
            alignItems: "center",
            gap: 8,
          }}
        >
          <Brain size={16} color="var(--color-primary)" />
          AI Insight
          {data?.from_cache && (
            <span
              style={{
                fontSize: 11,
                color: "var(--color-text-muted)",
                fontWeight: 400,
                marginLeft: 4,
              }}
              title={`Generated ${new Date(data.generated_at).toLocaleTimeString("id-ID")}`}
            >
              · cached
            </span>
          )}
        </h2>
        <button
          onClick={() => refresh.mutate("this_month")}
          disabled={isRefreshing}
          className="btn-secondary"
          style={{
            fontSize: 12,
            padding: "6px 10px",
            display: "flex",
            alignItems: "center",
            gap: 5,
          }}
          title="Regenerate insight (invalidate cache)"
        >
          <RefreshCw
            size={12}
            style={{
              animation: isRefreshing ? "spin 1s linear infinite" : undefined,
            }}
          />
          Refresh
        </button>
      </div>

      {/* 4-card grid */}
      <div
        style={{
          display: "grid",
          gridTemplateColumns: "repeat(auto-fit, minmax(260px, 1fr))",
          gap: 12,
        }}
      >
        {/* 1. Trend Profit Card */}
        <AIInsightCard
          isLoading={showSkeleton}
          title="Trend Profit"
          icon={
            i?.trend.direction === "up" ? (
              <TrendingUp size={18} />
            ) : i?.trend.direction === "down" ? (
              <TrendingDown size={18} />
            ) : (
              <Minus size={18} />
            )
          }
          accentColor={
            i?.trend.direction === "up"
              ? "success"
              : i?.trend.direction === "down"
              ? "danger"
              : "primary"
          }
          mainValue={
            i
              ? `${i.trend.change_pct >= 0 ? "+" : ""}${i.trend.change_pct.toFixed(1)}%`
              : undefined
          }
          subtitle={i ? `${formatIDR(i.trend.current_value)} periode ini` : undefined}
          narrative={i?.trend.narrative ?? ""}
        />

        {/* 2. Top Expenses Card */}
        <AIInsightCard
          isLoading={showSkeleton}
          title="Top Pengeluaran"
          icon={<Receipt size={18} />}
          accentColor="warning"
          narrative={i?.top_expenses.narrative ?? ""}
          body={
            i && i.top_expenses.items.length > 0 ? (
              <ul style={{ listStyle: "none", padding: 0, margin: 0, fontSize: 13 }}>
                {i.top_expenses.items.slice(0, 3).map((item) => (
                  <li
                    key={item.category}
                    style={{
                      display: "flex",
                      justifyContent: "space-between",
                      alignItems: "center",
                      gap: 6,
                      padding: "4px 0",
                      borderBottom: "1px solid var(--color-border)",
                    }}
                  >
                    <span
                      style={{
                        color: "var(--color-text-primary)",
                        overflow: "hidden",
                        textOverflow: "ellipsis",
                        whiteSpace: "nowrap",
                      }}
                    >
                      {item.category}
                    </span>
                    <span
                      style={{
                        color: "var(--color-text-muted)",
                        fontWeight: 600,
                        flexShrink: 0,
                      }}
                    >
                      {formatIDR(item.amount)}
                      <span
                        style={{
                          fontSize: 10,
                          marginLeft: 4,
                          opacity: 0.7,
                        }}
                      >
                        ({item.share_pct.toFixed(0)}%)
                      </span>
                    </span>
                  </li>
                ))}
              </ul>
            ) : i ? (
              <p style={{ fontSize: 12, color: "var(--color-text-muted)" }}>
                Belum ada pengeluaran tercatat di periode ini.
              </p>
            ) : null
          }
        />

        {/* 3. Health Score Card */}
        <AIInsightCard
          isLoading={showSkeleton}
          title="Skor Kesehatan"
          icon={<Activity size={18} />}
          accentColor={
            i
              ? i.health_score.score >= 70
                ? "success"
                : i.health_score.score >= 50
                ? "primary"
                : "danger"
              : "primary"
          }
          mainValue={i ? `${i.health_score.score}` : undefined}
          subtitle={i?.health_score.label}
          narrative={i?.health_score.narrative ?? ""}
        />

        {/* 4. Recommendation Card */}
        <AIInsightCard
          isLoading={showSkeleton}
          title={i?.recommendation.title ?? "Saran Tindakan"}
          icon={<Lightbulb size={18} />}
          accentColor="primary"
          narrative={i?.recommendation.narrative ?? ""}
          actionLabel={i?.recommendation.action_label ?? undefined}
          onAction={
            i?.recommendation.action_chat_prompt
              ? () => {
                  const q = encodeURIComponent(
                    i.recommendation.action_chat_prompt!
                  );
                  router.push(`/chat?prefill=${q}`);
                }
              : undefined
          }
        />
      </div>

      <style>{`
        @keyframes spin { to { transform: rotate(360deg); } }
      `}</style>
    </section>
  );
}
