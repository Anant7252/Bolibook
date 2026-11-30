import React, { useState, useMemo } from 'react';
import { 
  Users, 
  Search, 
  History, 
  MessageCircle, 
  X, 
  ExternalLink,
  Receipt 
} from 'lucide-react';
import type { CustomerSummary, TransactionRecord, DashboardLanguage, BillReceipt } from '../types';
import { formatINR, formatDateTime } from '../utils/formatters';
import { TRANSLATIONS } from '../utils/translations';

interface CustomerLedgerProps {
  customerSummaries: Record<string, CustomerSummary>;
  transactions: TransactionRecord[];
  language?: DashboardLanguage;
  onViewReceipt?: (receipt: BillReceipt) => void;
}

export const CustomerLedger: React.FC<CustomerLedgerProps> = ({
  customerSummaries,
  transactions,
  language = 'hi',
  onViewReceipt
}) => {
  const [search, setSearch] = useState('');
  const [selectedCustomer, setSelectedCustomer] = useState<string | null>(null);
  const [showWhatsAppPreview, setShowWhatsAppPreview] = useState<CustomerSummary | null>(null);
  const t = TRANSLATIONS[language];

  const customerList = useMemo(() => {
    return Object.values(customerSummaries).filter((c) =>
      c.customer_name.toLowerCase().includes(search.toLowerCase())
    );
  }, [customerSummaries, search]);

  const selectedCustomerTransactions = useMemo(() => {
    if (!selectedCustomer) return [];
    return transactions.filter(
      (tx) => tx.customer_name?.toLowerCase().trim() === selectedCustomer.toLowerCase().trim()
    );
  }, [transactions, selectedCustomer]);

  const getStatusBadge = (_status: string, balance: number) => {
    if (balance > 0) {
      return (
        <span className="bg-rose-100 text-rose-800 text-[11px] font-bold px-2 py-0.5 rounded-full border border-rose-200">
          बाकी (Dues: {formatINR(balance)})
        </span>
      );
    }
    if (balance < 0) {
      return (
        <span className="bg-blue-100 text-blue-800 text-[11px] font-bold px-2 py-0.5 rounded-full border border-blue-200">
          जमा (Advance: {formatINR(Math.abs(balance))})
        </span>
      );
    }
    return (
      <span className="bg-emerald-100 text-emerald-800 text-[11px] font-bold px-2 py-0.5 rounded-full border border-emerald-200">
        हिसाब बराबर (Settled)
      </span>
    );
  };

  const generateWhatsAppMessage = (c: CustomerSummary) => {
    const storeName = 'BoliBook Kirana Store';
    if (c.outstanding_balance > 0) {
      return `नमस्ते ${c.customer_name} जी, ${storeName} पर आपका कुल बकाया उधार ${formatINR(c.outstanding_balance)} है। कृपया सुविधानुसार भुगतान कर दें। धन्यवाद!`;
    }
    return `नमस्ते ${c.customer_name} जी, ${storeName} पर आपका हिसाब चुकता है। धन्यवाद!`;
  };

  return (
    <div className="bg-white rounded-3xl border border-slate-200/80 shadow-md p-6">
      
      {/* Header & Search */}
      <div className="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4 mb-6">
        <div>
          <h3 className="text-lg font-black text-slate-900 tracking-tight flex items-center gap-2">
            <Users className="w-5 h-5 text-kirana-600" />
            <span>{t.ledger_heading}</span>
            <span className="text-xs font-bold bg-kirana-50 text-kirana-700 px-2 py-0.5 rounded-full border border-kirana-200">
              {customerList.length} {t.ledger_total_customers}
            </span>
          </h3>
          <p className="text-xs text-slate-500 font-medium">
            {t.ledger_subheading}
          </p>
        </div>

        {/* Search */}
        <div className="relative w-full sm:w-64">
          <Search className="w-4 h-4 text-slate-400 absolute left-3 top-1/2 -translate-y-1/2" />
          <input
            type="text"
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            placeholder={t.ledger_search_placeholder}
            className="w-full pl-9 pr-3 py-1.5 text-xs font-medium bg-slate-50 border border-slate-200 rounded-xl focus:bg-white focus:outline-none focus:ring-2 focus:ring-kirana-500"
          />
        </div>
      </div>

      {/* Customers Grid */}
      {customerList.length === 0 ? (
        <div className="text-center py-12 text-slate-400 font-semibold text-xs">
          कोई ग्राहक खाता नहीं मिला। आवाज़ से उधार या जमा जोड़ें!
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {customerList.map((customer) => {
            const hasDues = customer.outstanding_balance > 0;
            const hasAdvance = customer.outstanding_balance < 0;

            return (
              <div
                key={customer.customer_name}
                className={`p-4 rounded-2xl border transition-all hover:shadow-md ${
                  hasDues
                    ? 'border-rose-200 bg-rose-50/20'
                    : hasAdvance
                    ? 'border-blue-200 bg-blue-50/20'
                    : 'border-slate-200 bg-slate-50/40'
                }`}
              >
                {/* Top Info */}
                <div className="flex items-start justify-between gap-2 mb-3">
                  <div>
                    <h4 className="font-bold text-slate-900 text-sm">
                      {customer.customer_name}
                    </h4>
                    <span className="text-[11px] text-slate-500">
                      {customer.transaction_count} लेन-देन
                    </span>
                  </div>
                  <div>{getStatusBadge(customer.status, customer.outstanding_balance)}</div>
                </div>

                {/* Balance Metrics */}
                <div className="grid grid-cols-2 gap-2 text-xs py-2 border-t border-b border-slate-100 my-2">
                  <div className="bg-white/80 p-2 rounded-xl border border-slate-100">
                    <span className="text-[10px] text-slate-500 font-bold block uppercase">कुल उधार:</span>
                    <span className="font-bold text-rose-600">
                      {formatINR(customer.total_udhaar)}
                    </span>
                  </div>
                  <div className="bg-white/80 p-2 rounded-xl border border-slate-100">
                    <span className="text-[10px] text-slate-500 font-bold block uppercase">कुल जमा:</span>
                    <span className="font-bold text-blue-600">
                      {formatINR(customer.total_jama)}
                    </span>
                  </div>
                </div>

                {/* Outstanding Balance Banner */}
                <div className="flex items-center justify-between text-xs py-1">
                  <span className="font-bold text-slate-600">बकाया बैलेंस:</span>
                  <span
                    className={`text-base font-black ${
                      hasDues
                        ? 'text-rose-600'
                        : hasAdvance
                        ? 'text-blue-600'
                        : 'text-emerald-700'
                    }`}
                  >
                    {formatINR(customer.outstanding_balance)}
                  </span>
                </div>

                {/* Actions */}
                <div className="flex items-center gap-2 mt-3 pt-2 border-t border-slate-100">
                  <button
                    onClick={() => setSelectedCustomer(customer.customer_name)}
                    className="flex-1 flex items-center justify-center gap-1.5 text-xs font-bold bg-white hover:bg-slate-50 text-slate-700 border border-slate-200 py-1.5 rounded-xl shadow-xs transition-all"
                  >
                    <History className="w-3.5 h-3.5 text-kirana-600" />
                    <span>इतिहास (History)</span>
                  </button>

                  <button
                    onClick={() => setShowWhatsAppPreview(customer)}
                    className="flex items-center justify-center gap-1 text-xs font-bold bg-emerald-600 hover:bg-emerald-700 text-white px-3 py-1.5 rounded-xl shadow-xs transition-all"
                    title="WhatsApp पर हिसाब भेजें"
                  >
                    <MessageCircle className="w-3.5 h-3.5" />
                    <span>हिसाब भेजें</span>
                  </button>
                </div>

              </div>
            );
          })}
        </div>
      )}

      {/* Customer Full Transaction History Modal */}
      {selectedCustomer && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-slate-900/50 backdrop-blur-sm animate-in fade-in">
          <div className="bg-white rounded-3xl max-w-xl w-full p-6 shadow-2xl border border-slate-200 animate-in zoom-in-95 max-h-[85vh] flex flex-col">
            
            <div className="flex items-center justify-between border-b border-slate-100 pb-3 mb-4">
              <div>
                <h4 className="text-lg font-black text-slate-900">{selectedCustomer} का बही-खाता</h4>
                <p className="text-xs text-slate-500">सभी पिछले लेन-देन का विवरण</p>
              </div>
              <button
                onClick={() => setSelectedCustomer(null)}
                className="text-slate-400 hover:text-slate-600 p-1"
              >
                <X className="w-5 h-5" />
              </button>
            </div>

            <div className="flex-1 overflow-y-auto space-y-2 pr-1">
              {selectedCustomerTransactions.length === 0 ? (
                <p className="text-center py-6 text-slate-400 text-xs font-medium">
                  कोई लेन-देन रिकॉर्ड नहीं मिला।
                </p>
              ) : (
                selectedCustomerTransactions.map((tx) => (
                  <div
                    key={tx.id}
                    className="flex items-center justify-between p-3 rounded-xl bg-slate-50 border border-slate-200/70 text-xs"
                  >
                    <div>
                      <div className="flex items-center gap-2">
                        <span
                          className={`font-bold uppercase text-[10px] px-1.5 py-0.5 rounded ${
                            tx.transaction_type === 'udhaar'
                              ? 'bg-rose-100 text-rose-800'
                              : 'bg-blue-100 text-blue-800'
                          }`}
                        >
                          {tx.transaction_type}
                        </span>
                        <span className="font-semibold text-slate-800">
                          {tx.notes || (tx.items?.map((i) => i.name).join(', ') || 'General Entry')}
                        </span>
                      </div>
                      <span className="text-[10px] text-slate-400 block mt-0.5">
                        {formatDateTime(tx.date || tx.created_at)}
                      </span>
                    </div>

                    <div className="flex items-center gap-3">
                      <span
                        className={`text-sm font-black ${
                          tx.transaction_type === 'udhaar' ? 'text-rose-600' : 'text-blue-600'
                        }`}
                      >
                        {tx.transaction_type === 'udhaar' ? '+' : '-'} {formatINR(tx.total_amount)}
                      </span>

                      {onViewReceipt && (
                        <button
                          onClick={() => {
                            const rcp: BillReceipt = {
                              receipt_no: `RCP-${tx.id.replace(/[^0-9]/g, '').slice(-4) || Math.floor(1000 + Math.random() * 9000)}`,
                              customer_name: tx.customer_name,
                              items: tx.items && tx.items.length > 0 ? tx.items : [{ name: tx.notes || 'Kirana items', total_price: Number(tx.total_amount) }],
                              subtotal: Number(tx.total_amount),
                              total_amount: Number(tx.total_amount),
                              payment_type: tx.transaction_type === 'udhaar' ? (tx.payment_status === 'paid' ? 'Udhaar (Paid / Chukta)' : 'Udhaar (Unpaid)') : 'Cash Sale',
                              created_at: formatDateTime(tx.date || tx.created_at)
                            };
                            onViewReceipt(rcp);
                          }}
                          className="px-2 py-1 rounded-lg text-blue-700 bg-blue-50 hover:bg-blue-100 border border-blue-200 transition-colors flex items-center gap-1 text-[10px] font-bold"
                          title="रसीद देखें"
                        >
                          <Receipt className="w-3 h-3" />
                          <span>रसीद</span>
                        </button>
                      )}
                    </div>
                  </div>
                ))
              )}
            </div>

            <div className="border-t border-slate-100 pt-4 mt-3 flex justify-end">
              <button
                onClick={() => setSelectedCustomer(null)}
                className="px-5 py-2 text-xs font-bold bg-slate-100 hover:bg-slate-200 text-slate-800 rounded-xl"
              >
                बंद करें
              </button>
            </div>

          </div>
        </div>
      )}

      {/* WhatsApp Message Preview Modal */}
      {showWhatsAppPreview && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-slate-900/50 backdrop-blur-sm animate-in fade-in">
          <div className="bg-white rounded-3xl max-w-md w-full p-6 shadow-2xl border border-slate-200 animate-in zoom-in-95">
            <div className="flex items-center justify-between mb-3">
              <div className="flex items-center gap-2 text-emerald-700">
                <MessageCircle className="w-5 h-5 fill-current" />
                <h4 className="text-base font-black text-slate-900">WhatsApp हिसाब संदेश</h4>
              </div>
              <button
                onClick={() => setShowWhatsAppPreview(null)}
                className="text-slate-400 hover:text-slate-600"
              >
                <X className="w-5 h-5" />
              </button>
            </div>

            <p className="text-xs text-slate-500 mb-3">
              यह संदेश {showWhatsAppPreview.customer_name} को भेजा जा सकता है:
            </p>

            <div className="bg-emerald-50 border border-emerald-200 rounded-2xl p-4 text-xs font-medium text-emerald-950 mb-4 whitespace-pre-wrap">
              {generateWhatsAppMessage(showWhatsAppPreview)}
            </div>

            <div className="flex items-center justify-end gap-2">
              <button
                onClick={() => {
                  navigator.clipboard.writeText(generateWhatsAppMessage(showWhatsAppPreview));
                  alert('संदेश क्लिपबोर्ड में कॉपी हो गया!');
                }}
                className="px-4 py-2 text-xs font-bold bg-slate-100 hover:bg-slate-200 text-slate-700 rounded-xl"
              >
                कॉपी करें
              </button>
              <a
                href={`https://wa.me/?text=${encodeURIComponent(
                  generateWhatsAppMessage(showWhatsAppPreview)
                )}`}
                target="_blank"
                rel="noreferrer"
                className="px-4 py-2 text-xs font-bold bg-emerald-600 hover:bg-emerald-700 text-white rounded-xl shadow-sm flex items-center gap-1.5"
              >
                <span>WhatsApp खोलें</span>
                <ExternalLink className="w-3.5 h-3.5" />
              </a>
            </div>
          </div>
        </div>
      )}

    </div>
  );
};
