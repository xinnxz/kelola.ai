import type { Metadata } from "next";
import "./globals.css";
import { QueryProvider } from "@/providers/QueryProvider";

export const metadata: Metadata = {
  title: "Kelola.AI — Manajemen Bisnis UMKM dengan AI",
  description:
    "Platform AI untuk UMKM Indonesia. Kelola keuangan, stok, dan dapatkan insight bisnis secara otomatis.",
  keywords: ["UMKM", "manajemen bisnis", "keuangan", "inventori", "AI", "Indonesia"],
};

export default function RootLayout({
  children,
}: Readonly<{ children: React.ReactNode }>) {
  return (
    <html lang="id">
      <body>
        {/* QueryProvider membungkus seluruh app agar TanStack Query bisa dipakai di mana saja */}
        <QueryProvider>{children}</QueryProvider>
      </body>
    </html>
  );
}
