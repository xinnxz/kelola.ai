// ============================================================
// PENJELASAN: File ini berisi semua TypeScript type yang 
// mencerminkan (mirror) Pydantic schemas dari backend FastAPI.
// Dengan ini, TypeScript bisa memberi tahu kita saat ada 
// ketidakcocokan data antara frontend dan backend.
// ============================================================

// ─────────────────────────────────────────────
// AUTH & USER
// ─────────────────────────────────────────────

export type BusinessType = "fnb" | "retail" | "jasa" | "lainnya";

export interface Business {
  id: string;
  name: string;
  type: BusinessType;
  description?: string;
  owner_id: string;
  created_at: string;
}

export interface UserContext {
  user_id: string;
  email: string;
  business_id: string | null;
  business_name: string | null;
  business_type: BusinessType | null;
}

// ─────────────────────────────────────────────
// FINANCE / TRANSACTIONS
// ─────────────────────────────────────────────

export type TransactionType = "income" | "expense";

export interface Transaction {
  id: string;
  business_id: string;
  type: TransactionType;
  amount: number;
  category: string;
  description?: string;
  date: string;        // ISO 8601 string, e.g. "2026-05-17"
  created_at: string;
  metadata_json?: Record<string, unknown>;
}

export interface TransactionCreate {
  type: TransactionType;
  amount: number;
  category: string;
  description?: string;
  date?: string;
}

export interface TransactionUpdate {
  type?: TransactionType;
  amount?: number;
  category?: string;
  description?: string;
  date?: string;
}

export interface FinancialSummary {
  total_income: number;
  total_expense: number;
  net_profit: number;
  transaction_count: number;
  period_start?: string;
  period_end?: string;
}

export interface PaginatedTransactions {
  items: Transaction[];
  total: number;
  page: number;
  limit: number;
  has_next: boolean;
}

// ─────────────────────────────────────────────
// PRODUCT
// ─────────────────────────────────────────────

export interface Product {
  id: string;
  business_id: string;
  name: string;
  sku?: string;
  description?: string;
  price: number;
  cost_price?: number;
  profit_margin?: number;   // computed field dari backend
  category?: string;
  is_active: boolean;
  created_at: string;
}

export interface ProductCreate {
  name: string;
  sku?: string;
  description?: string;
  price: number;
  cost_price?: number;
  category?: string;
}

export interface PaginatedProducts {
  items: Product[];
  total: number;
  page: number;
  limit: number;
  has_next: boolean;
}

// ─────────────────────────────────────────────
// INVENTORY
// ─────────────────────────────────────────────

export interface InventoryItem {
  product_id: string;
  product_name?: string;  // dari join
  quantity: number;
  low_stock_threshold: number;
  is_low_stock: boolean;   // computed: quantity <= low_stock_threshold
  last_updated: string;
}

export interface InventorySummary {
  total_products: number;
  total_stock_value: number;
  low_stock_count: number;
  out_of_stock_count: number;
}

export interface StockAdjust {
  product_id: string;
  quantity: number;
  reference?: string;
}

// ─────────────────────────────────────────────
// CHAT
// ─────────────────────────────────────────────

export interface ChatMessage {
  id: string;
  conversation_id: string;
  role: "user" | "assistant";
  content: string;
  created_at: string;
}

// ─────────────────────────────────────────────
// AI INSIGHTS (mirror server/app/schemas/insight.py)
// ─────────────────────────────────────────────

export interface TrendInsight {
  title: string;
  direction: "up" | "down" | "flat";
  change_pct: number;
  current_value: number;
  previous_value: number;
  narrative: string;
}

export interface ExpenseCategoryItem {
  category: string;
  amount: number;
  share_pct: number;
}

export interface TopExpensesInsight {
  title: string;
  items: ExpenseCategoryItem[];
  narrative: string;
}

export interface HealthScoreBreakdown {
  profit_margin: number;
  revenue_growth: number;
  expense_control: number;
  cash_position: number;
}

export interface HealthScoreInsight {
  title: string;
  score: number;
  label: string;
  breakdown: HealthScoreBreakdown;
  narrative: string;
}

export interface RecommendationInsight {
  title: string;
  narrative: string;
  action_label?: string | null;
  action_chat_prompt?: string | null;
}

export interface InsightsBundle {
  trend: TrendInsight;
  top_expenses: TopExpensesInsight;
  health_score: HealthScoreInsight;
  recommendation: RecommendationInsight;
}

export interface InsightsResponse {
  generated_at: string;
  period: string;
  from_cache: boolean;
  insights: InsightsBundle;
}

// ─────────────────────────────────────────────
// UI / SHARED
// ─────────────────────────────────────────────

export interface ApiError {
  detail: string;
  status?: number;
}
