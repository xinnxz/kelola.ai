"""
Kelola.AI — AI Function Calling Tools
=========================================
Tools yang memungkinkan AI mengakses data bisnis secara aman.

📚 PENJELASAN:
File ini mendefinisikan "tangan" AI — fungsi-fungsi yang bisa dipanggil
Gemini secara otomatis saat user bertanya tentang data bisnis.

Contoh flow:
  User: "Berapa total pengeluaran minggu ini?"
  → Gemini pilih tool: get_financial_summary(period="this_week")
  → Tool execute query via FinanceService
  → Hasil dikembalikan ke Gemini
  → Gemini susun jawaban: "Total pengeluaran minggu ini Rp 3.500.000"

🔒 MULTI-TENANCY:
Setiap tool WAJIB menerima business_id. business_id di-inject oleh
AI Engine (dari JWT token), BUKAN dari input user.
"""

import uuid
import logging
from datetime import datetime, timezone, timedelta
from decimal import Decimal
from sqlalchemy.ext.asyncio import AsyncSession

import google.generativeai as genai

from app.services.finance_service import FinanceService
from app.services.product_service import ProductService
from app.services.inventory_service import InventoryService

logger = logging.getLogger(__name__)


# ═══════════════════════════════════════════════════════════════
# HELPER: Period → date range converter
# ═══════════════════════════════════════════════════════════════

def _period_to_dates(period: str) -> tuple[str | None, str | None]:
    """Convert period string ke date_from, date_to ISO strings."""
    now = datetime.now(timezone.utc)
    today = now.replace(hour=0, minute=0, second=0, microsecond=0)

    if period == "today":
        return today.isoformat(), now.isoformat()
    elif period == "this_week":
        start = today - timedelta(days=today.weekday())  # Monday
        return start.isoformat(), now.isoformat()
    elif period == "this_month":
        start = today.replace(day=1)
        return start.isoformat(), now.isoformat()
    elif period == "last_month":
        first_this = today.replace(day=1)
        last_prev = first_this - timedelta(days=1)
        first_prev = last_prev.replace(day=1)
        return first_prev.isoformat(), last_prev.replace(hour=23, minute=59, second=59).isoformat()
    elif period == "this_year":
        start = today.replace(month=1, day=1)
        return start.isoformat(), now.isoformat()
    return None, None


def _decimal_to_float(obj):
    """Convert Decimal ke float untuk JSON serialization."""
    if isinstance(obj, Decimal):
        return float(obj)
    return obj


# ═══════════════════════════════════════════════════════════════
# TOOL EXECUTOR FUNCTIONS
# ═══════════════════════════════════════════════════════════════

async def execute_get_transactions(
    db: AsyncSession, business_id: str,
    date_from: str = None, date_to: str = None,
    type: str = None, limit: int = 20, **kwargs
) -> list[dict]:
    """Ambil daftar transaksi bisnis."""
    bid = uuid.UUID(str(business_id))
    result = await FinanceService.list_transactions(
        db=db, business_id=bid,
        date_from=date_from, date_to=date_to,
        type_filter=type, limit=min(limit, 50),
    )
    return [
        {
            "id": str(t.id), "description": t.description,
            "amount": float(t.amount), "type": t.type,
            "category": t.category, "date": str(t.recorded_at),
        }
        for t in result.items
    ]


async def execute_get_financial_summary(
    db: AsyncSession, business_id: str,
    period: str = "this_month", **kwargs
) -> dict:
    """Ambil ringkasan keuangan (revenue, expense, profit)."""
    bid = uuid.UUID(str(business_id))
    date_from, date_to = _period_to_dates(period)
    result = await FinanceService.get_financial_summary(
        db=db, business_id=bid, date_from=date_from, date_to=date_to,
    )
    return {
        "total_income": float(result.total_revenue),
        "total_expense": float(result.total_expense),
        "profit": float(result.profit),
        "transaction_count": result.transaction_count,
        "period": period,
    }


async def execute_get_products(
    db: AsyncSession, business_id: str,
    category: str = None, limit: int = 50, **kwargs
) -> list[dict]:
    """Ambil daftar produk bisnis."""
    bid = uuid.UUID(str(business_id))
    result = await ProductService.list_products(
        db=db, business_id=bid,
        category=category, limit=min(limit, 100), is_active=True,
    )
    return [
        {
            "id": str(p.id), "name": p.name,
            "sell_price": float(p.sell_price) if p.sell_price else 0,
            "cost_price": float(p.cost_price) if p.cost_price else 0,
            "category": p.category, "sku": p.sku,
        }
        for p in result.items
    ]


async def execute_get_inventory(
    db: AsyncSession, business_id: str,
    low_stock_only: bool = False, **kwargs
) -> list[dict]:
    """Ambil data stok inventori."""
    bid = uuid.UUID(str(business_id))
    result = await InventoryService.list_inventory(
        db=db, business_id=bid, low_stock_only=low_stock_only, limit=50,
    )
    items = []
    for inv in result.items:
        status = "normal"
        if inv.min_threshold and inv.quantity < inv.min_threshold:
            status = "low_stock"
        elif inv.quantity == 0:
            status = "out_of_stock"
        items.append({
            "product_id": str(inv.product_id),
            "quantity": inv.quantity,
            "min_threshold": inv.min_threshold,
            "status": status,
        })
    return items


