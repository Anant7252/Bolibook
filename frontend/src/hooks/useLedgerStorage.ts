import { useState, useEffect, useMemo, useCallback } from 'react';
import type { TransactionRecord, CustomerSummary, DashboardMetrics } from '../types';
import { formatINR } from '../utils/formatters';

const STORAGE_KEY = 'bolibook_kirana_ledger_v1';

export const INITIAL_DEMO_TRANSACTIONS: TransactionRecord[] = [
  {
    id: 'demo-tx-1',
    customer_name: 'Ramesh Kumar',
    transaction_type: 'udhaar',
    total_amount: 500,
    payment_status: 'unpaid',
    items: [
      { name: 'Shakkar', quantity: 2, unit: 'kg', total_price: 100 },
      { name: 'Aashirvaad Aata', quantity: 5, unit: 'kg', total_price: 240 },
      { name: 'Tata Namak', quantity: 1, unit: 'pkt', total_price: 25 },
      { name: 'Fortune Tel', quantity: 1, unit: 'liter', total_price: 135 }
    ],
    notes: 'Ramesh ne 500 rupaye ka samaan udhaar liya',
    date: new Date(Date.now() - 3600000 * 3).toISOString(),
    created_at: new Date(Date.now() - 3600000 * 3).toISOString()
  },
  {
    id: 'demo-tx-1b',
    customer_name: 'Ramesh Sahu',
    transaction_type: 'udhaar',
    total_amount: 350,
    payment_status: 'unpaid',
    items: [
      { name: 'Sugar (चीनी)', quantity: 3, unit: 'kg', total_price: 135 },
      { name: 'Mustard Oil (सरसों तेल)', quantity: 1, unit: 'liter', total_price: 140 },
      { name: 'Dal (दाल)', quantity: 500, unit: 'gram', total_price: 75 }
    ],
    notes: 'Ramesh Sahu ne 350 ka kirana samaan udhaar liya',
    date: new Date(Date.now() - 86400000 * 2).toISOString(),
    created_at: new Date(Date.now() - 86400000 * 2).toISOString()
  },
  {
    id: 'demo-tx-1c',
    customer_name: 'Ramesh Gupta',
    transaction_type: 'udhaar',
    total_amount: 700,
    payment_status: 'unpaid',
    items: [
      { name: 'Basmati Chawal', quantity: 5, unit: 'kg', total_price: 450 },
      { name: 'Ghee', quantity: 500, unit: 'gram', total_price: 250 }
    ],
    notes: 'Ramesh Gupta ka udhaar samaan',
    date: new Date(Date.now() - 86400000 * 5).toISOString(),
    created_at: new Date(Date.now() - 86400000 * 5).toISOString()
  },
  {
    id: 'demo-tx-2',
    customer_name: 'Suresh Verma',
    transaction_type: 'jama',
    total_amount: 1000,
    payment_status: 'paid',
    items: [],
    notes: 'Suresh se aaj 1000 rupaye jama mile',
    date: new Date(Date.now() - 3600000 * 2).toISOString(),
    created_at: new Date(Date.now() - 3600000 * 2).toISOString()
  },
  {
    id: 'demo-tx-3',
    customer_name: null,
    transaction_type: 'sale',
    total_amount: 3500,
    payment_status: 'paid',
    items: [{ name: 'Cash Counter Sales', total_price: 3500 }],
    notes: 'Aaj 3500 rupaye ki sale hui',
    date: new Date(Date.now() - 3600000 * 1).toISOString(),
    created_at: new Date(Date.now() - 3600000 * 1).toISOString()
  },
  {
    id: 'demo-tx-4',
    customer_name: 'Mohan Lal',
    transaction_type: 'udhaar',
    total_amount: 150,
    payment_status: 'unpaid',
    items: [
      { name: 'Chawal', quantity: 1, unit: 'kg', total_price: 60 },
      { name: 'Aata', quantity: 2, unit: 'kg', total_price: 90 }
    ],
    notes: 'Mohan ne 1 kilo chawal aur 2 kilo aata liya, total 150 rupaye',
    date: new Date().toISOString(),
    created_at: new Date().toISOString()
  },
  {
    id: 'demo-tx-5a',
    customer_name: 'Aarti Sharma',
    transaction_type: 'udhaar',
    total_amount: 500,
    payment_status: 'unpaid',
    items: [
      { name: 'Chai Patti', quantity: 2, unit: 'pkt', total_price: 240 },
      { name: 'Shakkar (Sugar)', quantity: 4, unit: 'kg', total_price: 180 },
      { name: 'Parle-G Biscuit', quantity: 4, unit: 'pkt', total_price: 80 }
    ],
    notes: 'Aarti Sharma ka kirana udhaar',
    date: new Date(Date.now() - 86400000 * 3).toISOString(),
    created_at: new Date(Date.now() - 86400000 * 3).toISOString()
  },
  {
    id: 'demo-tx-5b',
    customer_name: 'Aarti Kumar',
    transaction_type: 'udhaar',
    total_amount: 250,
    payment_status: 'unpaid',
    items: [
      { name: 'Fortune Tel', quantity: 1, unit: 'liter', total_price: 140 },
      { name: 'Toor Dal', quantity: 1, unit: 'kg', total_price: 110 }
    ],
    notes: 'Aarti Kumar ka udhaar',
    date: new Date(Date.now() - 86400000 * 4).toISOString(),
    created_at: new Date(Date.now() - 86400000 * 4).toISOString()
  }
];

