"use client";
// ============================================================
// PENJELASAN: Dashboard Overview Page — halaman utama setelah login.
//
// Menampilkan:
// 1. 4 KPI Cards (pemasukan, pengeluaran, profit, stok alert)
// 2. Tabel 5 transaksi terbaru
//
// Data diambil menggunakan TanStack Query hooks:
// - useFinancialSummary() → ringkasan keuangan
// - useRecentTransactions() → 5 transaksi terakhir
// - useInventorySummary() → jumlah stok rendah
//
// Hooks ini otomatis mengelola loading/error state.
// ============================================================

import { KpiCard } from "@/components/dashboard/KpiCard";
import { RecentTransactions } from "@/components/dashboard/RecentTransactions";
import { AIInsightSection } from "@/components/dashboard/AIInsightSection";
import { useFinancialSummary, useRecentTransactions } from "@/hooks/useTransactions";
import { useInventorySummary } from "@/hooks/useInventory";
import { formatIDR } from "@/lib/utils";
import {
  TrendingUp,
  TrendingDown,
  Wallet,
  AlertTriangle,
} from "lucide-react";

export default function DashboardPage() {
  const { data: summary, isLoading: summaryLoading } = useFinancialSummary();
  const { data: recentTx, isLoading: txLoading } = useRecentTransactions();
  const { data: invSummary, isLoading: invLoading } = useInventorySummary();

  return (
    <div style={{ display: "flex", flexDirection: "column", gap: "24px" }}>
      {/* ── AI Insight Section (proaktif AI analysis) ────────── */}
      <AIInsightSection />

      {/* ── KPI Cards Grid ───────────────────────────────────── */}
      <div
        style={{
          display: "grid",
          gridTemplateColumns: "repeat(auto-fit, minmax(220px, 1fr))",
          gap: "16px",
        }}
      >
        <KpiCard
          title="Total Pemasukan"
          value={summary ? formatIDR(summary.total_income) : "Rp 0"}
          subtitle="Bulan ini"
          icon={<TrendingUp size={18} />}
          color="success"
          isLoading={summaryLoading}
        />
        <KpiCard
          title="Total Pengeluaran"
          value={summary ? formatIDR(summary.total_expense) : "Rp 0"}
          subtitle="Bulan ini"
          icon={<TrendingDown size={18} />}
          color="danger"
          isLoading={summaryLoading}
        />
        <KpiCard
          title="Profit Bersih"
          value={summary ? formatIDR(summary.net_profit) : "Rp 0"}
          subtitle="Pemasukan - Pengeluaran"
          icon={<Wallet size={18} />}
          color="primary"
          trend={
            summary
              ? summary.net_profit > 0
                ? "up"
                : summary.net_profit < 0
                ? "down"
                : "neutral"
              : undefined
          }
          trendValue={
            summary && summary.total_income > 0
              ? `${((summary.net_profit / summary.total_income) * 100).toFixed(0)}% margin`
              : undefined
          }
          isLoading={summaryLoading}
        />
        <KpiCard
          title="Stok Rendah"
          value={invSummary ? String(invSummary.low_stock_count) : "0"}
          subtitle="Produk perlu restock"
          icon={<AlertTriangle size={18} />}
          color={invSummary && invSummary.low_stock_count > 0 ? "warning" : "primary"}
          isLoading={invLoading}
        />
      </div>

      {/* ── Content Grid: Recent Transactions ────────────────── */}
      <div
        style={{
          display: "grid",
          gridTemplateColumns: "1fr",
          gap: "16px",
        }}
      >
        <RecentTransactions
          transactions={recentTx ?? []}
          isLoading={txLoading}
        />
      </div>
    </div>
  );
}
