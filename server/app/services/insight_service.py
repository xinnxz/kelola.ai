"""
Kelola.AI — Insight Service
=============================
Generate proactive AI insights untuk dashboard.

📚 ARSITEKTUR:
InsightService orchestrate 3 layer:
1. **Calculation** (deterministic, Python)
   - FinanceService.get_financial_summary untuk periode ini & lalu
   - Aggregate top expenses by category via SQL
   - Health score formula tertimbang (4 komponen)
   - Recommendation picker rule-based
2. **AI Narrative** (Gemini)
   - Per insight, single-turn AI call yang generate 1-2 kalimat narasi
   - Parallel via asyncio.gather (4 calls concurrent)
   - Fallback ke template string kalau AI gagal
3. **Cache** (in-memory)
   - Key: f"{business_id}:{period}"
   - TTL 1 jam (default)
   - Invalidate manual via InsightService.invalidate(business_id)

🔒 MULTI-TENANCY:
Semua method WAJIB pass business_id. Cache key include business_id.

⚙️ PERFORMANCE TARGET:
- Cold (no cache): < 8 detik (4 paralel AI calls + DB queries)
- Warm (cached):  < 100ms
"""

import time
import asyncio
import logging
import uuid
from datetime import datetime, timezone, timedelta
from decimal import Decimal

from sqlalchemy import select, func, and_
from sqlalchemy.ext.asyncio import AsyncSession

import google.generativeai as genai
from google.generativeai.types import GenerationConfig

from app.core.config import get_settings
from app.models.transaction import Transaction
from app.services.finance_service import FinanceService
from app.services.ai_engine import ai_engine, AIConfigError
from app.schemas.insight import (
    TrendInsight,
    TopExpensesInsight,
    ExpenseCategoryItem,
    HealthScoreInsight,
    HealthScoreBreakdown,
    RecommendationInsight,
    InsightsBundle,
)

logger = logging.getLogger(__name__)


def _to_float(x) -> float:
    """Aman convert Decimal/None/etc ke float."""
    if x is None:
        return 0.0
    if isinstance(x, Decimal):
        return float(x)
    try:
        return float(x)
    except (TypeError, ValueError):
        return 0.0


def _clip(value: float, lo: float = 0.0, hi: float = 100.0) -> float:
    """Clamp value ke range [lo, hi]."""
    return max(lo, min(hi, value))