export function useLedgerStorage() {
  const [transactions, setTransactions] = useState<TransactionRecord[]>(() => {
    try {
      const saved = localStorage.getItem(STORAGE_KEY);
      if (saved) {
        return JSON.parse(saved);
      }
    } catch (e) {
      console.error('Failed to load transactions from localStorage', e);
    }
    return INITIAL_DEMO_TRANSACTIONS;
  });

  // Save to localStorage whenever transactions change
  useEffect(() => {
    try {
      localStorage.setItem(STORAGE_KEY, JSON.stringify(transactions));
    } catch (e) {
      console.error('Failed to save transactions to localStorage', e);
    }
  }, [transactions]);

  // Add transaction
  const addTransaction = useCallback((tx: Omit<TransactionRecord, 'id' | 'created_at'>) => {
    const newRecord: TransactionRecord = {
      ...tx,
      id: 'tx-' + Date.now() + '-' + Math.random().toString(36).substring(2, 7),
      created_at: new Date().toISOString(),
      date: tx.date || new Date().toISOString()
    };
    setTransactions((prev) => [newRecord, ...prev]);
    return newRecord;
  }, []);

  // Update transaction
  const updateTransaction = useCallback((id: string, updates: Partial<TransactionRecord>) => {
    setTransactions((prev) =>
      prev.map((t) => (t.id === id ? { ...t, ...updates } : t))
    );
  }, []);

  // Delete transaction
  const deleteTransaction = useCallback((id: string) => {
    setTransactions((prev) => prev.filter((t) => t.id !== id));
  }, []);

  // In-place debt settlement: updates the existing transaction row(s) directly without adding a new row!
  const applyDebtSettlement = useCallback((settlement: {
    customer_name: string;
    payment_amount: number;
    settled_transaction_ids: string[];
    settled_updates?: Array<{
      id: string;
      payment_status: 'paid' | 'unpaid' | 'partial';
      paid_amount: number;
      remaining_amount: number;
      total_amount: number;
      notes?: string;
    }>;
    remaining_balance: number;
    fully_settled: boolean;
  }) => {
    setTransactions((prev) => {
      return prev.map((t) => {
        // Find if this transaction has a specific update
        const update = settlement.settled_updates?.find((u) => u.id === t.id);
        if (update) {
          return {
            ...t,
            payment_status: update.payment_status,
            paid_amount: update.paid_amount,
            notes: update.notes || t.notes
          };
        }
        // Fallback for ID list
        if (settlement.settled_transaction_ids.includes(t.id)) {
          return {
            ...t,
            payment_status: settlement.fully_settled ? 'paid' : 'partial',
            paid_amount: settlement.fully_settled ? Number(t.total_amount) : Number(settlement.payment_amount),
            notes: (t.notes ? t.notes + ' ' : '') + (settlement.fully_settled ? '[पूरा चुकता / Full Paid]' : `[आंशिक जमा: ₹${settlement.payment_amount}]`)
          };
        }
        return t;
      });
    });
  }, []);

  // Reset to default demo data
  const resetDemoData = useCallback(() => {
    setTransactions(INITIAL_DEMO_TRANSACTIONS);
  }, []);

  // Clear all data (empty ledger)
  const clearAllData = useCallback(() => {
    setTransactions([]);
  }, []);

  // Deterministic Metrics Calculation
  const metrics: DashboardMetrics = useMemo(() => {
    let sales = 0;
    let udhaar = 0;
    let jama = 0;

    for (const tx of transactions) {
      const amt = Number(tx.total_amount) || 0;
      if (tx.transaction_type === 'sale') {
        sales += amt;
      } else if (tx.transaction_type === 'udhaar') {
        udhaar += amt;
        const paidOnTx = (tx.paid_amount !== undefined && tx.paid_amount > 0)
          ? Number(tx.paid_amount)
          : (tx.payment_status === 'paid' ? amt : 0);
        jama += paidOnTx;
      } else if (tx.transaction_type === 'jama') {
        jama += amt;
      }
    }

    const outstanding = Math.max(0, udhaar - jama);

    return {
      today_sales: sales,
      today_sales_formatted: formatINR(sales),
      today_udhaar: udhaar,
      today_udhaar_formatted: formatINR(udhaar),
      today_jama: jama,
      today_jama_formatted: formatINR(jama),
      total_outstanding: outstanding,
      total_outstanding_formatted: formatINR(outstanding),
      total_transactions_count: transactions.length
    };
  }, [transactions]);

  // Customer summaries
  const customerSummaries = useMemo(() => {
    const map: Record<string, CustomerSummary> = {};

    for (const tx of transactions) {
      if (!tx.customer_name) continue;
      const name = tx.customer_name.trim();
      if (!map[name]) {
        map[name] = {
          customer_name: name,
          total_udhaar: 0,
          total_jama: 0,
          outstanding_balance: 0,
          transaction_count: 0,
          status: 'settled'
        };
      }
      map[name].transaction_count += 1;
      const amt = Number(tx.total_amount) || 0;
      if (tx.transaction_type === 'udhaar') {
        map[name].total_udhaar += amt;
        const paidOnTx = (tx.paid_amount !== undefined && tx.paid_amount > 0)
          ? Number(tx.paid_amount)
          : (tx.payment_status === 'paid' ? amt : 0);
        map[name].total_jama += paidOnTx;
      } else if (tx.transaction_type === 'jama') {
        map[name].total_jama += amt;
      }
    }

    // Determine status & balance
    for (const name in map) {
      const c = map[name];
      c.outstanding_balance = c.total_udhaar - c.total_jama;
      if (c.outstanding_balance > 0) {
        c.status = 'dues_pending';
      } else if (c.outstanding_balance < 0) {
        c.status = 'advance_credit';
      } else {
        c.status = 'settled';
      }
    }

    return map;
  }, [transactions]);

  return {
    transactions,
    metrics,
    customerSummaries,
    addTransaction,
    updateTransaction,
    deleteTransaction,
    applyDebtSettlement,
    resetDemoData,
    clearAllData
  };
}
