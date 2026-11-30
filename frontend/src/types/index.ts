export type TransactionType = 'sale' | 'udhaar' | 'jama';
export type PaymentStatus = 'paid' | 'unpaid' | 'partial';

export interface ItemDetail {
  name: string;
  quantity?: number;
  unit?: string;
  unit_price?: number;
  total_price?: number;
}

export interface TransactionBase {
  customer_name?: string | null;
  transaction_type: TransactionType;
  items: ItemDetail[];
  total_amount: number;
  payment_status: PaymentStatus;
  paid_amount?: number;
  notes?: string;
  date?: string;
}

export interface TransactionRecord extends TransactionBase {
  id: string;
  created_at: string;
}

export interface CustomerSummary {
  customer_name: string;
  total_udhaar: number;
  total_jama: number;
  outstanding_balance: number;
  transaction_count: number;
  status: 'settled' | 'dues_pending' | 'advance_credit';
}

export interface DashboardMetrics {
  today_sales: number;
  today_sales_formatted: string;
  today_udhaar: number;
  today_udhaar_formatted: string;
  today_jama: number;
  today_jama_formatted: string;
  total_outstanding: number;
  total_outstanding_formatted: string;
  total_transactions_count: number;
}

export interface BillReceipt {
  receipt_no: string;
  customer_name?: string | null;
  items: ItemDetail[];
  subtotal: number;
  tax?: number;
  discount?: number;
  total_amount: number;
  payment_type?: string;
  created_at: string;
  notes?: string;
}

export type DashboardLanguage = 'hi' | 'en';

export interface SettledRowUpdate {
  id: string;
  payment_status: PaymentStatus;
  paid_amount: number;
  remaining_amount: number;
  total_amount: number;
  notes?: string;
}

export interface DebtSettlement {
  customer_name: string;
  payment_amount: number;
  settled_transaction_ids: string[];
  settled_updates?: SettledRowUpdate[];
  remaining_balance: number;
  fully_settled: boolean;
  message: string;
}

export interface AssistantProcessResponse {
  intent: string;
  language: string;
  raw_text: string;
  transactions: TransactionBase[];
  query_result?: {
    query_type: string;
    target_name?: string;
    amount?: number;
    details?: any;
    display_message: string;
    latest_transaction_date?: string;
  };
  correction?: {
    action: string;
    target_id?: string;
    target_customer?: string;
    new_amount?: number;
    is_ambiguous: boolean;
    candidates: TransactionRecord[];
  };
  customer_candidates?: string[];
  debt_settlement?: DebtSettlement | null;
  bill_receipt?: BillReceipt | null;
  missing_information: string[];
  clarification_question?: string | null;
  explanation_hi: string;
  should_speak?: boolean;
  requires_confirmation: boolean;
  confidence: number;
  source: string;
}