async def execute_get_top_products(
    db: AsyncSession, business_id: str,
    period: str = "this_month", limit: int = 5, **kwargs
) -> list[dict]:
    """Ambil produk dengan transaksi income terbanyak."""
    bid = uuid.UUID(str(business_id))
    date_from, date_to = _period_to_dates(period)

    # Query transaksi income, group by description/category
    result = await FinanceService.list_transactions(
        db=db, business_id=bid, type_filter="income",
        date_from=date_from, date_to=date_to, limit=100,
    )

    # Aggregate by category
    category_totals = {}
    for t in result.items:
        key = t.category or t.description or "Lainnya"
        if key not in category_totals:
            category_totals[key] = {"name": key, "count": 0, "revenue": 0.0}
        category_totals[key]["count"] += 1
        category_totals[key]["revenue"] += float(t.amount)

    sorted_items = sorted(category_totals.values(), key=lambda x: x["revenue"], reverse=True)
    return sorted_items[:limit]


# ═══════════════════════════════════════════════════════════════
# TOOL REGISTRY — mapping name → executor function
# ═══════════════════════════════════════════════════════════════

TOOL_REGISTRY = {
    "get_transactions": execute_get_transactions,
    "get_financial_summary": execute_get_financial_summary,
    "get_products": execute_get_products,
    "get_inventory": execute_get_inventory,
    "get_top_products": execute_get_top_products,
}


# ═══════════════════════════════════════════════════════════════
# GEMINI TOOL SCHEMA — format yang Gemini SDK butuhkan
# ═══════════════════════════════════════════════════════════════

_tool_declarations = [
    genai.protos.FunctionDeclaration(
        name="get_transactions",
        description="Mengambil daftar transaksi bisnis. Gunakan untuk pertanyaan tentang pemasukan, pengeluaran, riwayat transaksi.",
        parameters=genai.protos.Schema(
            type=genai.protos.Type.OBJECT,
            properties={
                "date_from": genai.protos.Schema(type=genai.protos.Type.STRING, description="Tanggal mulai (ISO format, contoh: 2026-01-01)"),
                "date_to": genai.protos.Schema(type=genai.protos.Type.STRING, description="Tanggal akhir (ISO format)"),
                "type": genai.protos.Schema(type=genai.protos.Type.STRING, description="Filter tipe: 'income' atau 'expense'"),
                "limit": genai.protos.Schema(type=genai.protos.Type.INTEGER, description="Jumlah maksimum transaksi (default 20)"),
            },
        ),
    ),
    genai.protos.FunctionDeclaration(
        name="get_financial_summary",
        description="Mengambil ringkasan keuangan: total pemasukan, pengeluaran, profit, jumlah transaksi. Gunakan untuk pertanyaan tentang kondisi keuangan.",
        parameters=genai.protos.Schema(
            type=genai.protos.Type.OBJECT,
            properties={
                "period": genai.protos.Schema(type=genai.protos.Type.STRING, description="Periode: 'today', 'this_week', 'this_month', 'last_month', 'this_year'"),
            },
        ),
    ),
    genai.protos.FunctionDeclaration(
        name="get_products",
        description="Mengambil daftar produk bisnis beserta harga. Gunakan untuk pertanyaan tentang produk, katalog, harga.",
        parameters=genai.protos.Schema(
            type=genai.protos.Type.OBJECT,
            properties={
                "category": genai.protos.Schema(type=genai.protos.Type.STRING, description="Filter kategori produk"),
                "limit": genai.protos.Schema(type=genai.protos.Type.INTEGER, description="Jumlah maksimum (default 50)"),
            },
        ),
    ),
    genai.protos.FunctionDeclaration(
        name="get_inventory",
        description="Mengambil data stok inventori. Gunakan untuk pertanyaan tentang stok, ketersediaan, produk hampir habis.",
        parameters=genai.protos.Schema(
            type=genai.protos.Type.OBJECT,
            properties={
                "low_stock_only": genai.protos.Schema(type=genai.protos.Type.BOOLEAN, description="True untuk hanya tampilkan stok rendah"),
            },
        ),
    ),
    genai.protos.FunctionDeclaration(
        name="get_top_products",
        description="Mengambil produk/kategori terlaris berdasarkan penjualan. Gunakan untuk pertanyaan tentang produk terlaris, best seller.",
        parameters=genai.protos.Schema(
            type=genai.protos.Type.OBJECT,
            properties={
                "period": genai.protos.Schema(type=genai.protos.Type.STRING, description="Periode: 'this_month', 'last_month'"),
                "limit": genai.protos.Schema(type=genai.protos.Type.INTEGER, description="Jumlah top produk (default 5)"),
            },
        ),
    ),
]

GEMINI_TOOLS = [genai.protos.Tool(function_declarations=_tool_declarations)]