class InsightService:
    """
    Service untuk generate dashboard insights.

    📦 PUBLIC API:
    - `await generate_all(db, business_id, period)` → (InsightsBundle, from_cache: bool)
    - `await has_data(db, business_id)` → bool
    - `empty_state_bundle()` → InsightsBundle (untuk new business)
    - `invalidate(business_id)` → clear cache

    🔒 Cache shared di class-level (single-process). Pindah ke Redis di Phase 5+.
    """

    # In-memory cache: key → (expires_at_unix_ts, InsightsBundle)
    _cache: dict[str, tuple[float, InsightsBundle]] = {}
    _CACHE_TTL_SECONDS = 3600  # 1 jam

    # ═══════════════════════════════════════════════════════════
    # CACHE HELPERS
    # ═══════════════════════════════════════════════════════════

    @classmethod
    def _cache_key(cls, business_id: uuid.UUID, period: str) -> str:
        return f"{business_id}:{period}"

    @classmethod
    def _get_cached(cls, key: str) -> InsightsBundle | None:
        entry = cls._cache.get(key)
        if not entry:
            return None
        expires_at, val = entry
        if time.time() > expires_at:
            cls._cache.pop(key, None)
            return None
        return val

    @classmethod
    def _set_cached(cls, key: str, val: InsightsBundle) -> None:
        cls._cache[key] = (time.time() + cls._CACHE_TTL_SECONDS, val)

    @classmethod
    def invalidate(cls, business_id: uuid.UUID) -> int:
        """Hapus semua cache entries untuk business ini. Return jumlah entry dihapus."""
        prefix = f"{business_id}:"
        to_del = [k for k in cls._cache if k.startswith(prefix)]
        for k in to_del:
            cls._cache.pop(k, None)
        return len(to_del)

    # ═══════════════════════════════════════════════════════════
    # PERIOD HELPERS
    # ═══════════════════════════════════════════════════════════

    @staticmethod
    def _period_dates(period: str) -> tuple[datetime, datetime]:
        """Return (start, end) untuk period yang diminta."""
        now = datetime.now(timezone.utc)
        today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)

        if period == "this_month":
            start = today_start.replace(day=1)
            return start, now
        if period == "last_month":
            first_this = today_start.replace(day=1)
            last_prev = first_this - timedelta(seconds=1)
            first_prev = last_prev.replace(
                day=1, hour=0, minute=0, second=0, microsecond=0
            )
            return first_prev, last_prev
        if period == "this_year":
            start = today_start.replace(month=1, day=1)
            return start, now
        # default fallback
        start = today_start.replace(day=1)
        return start, now

    @staticmethod
    def _prev_period_dates(period: str) -> tuple[datetime, datetime]:
        """Return (start, end) untuk periode SEBELUM `period` (untuk komparasi)."""
        now = datetime.now(timezone.utc)
        today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)

        if period == "this_month":
            first_this = today_start.replace(day=1)
            last_prev = first_this - timedelta(seconds=1)
            first_prev = last_prev.replace(
                day=1, hour=0, minute=0, second=0, microsecond=0
            )
            return first_prev, last_prev
        if period == "last_month":
            first_this = today_start.replace(day=1)
            last_prev = first_this - timedelta(seconds=1)
            first_prev = last_prev.replace(
                day=1, hour=0, minute=0, second=0, microsecond=0
            )
            last_prev_prev = first_prev - timedelta(seconds=1)
            first_prev_prev = last_prev_prev.replace(
                day=1, hour=0, minute=0, second=0, microsecond=0
            )
            return first_prev_prev, last_prev_prev
        if period == "this_year":
            start = today_start.replace(month=1, day=1)
            prev_year_start = start.replace(year=start.year - 1)
            prev_year_end = start - timedelta(seconds=1)
            return prev_year_start, prev_year_end
        # default
        return InsightService._prev_period_dates("this_month")

    # ═══════════════════════════════════════════════════════════
    # CALCULATION (DETERMINISTIC)
    # ═══════════════════════════════════════════════════════════

    @staticmethod
    async def has_data(db: AsyncSession, business_id: uuid.UUID) -> bool:
        """Cek cepat apakah business punya minimal 1 transaksi."""
        result = await db.execute(
            select(func.count(Transaction.id))
            .where(Transaction.business_id == business_id)
            .limit(1)
        )
        return (result.scalar() or 0) > 0

    @staticmethod
    async def _calc_top_expenses(
        db: AsyncSession,
        business_id: uuid.UUID,
        start: datetime,
        end: datetime,
        top_n: int = 3,
    ) -> list[ExpenseCategoryItem]:
        """Aggregate expenses per category, return top N + share_pct."""
        # Per-category SUM
        query = (
            select(
                Transaction.category,
                func.coalesce(func.sum(Transaction.amount), Decimal("0")).label(
                    "total"
                ),
            )
            .where(
                and_(
                    Transaction.business_id == business_id,
                    Transaction.type == "expense",
                    Transaction.recorded_at >= start,
                    Transaction.recorded_at <= end,
                )
            )
            .group_by(Transaction.category)
            .order_by(func.sum(Transaction.amount).desc())
            .limit(top_n)
        )
        result = await db.execute(query)
        rows = result.all()

        # Hitung total semua expense (untuk share_pct)
        total_query = (
            select(func.coalesce(func.sum(Transaction.amount), Decimal("0")))
            .where(
                and_(
                    Transaction.business_id == business_id,
                    Transaction.type == "expense",
                    Transaction.recorded_at >= start,
                    Transaction.recorded_at <= end,
                )
            )
        )
        total_result = await db.execute(total_query)
        total_expense = _to_float(total_result.scalar())

        items: list[ExpenseCategoryItem] = []
        for row in rows:
            cat = row.category or "Lainnya"
            amount = _to_float(row.total)
            share = (amount / total_expense * 100.0) if total_expense > 0 else 0.0
            items.append(
                ExpenseCategoryItem(
                    category=cat,
                    amount=amount,
                    share_pct=round(share, 1),
                )
            )
        return items

    @staticmethod
    def _calc_trend(curr_summary, prev_summary) -> dict:
        """
        Hitung trend profit periode ini vs lalu.

        Return dict siap untuk TrendInsight constructor (kecuali narrative).
        """
        curr_profit = _to_float(getattr(curr_summary, "profit", 0))
        prev_profit = _to_float(getattr(prev_summary, "profit", 0))

        # Hitung percent change relatif ke abs(prev). Hindari div-zero.
        if abs(prev_profit) < 0.01:
            # Periode lalu profit ~0 → tampilkan as "new business" / "no comparison"
            # Pakai 0 sebagai change_pct dengan direction flat (atau up kalau curr positif)
            if curr_profit > 0:
                change_pct = 100.0
                direction = "up"
            elif curr_profit < 0:
                change_pct = -100.0
                direction = "down"
            else:
                change_pct = 0.0
                direction = "flat"
        else:
            change_pct = (curr_profit - prev_profit) / abs(prev_profit) * 100.0
            if change_pct > 2:
                direction = "up"
            elif change_pct < -2:
                direction = "down"
            else:
                direction = "flat"

        return {
            "direction": direction,
            "change_pct": round(change_pct, 1),
            "current_value": curr_profit,
            "previous_value": prev_profit,
        }

    @staticmethod
    def _calc_health_score(
        curr_summary, prev_summary, top_expenses_total: float
    ) -> dict:
        """
        Hitung health score 0-100.

        FORMULA (bobot total 100%):
        - profit_margin   40% : profit / revenue, dimapping 0% margin → 0, 50% margin → 100
        - revenue_growth  30% : pct growth vs prev, dimapping -50% → 0, +50% → 100
        - expense_control 20% : expense vs prev, dimapping +50% → 0, -10% → 100
        - cash_position   10% : profit vs current expense, dimapping 0x → 0, 1x → 100

        Edge cases:
        - prev_rev = 0 (bisnis baru): growth = 50 (neutral)
        - profit < 0: profit_margin = 0
        - curr_exp = 0: cash_position = 100 (no expense = healthy by default)
        """
        curr_rev = _to_float(getattr(curr_summary, "total_revenue", 0))
        curr_exp = _to_float(getattr(curr_summary, "total_expense", 0))
        curr_profit = _to_float(getattr(curr_summary, "profit", 0))
        prev_rev = _to_float(getattr(prev_summary, "total_revenue", 0))
        prev_exp = _to_float(getattr(prev_summary, "total_expense", 0))

        # 1. Profit margin
        if curr_rev > 0 and curr_profit > 0:
            margin_pct = curr_profit / curr_rev * 100.0
            profit_margin = _clip(margin_pct * 2.0)  # 50% margin → 100
        else:
            profit_margin = 0.0

        # 2. Revenue growth
        if prev_rev > 0:
            growth_pct = (curr_rev / prev_rev - 1.0) * 100.0
            revenue_growth = _clip(growth_pct + 50.0)  # -50% → 0, +50% → 100
        else:
            revenue_growth = 50.0  # neutral untuk bisnis baru

        # 3. Expense control (turun = bagus)
        if prev_exp > 0:
            exp_change_pct = (curr_exp / prev_exp - 1.0) * 100.0
            # +50% → 0 (boros banget), -10% → 100 (hemat)
            # Linear: score = 100 - (exp_change_pct + 10) / 60 * 100, clamped
            expense_control = _clip(100.0 - (exp_change_pct + 10.0) / 60.0 * 100.0)
        else:
            expense_control = 50.0

        # 4. Cash position (profit relatif ke expense saat ini)
        if curr_exp > 0:
            cash_position = _clip(curr_profit / curr_exp * 100.0)
        else:
            cash_position = 100.0 if curr_profit >= 0 else 0.0

        score = round(
            profit_margin * 0.40
            + revenue_growth * 0.30
            + expense_control * 0.20
            + cash_position * 0.10
        )
        score = int(_clip(score, 0, 100))

        if score < 30:
            label = "Bahaya"
        elif score < 50:
            label = "Hati-hati"
        elif score < 70:
            label = "Cukup"
        elif score < 85:
            label = "Sehat"
        else:
            label = "Sangat Sehat"

        return {
            "score": score,
            "label": label,
            "breakdown": HealthScoreBreakdown(
                profit_margin=round(profit_margin, 1),
                revenue_growth=round(revenue_growth, 1),
                expense_control=round(expense_control, 1),
                cash_position=round(cash_position, 1),
            ),
        }

    @staticmethod
    def _pick_recommendation(
        trend_data: dict,
        top_expenses: list[ExpenseCategoryItem],
        health_data: dict,
    ) -> dict:
        """
        Pilih saran tindakan paling impactful (rule-based, deterministik).

        Return dict siap untuk RecommendationInsight constructor (kecuali narrative).
        """
        score = health_data.get("score", 50)
        direction = trend_data.get("direction", "flat")
        change_pct = trend_data.get("change_pct", 0.0)

        # Rule 1: Health buruk → focus ke expense control
        if score < 50:
            top_cat = top_expenses[0].category if top_expenses else "operasional"
            return {
                "title": "Kendalikan Pengeluaran",
                "_seed": (
                    f"Skor kesehatan bisnis sedang rendah ({score}/100). "
                    f"Pengeluaran terbesar di kategori '{top_cat}'. "
                    f"Coba tinjau apakah ada yang bisa dikurangi."
                ),
                "action_label": "Tanya AI cara hemat",
                "action_chat_prompt": (
                    f"Pengeluaran '{top_cat}' jadi yang terbesar bulan ini. "
                    "Beri saran konkret cara menguranginya tanpa mengganggu operasional."
                ),
            }

        # Rule 2: Satu kategori dominan (>35%) → diversifikasi/cek
        if top_expenses and top_expenses[0].share_pct > 35:
            cat = top_expenses[0].category
            share = top_expenses[0].share_pct
            return {
                "title": "Pengeluaran Terkonsentrasi",
                "_seed": (
                    f"Kategori '{cat}' menyerap {share:.0f}% dari total pengeluaran. "
                    "Pertimbangkan apakah ini wajar atau ada ruang efisiensi."
                ),
                "action_label": "Diskusi dengan AI",
                "action_chat_prompt": (
                    f"Pengeluaran kategori '{cat}' mencapai {share:.0f}% dari total "
                    "pengeluaran. Apakah ini wajar untuk bisnis seperti saya? "
                    "Apa yang bisa diefisienkan?"
                ),
            }

        # Rule 3: Trend positif kuat → scale up
        if direction == "up" and change_pct > 20:
            return {
                "title": "Momentum Positif",
                "_seed": (
                    f"Profit naik {change_pct:.1f}% — momentum yang bagus! "
                    "Pertimbangkan untuk meningkatkan stok atau ekspansi promo."
                ),
                "action_label": "Tanya strategi scale-up",
                "action_chat_prompt": (
                    f"Profit bulan ini naik {change_pct:.1f}%. "
                    "Apa langkah konkret untuk memanfaatkan momentum ini?"
                ),
            }

        # Rule 4: Trend negatif → diagnose
        if direction == "down":
            return {
                "title": "Profit Menurun",
                "_seed": (
                    f"Profit turun {abs(change_pct):.1f}% dari periode sebelumnya. "
                    "Cek apakah karena revenue turun atau expense naik."
                ),
                "action_label": "Analisa penyebab",
                "action_chat_prompt": (
                    f"Profit saya turun {abs(change_pct):.1f}% bulan ini. "
                    "Bantu saya analisa apa penyebab utamanya."
                ),
            }

        # Default: maintain
        return {
            "title": "Pertahankan Kinerja",
            "_seed": (
                f"Skor kesehatan {score}/100 — bisnis dalam kondisi stabil. "
                "Tinjau performa minggu ini secara reguler untuk konsistensi."
            ),
            "action_label": "Diskusi target",
            "action_chat_prompt": (
                "Bisnis saya stabil. Bantu saya bikin target konkret untuk bulan depan."
            ),
        }

    # ═══════════════════════════════════════════════════════════
    # AI NARRATIVE GENERATION
    # ═══════════════════════════════════════════════════════════

    @staticmethod
    def _build_narrative_model():
        """Build a fresh Gemini model khusus narrative (tanpa tools, low temp)."""
        settings = get_settings()
        return genai.GenerativeModel(
            model_name=settings.GEMINI_MODEL,
            generation_config=GenerationConfig(
                max_output_tokens=220,
                temperature=0.55,
            ),
        )

    @classmethod
    async def _narrate_trend(cls, trend_data: dict) -> str:
        """Generate narrative AI untuk trend insight."""
        try:
            ai_engine._ensure_initialized()
            prompt = f"""Kamu adalah COO virtual untuk bisnis owner Indonesia.

Data trend profit:
- Profit periode ini: Rp {trend_data['current_value']:,.0f}
- Profit periode lalu: Rp {trend_data['previous_value']:,.0f}
- Perubahan: {trend_data['change_pct']:+.1f}%
- Arah: {trend_data['direction']}

Tulis 1-2 kalimat SINGKAT (max 35 kata) dalam Bahasa Indonesia yang menjelaskan trend ini.
Wajib sebut angka spesifik (Rp atau %). Tone: profesional tapi hangat seperti partner bisnis.
HANYA output kalimat narasi — tanpa preamble, tanpa salam."""

            model = cls._build_narrative_model()
            resp = await model.generate_content_async(prompt)
            text = (resp.text or "").strip()
            if text:
                return text
        except AIConfigError:
            pass
        except Exception as e:
            logger.warning(f"⚠️ Narrate trend failed: {e}")
        return cls._fallback_trend(trend_data)

    @staticmethod
    def _fallback_trend(d: dict) -> str:
        verb = (
            "naik"
            if d["change_pct"] > 0
            else ("turun" if d["change_pct"] < 0 else "stabil")
        )
        return (
            f"Profit periode ini Rp {d['current_value']:,.0f}, "
            f"{verb} {abs(d['change_pct']):.1f}% dari periode sebelumnya."
        )

    @classmethod
    async def _narrate_top_expenses(
        cls, items: list[ExpenseCategoryItem]
    ) -> str:
        """Generate narrative untuk top expenses."""
        if not items:
            return "Belum ada pengeluaran tercatat di periode ini."
        try:
            ai_engine._ensure_initialized()
            items_str = "\n".join(
                f"- {it.category}: Rp {it.amount:,.0f} ({it.share_pct:.0f}% dari total)"
                for it in items
            )
            prompt = f"""Kamu adalah COO virtual untuk bisnis owner Indonesia.

Top {len(items)} kategori pengeluaran periode ini:
{items_str}

Tulis 1-2 kalimat (max 40 kata) dalam Bahasa Indonesia yang mengomentari pola pengeluaran ini.
Sebut kategori terbesar dan share-nya. Berikan 1 observasi yang berguna (mis. apakah terkonsentrasi, atau seimbang).
HANYA output kalimat narasi — tanpa preamble."""

            model = cls._build_narrative_model()
            resp = await model.generate_content_async(prompt)
            text = (resp.text or "").strip()
            if text:
                return text
        except AIConfigError:
            pass
        except Exception as e:
            logger.warning(f"⚠️ Narrate top_expenses failed: {e}")
        return cls._fallback_top_expenses(items)

    @staticmethod
    def _fallback_top_expenses(items: list[ExpenseCategoryItem]) -> str:
        if not items:
            return "Belum ada pengeluaran tercatat di periode ini."
        top = items[0]
        return (
            f"Pengeluaran terbesar di kategori '{top.category}' "
            f"sebesar Rp {top.amount:,.0f} ({top.share_pct:.0f}% dari total)."
        )

    @classmethod
    async def _narrate_health(cls, health_data: dict) -> str:
        """Generate narrative untuk health score."""
        try:
            ai_engine._ensure_initialized()
            b: HealthScoreBreakdown = health_data["breakdown"]
            prompt = f"""Kamu adalah COO virtual untuk bisnis owner Indonesia.

Skor kesehatan bisnis: {health_data['score']}/100 ({health_data['label']})

Breakdown komponen (0-100 each):
- Profit margin: {b.profit_margin:.0f}
- Revenue growth: {b.revenue_growth:.0f}
- Expense control: {b.expense_control:.0f}
- Cash position: {b.cash_position:.0f}

Tulis 1-2 kalimat (max 40 kata) dalam Bahasa Indonesia yang menjelaskan skor ini.
Identifikasi komponen TERKUAT dan TERLEMAH (sebutkan angkanya).
HANYA output narasi — tanpa preamble."""

            model = cls._build_narrative_model()
            resp = await model.generate_content_async(prompt)
            text = (resp.text or "").strip()
            if text:
                return text
        except AIConfigError:
            pass
        except Exception as e:
            logger.warning(f"⚠️ Narrate health failed: {e}")
        return cls._fallback_health(health_data)

    @staticmethod
    def _fallback_health(d: dict) -> str:
        b: HealthScoreBreakdown = d["breakdown"]
        components = {
            "profit margin": b.profit_margin,
            "revenue growth": b.revenue_growth,
            "expense control": b.expense_control,
            "cash position": b.cash_position,
        }
        strongest = max(components.items(), key=lambda x: x[1])
        weakest = min(components.items(), key=lambda x: x[1])
        return (
            f"Skor {d['score']}/100 ({d['label']}). "
            f"Terkuat: {strongest[0]} ({strongest[1]:.0f}). "
            f"Perlu perhatian: {weakest[0]} ({weakest[1]:.0f})."
        )

    @classmethod
    async def _narrate_recommendation(cls, reco_data: dict) -> str:
        """Polish saran tindakan via AI (tetap berbasis seed)."""
        seed = reco_data.get("_seed", "")
        try:
            ai_engine._ensure_initialized()
            prompt = f"""Kamu adalah COO virtual untuk bisnis owner Indonesia.

Saran tindakan (draft kasar):
"{seed}"

Polish saran ini jadi 1-2 kalimat (max 45 kata) Bahasa Indonesia yang concrete, hangat, dan actionable.
Pertahankan angka/kategori jika ada di draft.
HANYA output narasi — tanpa preamble."""

            model = cls._build_narrative_model()
            resp = await model.generate_content_async(prompt)
            text = (resp.text or "").strip()
            if text:
                return text
        except AIConfigError:
            pass
        except Exception as e:
            logger.warning(f"⚠️ Narrate recommendation failed: {e}")
        return seed  # Fallback: pakai seed mentah

    # ═══════════════════════════════════════════════════════════
    # EMPTY STATE
    # ═══════════════════════════════════════════════════════════

    @staticmethod
    def empty_state_bundle() -> InsightsBundle:
        """Bundle insight untuk business yang belum punya transaksi."""
        return InsightsBundle(
            trend=TrendInsight(
                direction="flat",
                change_pct=0.0,
                current_value=0.0,
                previous_value=0.0,
                narrative=(
                    "Belum ada transaksi tercatat. "
                    "Tambah transaksi pertama Anda untuk mulai dapat insight AI."
                ),
            ),
            top_expenses=TopExpensesInsight(
                items=[],
                narrative=(
                    "Belum ada pengeluaran tercatat. Catat transaksi untuk lihat breakdown."
                ),
            ),
            health_score=HealthScoreInsight(
                score=50,
                label="Cukup",
                breakdown=HealthScoreBreakdown(
                    profit_margin=50,
                    revenue_growth=50,
                    expense_control=50,
                    cash_position=50,
                ),
                narrative=(
                    "Skor netral karena belum ada data. "
                    "Mulai catat transaksi untuk dapat skor kesehatan yang akurat."
                ),
            ),
            recommendation=RecommendationInsight(
                title="Mulai Tracking",
                narrative=(
                    "Langkah pertama: catat 3-5 transaksi pemasukan dan pengeluaran terbaru. "
                    "Setelah itu AI bisa kasih analisis bermakna."
                ),
                action_label="Tambah transaksi",
                action_chat_prompt=(
                    "Saya baru mulai pakai Kelola.AI. Apa saja yang perlu saya catat dulu?"
                ),
            ),
        )

    # ═══════════════════════════════════════════════════════════
    # MAIN PUBLIC METHOD
    # ═══════════════════════════════════════════════════════════

    @classmethod
    async def generate_all(
        cls,
        db: AsyncSession,
        business_id: uuid.UUID,
        period: str = "this_month",
        use_cache: bool = True,
    ) -> tuple[InsightsBundle, bool]:
        """
        Generate semua 4 insight types.

        Returns:
            (InsightsBundle, from_cache: bool)
            - bundle berisi: trend, top_expenses, health_score, recommendation
            - from_cache True kalau dari cache, False kalau fresh

        Flow:
        1. Cek cache (kalau use_cache=True)
        2. Parallel fetch data deterministic (curr_summary, prev_summary, top_expenses)
        3. Compute trend/health/recommendation (deterministic)
        4. Parallel AI narrative generation (4 calls concurrent)
        5. Build InsightsBundle, cache, return
        """
        cache_key = cls._cache_key(business_id, period)
        if use_cache:
            cached = cls._get_cached(cache_key)
            if cached is not None:
                logger.info(f"💾 Insight cache HIT: {cache_key}")
                return cached, True

        t0 = time.time()
        logger.info(f"🧠 Insight cache MISS: {cache_key} — generating...")

        # 1. Period dates
        start, end = cls._period_dates(period)
        prev_start, prev_end = cls._prev_period_dates(period)

        # 2. Parallel data fetch
        curr_summary, prev_summary, top_expenses = await asyncio.gather(
            FinanceService.get_financial_summary(
                db=db,
                business_id=business_id,
                date_from=start.isoformat(),
                date_to=end.isoformat(),
            ),
            FinanceService.get_financial_summary(
                db=db,
                business_id=business_id,
                date_from=prev_start.isoformat(),
                date_to=prev_end.isoformat(),
            ),
            cls._calc_top_expenses(db, business_id, start, end, top_n=3),
        )

        # 3. Deterministic computation
        trend_data = cls._calc_trend(curr_summary, prev_summary)
        health_data = cls._calc_health_score(
            curr_summary,
            prev_summary,
            sum(e.amount for e in top_expenses),
        )
        reco_data = cls._pick_recommendation(trend_data, top_expenses, health_data)

        # 4. Parallel AI narratives
        narratives = await asyncio.gather(
            cls._narrate_trend(trend_data),
            cls._narrate_top_expenses(top_expenses),
            cls._narrate_health(health_data),
            cls._narrate_recommendation(reco_data),
            return_exceptions=False,
        )
        trend_narr, exp_narr, health_narr, reco_narr = narratives

        # 5. Build bundle
        bundle = InsightsBundle(
            trend=TrendInsight(**trend_data, narrative=trend_narr),
            top_expenses=TopExpensesInsight(
                items=top_expenses,
                narrative=exp_narr,
            ),
            health_score=HealthScoreInsight(
                score=health_data["score"],
                label=health_data["label"],
                breakdown=health_data["breakdown"],
                narrative=health_narr,
            ),
            recommendation=RecommendationInsight(
                title=reco_data.get("title", "Saran Tindakan"),
                narrative=reco_narr,
                action_label=reco_data.get("action_label"),
                action_chat_prompt=reco_data.get("action_chat_prompt"),
            ),
        )

        if use_cache:
            cls._set_cached(cache_key, bundle)

        latency_ms = round((time.time() - t0) * 1000)
        logger.info(f"✅ Insight generated in {latency_ms}ms for {business_id}")

        return bundle, False
