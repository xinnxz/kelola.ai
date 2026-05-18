"""
Kelola.AI — Insight Schemas
=============================
Pydantic schemas untuk AI-generated business insights di dashboard.

📚 KONSEP:
Insight = analisis proaktif AI tentang bisnis user. Berbeda dengan KPI Cards
(yang cuma angka mentah), insight menjelaskan "kenapa" di balik angka:

  KPI Card:  "Profit Bulan Ini: Rp 7.000.000"
  Insight:   "Profit naik 12% dari bulan lalu. Faktor utama: penjualan produk
              X meningkat 25%. Saran: pertahankan promo weekend yang lagi efektif."

4 jenis insight di dashboard:
1. trend         — arah profit/revenue/expense vs periode lalu
2. top_expenses  — top 3 kategori pengeluaran + analisis
3. health_score  — skor 0-100 kesehatan bisnis + label
4. recommendation — 1 saran tindakan paling impactful

🤖 NARRATIVE FIELD:
Setiap insight punya `narrative` yang di-generate AI (Gemini) berdasarkan
data deterministik. Kalau AI gagal, fallback ke template string angka.
"""

from datetime import datetime
from pydantic import BaseModel, Field


# ═══════════════════════════════════════════════════════════════
# 1) TREND INSIGHT
# ═══════════════════════════════════════════════════════════════

class TrendInsight(BaseModel):
    """
    Trend profit/revenue periode ini vs periode lalu.

    direction:
      - "up"   : profit naik > +2%
      - "down" : profit turun < -2%
      - "flat" : antara -2% s/d +2%
    """
    title: str = "Trend Profit"
    direction: str = Field(..., description="up | down | flat")
    change_pct: float = Field(..., description="Persen perubahan vs periode sebelumnya")
    current_value: float = Field(..., description="Profit periode ini (Rp)")
    previous_value: float = Field(..., description="Profit periode lalu (Rp)")
    narrative: str = Field(..., description="Penjelasan AI 1-2 kalimat")


# ═══════════════════════════════════════════════════════════════
# 2) TOP EXPENSES INSIGHT
# ═══════════════════════════════════════════════════════════════

class ExpenseCategoryItem(BaseModel):
    """Satu kategori pengeluaran dengan share-nya."""
    category: str
    amount: float = Field(..., description="Total pengeluaran kategori (Rp)")
    share_pct: float = Field(
        ..., description="Persentase dari total expense (0-100)"
    )


class TopExpensesInsight(BaseModel):
    """Top 3 kategori pengeluaran + narrative AI."""
    title: str = "Top Pengeluaran"
    items: list[ExpenseCategoryItem] = Field(default_factory=list)
    narrative: str = Field(..., description="Penjelasan AI tentang pengeluaran")


# ═══════════════════════════════════════════════════════════════
# 3) HEALTH SCORE INSIGHT
# ═══════════════════════════════════════════════════════════════

class HealthScoreBreakdown(BaseModel):
    """
    Breakdown skor kesehatan per komponen (0-100 masing-masing).

    Bobot dalam total score:
      profit_margin   40%
      revenue_growth  30%
      expense_control 20%
      cash_position   10%
    """
    profit_margin: float = Field(..., ge=0, le=100)
    revenue_growth: float = Field(..., ge=0, le=100)
    expense_control: float = Field(..., ge=0, le=100)
    cash_position: float = Field(..., ge=0, le=100)


class HealthScoreInsight(BaseModel):
    """
    Skor kesehatan bisnis 0-100.

    Label mapping:
      <30        : "Bahaya"
      30 - <50   : "Hati-hati"
      50 - <70   : "Cukup"
      70 - <85   : "Sehat"
      >=85       : "Sangat Sehat"
    """
    title: str = "Skor Kesehatan Bisnis"
    score: int = Field(..., ge=0, le=100)
    label: str = Field(
        ...,
        description="Bahaya | Hati-hati | Cukup | Sehat | Sangat Sehat",
    )
    breakdown: HealthScoreBreakdown
    narrative: str


# ═══════════════════════════════════════════════════════════════
# 4) RECOMMENDATION INSIGHT
# ═══════════════════════════════════════════════════════════════

class RecommendationInsight(BaseModel):
    """
    Satu saran tindakan paling impactful saat ini.

    action_chat_prompt:
      Kalau diisi, frontend bisa redirect ke /chat?prefill=<prompt>
      untuk lanjut diskusi dengan AI tentang rekomendasi ini.
    """
    title: str = "Saran Tindakan"
    narrative: str
    action_label: str | None = Field(
        None, description="Label tombol CTA (mis. 'Tanya AI lebih lanjut')"
    )
    action_chat_prompt: str | None = Field(
        None,
        description="Prefilled prompt untuk dilanjut di /chat",
    )


# ═══════════════════════════════════════════════════════════════
# BUNDLE & RESPONSE
# ═══════════════════════════════════════════════════════════════

class InsightsBundle(BaseModel):
    """Bundle 4 insight types — payload utama yang dikirim ke FE."""
    trend: TrendInsight
    top_expenses: TopExpensesInsight
    health_score: HealthScoreInsight
    recommendation: RecommendationInsight


class InsightsResponse(BaseModel):
    """
    Top-level response dari endpoint GET /api/insights/.

    from_cache:
      True kalau data di-serve dari in-memory cache (TTL 1 jam).
      False kalau fresh generate.
    """
    generated_at: datetime
    period: str = "this_month"
    from_cache: bool = False
    insights: InsightsBundle
