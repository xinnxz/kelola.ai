// ============================================================
// PENJELASAN: Helper functions yang dipakai di seluruh aplikasi.
//
// `formatIDR`: Format angka menjadi mata uang Rupiah.
//   Contoh: formatIDR(4200000) → "Rp 4.200.000"
//
// `formatDate`: Format string ISO ke tanggal Indonesia.
//   Contoh: formatDate("2026-05-17") → "17 Mei 2026"
//
// `cn`: Gabungkan class Tailwind tanpa konflik.
//   Diperlukan karena Tailwind bisa punya kelas yang saling
//   override, `clsx` memastikan hanya satu yang berlaku.
// ============================================================

import { clsx, type ClassValue } from "clsx";
import { format } from "date-fns";
import { id as localeId } from "date-fns/locale";

// Gabungkan Tailwind classes dengan aman (tanpa duplikasi/konflik)
export function cn(...inputs: ClassValue[]): string {
  return clsx(inputs);
}

// Format angka ke Rupiah
// Contoh: 4200000 → "Rp 4.200.000"
export function formatIDR(amount: number): string {
  return new Intl.NumberFormat("id-ID", {
    style: "currency",
    currency: "IDR",
    minimumFractionDigits: 0,
    maximumFractionDigits: 0,
  }).format(amount);
}

// Format ISO date string ke bahasa Indonesia
// Contoh: "2026-05-17" → "17 Mei 2026"
export function formatDate(dateStr: string): string {
  try {
    return format(new Date(dateStr), "dd MMM yyyy", { locale: localeId });
  } catch {
    return dateStr;
  }
}

// Format angka ke singkatan (untuk KPI cards)
// Contoh: 4200000 → "4,2jt" | 850000000 → "850jt"
export function formatCompact(amount: number): string {
  if (amount >= 1_000_000_000) {
    return `${(amount / 1_000_000_000).toFixed(1)}M`;
  }
  if (amount >= 1_000_000) {
    return `${(amount / 1_000_000).toFixed(1)}jt`;
  }
  if (amount >= 1_000) {
    return `${(amount / 1_000).toFixed(0)}rb`;
  }
  return amount.toString();
}

// Warna berdasarkan tipe transaksi
export function transactionColor(type: "income" | "expense"): string {
  return type === "income" ? "text-emerald-600" : "text-red-500";
}

// Singkat kategori untuk label
export function capitalize(str: string): string {
  if (!str) return "";
  return str.charAt(0).toUpperCase() + str.slice(1);
}
