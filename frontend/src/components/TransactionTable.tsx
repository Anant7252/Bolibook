import React, { useState, useMemo } from 'react';
import { 
  Search, 
  Trash2, 
  Edit2, 
  Plus, 
  ShoppingBag, 
  ArrowUpRight, 
  ArrowDownLeft, 
  Receipt,
  X 
} from 'lucide-react';
import type { TransactionRecord, TransactionType, PaymentStatus, DashboardLanguage, BillReceipt } from '../types';
import { formatINR, formatDateTime } from '../utils/formatters';
import { TRANSLATIONS } from '../utils/translations';

interface TransactionTableProps {
  transactions: TransactionRecord[];
  onUpdate: (id: string, updates: Partial<TransactionRecord>) => void;
  onDelete: (id: string) => void;
  onAddManual: (tx: Omit<TransactionRecord, 'id' | 'created_at'>) => void;
  activeFilter: string;
  onFilterChange: (f: string) => void;
  language?: DashboardLanguage;
  onViewReceipt?: (receipt: BillReceipt) => void;
}

export const TransactionTable: React.FC<TransactionTableProps> = ({
  transactions,
  onUpdate,
  onDelete,
  onAddManual,
  activeFilter,
  onFilterChange,
  language = 'hi',
  onViewReceipt
}) => {
  const [searchQuery, setSearchQuery] = useState('');
  const [editingTx, setEditingTx] = useState<TransactionRecord | null>(null);
  const [deletingId, setDeletingId] = useState<string | null>(null);
  const [showAddModal, setShowAddModal] = useState(false);
  const t = TRANSLATIONS[language];

  // New manual entry form state
  const [manualForm, setManualForm] = useState({
    customer_name: '',
    transaction_type: 'udhaar' as TransactionType,
    total_amount: '',
    notes: '',
    payment_status: 'unpaid' as PaymentStatus
  });

  // Filter & Search
  const filteredTransactions = useMemo(() => {
    return transactions.filter((tx) => {
      // Type filter
      if (activeFilter !== 'all' && tx.transaction_type !== activeFilter) {
        return false;
      }
      // Search
      if (searchQuery.trim()) {
        const q = searchQuery.toLowerCase();
        const custMatch = tx.customer_name?.toLowerCase().includes(q);
        const notesMatch = tx.notes?.toLowerCase().includes(q);
        const itemsMatch = tx.items?.some((i) => i.name.toLowerCase().includes(q));
        return custMatch || notesMatch || itemsMatch;
      }
      return true;
    });
  }, [transactions, activeFilter, searchQuery]);

  const handleSaveEdit = (e: React.FormEvent) => {
    e.preventDefault();
    if (editingTx) {
      onUpdate(editingTx.id, {
        customer_name: editingTx.customer_name?.trim() || null,
        total_amount: Number(editingTx.total_amount),
        transaction_type: editingTx.transaction_type,
        payment_status: editingTx.payment_status,
        notes: editingTx.notes
      });
      setEditingTx(null);
    }
  };

  const handleSaveManual = (e: React.FormEvent) => {
    e.preventDefault();
    const amt = Number(manualForm.total_amount);
    if (!amt || amt <= 0) return;

    onAddManual({
      customer_name: manualForm.customer_name.trim() || null,
      transaction_type: manualForm.transaction_type,
      total_amount: amt,
      payment_status: manualForm.payment_status,
      items: [],
      notes: manualForm.notes.trim() || 'Manual Entry',
      date: new Date().toISOString()
    });

    setManualForm({
      customer_name: '',
      transaction_type: 'udhaar',
      total_amount: '',
      notes: '',
      payment_status: 'unpaid'
    });
    setShowAddModal(false);
  };

  const getTypeBadge = (type: TransactionType) => {
    switch (type) {
      case 'udhaar':
        return (
          <span className="inline-flex items-center gap-1 bg-rose-50 text-rose-700 text-xs font-bold px-2 py-0.5 rounded-md border border-rose-200">
            <ArrowUpRight className="w-3 h-3 stroke-[2.5]" />
            उधार (Udhaar)
          </span>
        );
      case 'jama':
        return (
          <span className="inline-flex items-center gap-1 bg-blue-50 text-blue-700 text-xs font-bold px-2 py-0.5 rounded-md border border-blue-200">
            <ArrowDownLeft className="w-3 h-3 stroke-[2.5]" />
            जमा (Payment)
          </span>
        );
      case 'sale':
      default:
        return (
          <span className="inline-flex items-center gap-1 bg-emerald-50 text-emerald-700 text-xs font-bold px-2 py-0.5 rounded-md border border-emerald-200">
            <ShoppingBag className="w-3 h-3 stroke-[2.5]" />
            बिक्री (Sale)
          </span>
        );
    }
  };

  return (
    <div className="bg-white rounded-3xl border border-slate-200/80 shadow-md overflow-hidden">
      
      {/* Top Bar: Title, Search, Filters, Add Button */}
      <div className="p-5 sm:p-6 border-b border-slate-100 flex flex-col md:flex-row items-stretch md:items-center justify-between gap-4">
        
        <div>
          <h3 className="text-lg font-black text-slate-900 tracking-tight flex items-center gap-2">
            <span>{t.table_heading}</span>
            <span className="text-xs font-bold bg-slate-100 text-slate-600 px-2 py-0.5 rounded-full">
              {filteredTransactions.length}
            </span>
          </h3>
          <p className="text-xs text-slate-500 font-medium">
            {t.table_subheading}
          </p>
        </div>

        {/* Action Controls */}
        <div className="flex flex-wrap items-center gap-2.5">
          
          {/* Search Input */}
          <div className="relative flex-1 sm:w-56">
            <Search className="w-4 h-4 text-slate-400 absolute left-3 top-1/2 -translate-y-1/2" />
            <input
              type="text"
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              placeholder={language === 'hi' ? 'ग्राहक या सामान खोजें...' : 'Search customer or items...'}
              className="w-full pl-9 pr-3 py-1.5 text-xs font-medium bg-slate-50 border border-slate-200 rounded-xl focus:bg-white focus:outline-none focus:ring-2 focus:ring-kirana-500"
            />
          </div>

          {/* Filter Tabs */}
          <div className="flex bg-slate-100 p-1 rounded-xl border border-slate-200 text-xs font-bold">
            {[
              { id: 'all', label: t.filter_all },
              { id: 'sale', label: t.filter_sales },
              { id: 'udhaar', label: t.filter_udhaar },
              { id: 'jama', label: t.filter_jama }
            ].map((tab) => (
              <button
                key={tab.id}
                onClick={() => onFilterChange(tab.id)}
                className={`px-2.5 py-1 rounded-lg transition-all ${
                  activeFilter === tab.id
                    ? 'bg-white text-slate-900 shadow-sm'
                    : 'text-slate-600 hover:text-slate-900'
                }`}
              >
                {tab.label}
              </button>
            ))}
          </div>

          {/* Add Manual Transaction Button */}
          <button
            onClick={() => setShowAddModal(true)}
            className="flex items-center gap-1.5 text-xs font-bold bg-kirana-600 hover:bg-kirana-700 text-white px-3.5 py-2 rounded-xl shadow-sm transition-all"
          >
            <Plus className="w-3.5 h-3.5 stroke-[3]" />
            <span>{t.btn_add_manual}</span>
          </button>

        </div>

      </div>

      {/* Table Content */}
      <div className="overflow-x-auto">
        <table className="w-full text-left border-collapse">
          <thead>
            <tr className="bg-slate-50/80 border-b border-slate-200/80 text-[11px] font-black text-slate-500 uppercase tracking-wider">
              <th className="py-3 px-4 sm:px-6">{t.col_datetime}</th>
              <th className="py-3 px-4">{t.col_customer}</th>
              <th className="py-3 px-4">{t.col_items}</th>
              <th className="py-3 px-4">{t.col_type}</th>
              <th className="py-3 px-4 text-right">{t.col_amount}</th>
              <th className="py-3 px-4 text-center">{t.col_status}</th>
              <th className="py-3 px-4 sm:px-6 text-right">{t.col_actions}</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-100 text-xs font-medium text-slate-700">
            {filteredTransactions.length === 0 ? (
              <tr>
                <td colSpan={7} className="py-12 text-center text-slate-400 font-semibold">
                  {language === 'hi' ? 'कोई लेन-देन नहीं मिला। आवाज़ से बोलकर नया हिसाब जोड़ें!' : 'No transactions found. Press mic to add!'}
                </td>
              </tr>
            ) : (
              filteredTransactions.map((tx) => (
                <tr key={tx.id} className="hover:bg-slate-50/60 transition-colors">
                  
                  {/* Date */}
                  <td className="py-3.5 px-4 sm:px-6 text-slate-500 whitespace-nowrap">
                    {formatDateTime(tx.date || tx.created_at)}
                  </td>

                  {/* Customer */}
                  <td className="py-3.5 px-4 font-bold text-slate-900 whitespace-nowrap">
                    {tx.customer_name || (
                      <span className="text-slate-400 font-normal italic">
                        {language === 'hi' ? 'साधारण बिक्री (Walk-in)' : 'Walk-in Sale'}
                      </span>
                    )}
                  </td>

                  {/* Items/Notes */}
                  <td className="py-3.5 px-4 max-w-xs">
                    {tx.items && tx.items.length > 0 ? (
                      <div className="flex flex-wrap gap-1">
                        {tx.items.map((i, idx) => (
                          <span
                            key={idx}
                            className="bg-slate-100 text-slate-700 text-[11px] px-1.5 py-0.5 rounded border border-slate-200"
                          >
                            {i.name} {i.quantity ? `(${i.quantity}${i.unit || ''})` : ''}
                          </span>
                        ))}
                      </div>
                    ) : (
                      <span className="text-slate-600 truncate block">{tx.notes || '—'}</span>
                    )}
                  </td>

                  {/* Type */}
                  <td className="py-3.5 px-4 whitespace-nowrap">
                    {getTypeBadge(tx.transaction_type)}
                  </td>

                  {/* Amount */}
                  <td className="py-3.5 px-4 text-right font-black text-slate-900 text-sm whitespace-nowrap">
                    <div>
                      <span
                        className={
                          tx.transaction_type === 'udhaar'
                            ? 'text-rose-600'
                            : tx.transaction_type === 'jama'
                            ? 'text-blue-600'
                            : 'text-emerald-700'
                        }
                      >
                        {formatINR(tx.total_amount)}
                      </span>
                      {tx.transaction_type === 'udhaar' && tx.payment_status === 'partial' && (
                        <div className="text-[10.5px] font-bold text-amber-700 mt-0.5">
                          ₹{tx.paid_amount || 0} जमा • ₹{Number(tx.total_amount) - (Number(tx.paid_amount) || 0)} बाकी
                        </div>
                      )}
                    </div>
                  </td>

                  {/* Payment Status */}
                  <td className="py-3.5 px-4 text-center whitespace-nowrap">
                    <span
                      className={`text-[10px] font-black px-2.5 py-0.5 rounded-full uppercase inline-flex items-center gap-1 ${
                        tx.payment_status === 'paid'
                          ? 'bg-emerald-100 text-emerald-800 border border-emerald-200'
                          : tx.payment_status === 'partial'
                          ? 'bg-amber-100 text-amber-800 border border-amber-200'
                          : 'bg-rose-100 text-rose-800 border border-rose-200'
                      }`}
                    >
                      {tx.payment_status === 'paid' 
                        ? `✓ ${t.badge_paid}` 
                        : tx.payment_status === 'partial' 
                        ? `⚡ ${t.badge_partial}` 
                        : `⏳ ${t.badge_unpaid}`}
                    </span>
                  </td>

                  {/* Actions */}
                  <td className="py-3.5 px-4 sm:px-6 text-right whitespace-nowrap">
                    <div className="flex items-center justify-end gap-1.5">
                      
                      {/* View & Print Receipt Button */}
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
                          className="px-2 py-1 rounded-lg text-blue-700 bg-blue-50 hover:bg-blue-100 border border-blue-200 transition-colors flex items-center gap-1 text-[11px] font-bold"
                          title={language === 'hi' ? 'रसीद देखें व प्रिंट करें' : 'View & Print Receipt'}
                        >
                          <Receipt className="w-3.5 h-3.5" />
                          <span className="hidden sm:inline">{t.btn_receipt}</span>
                        </button>
                      )}

                      <button
                        onClick={() => setEditingTx(tx)}
                        className="p-1.5 rounded-lg text-slate-400 hover:text-slate-700 hover:bg-slate-100 transition-colors"
                        title={t.btn_edit}
                      >
                        <Edit2 className="w-3.5 h-3.5" />
                      </button>
                      
                      <button
                        onClick={() => setDeletingId(tx.id)}
                        className="p-1.5 rounded-lg text-slate-400 hover:text-rose-600 hover:bg-rose-50 transition-colors"
                        title={t.btn_delete}
                      >
                        <Trash2 className="w-3.5 h-3.5" />
                      </button>
                    </div>
                  </td>

                </tr>
              ))
            )}
          </tbody>
        </table>
      </div>

      {/* Delete Confirmation Modal */}
      {deletingId && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-slate-900/50 backdrop-blur-sm animate-in fade-in">
          <div className="bg-white rounded-3xl p-6 max-w-sm w-full shadow-2xl border border-slate-200 animate-in zoom-in-95">
            <h4 className="text-base font-black text-slate-900 mb-1">एंट्री डिलीट करें?</h4>
            <p className="text-xs text-slate-500 mb-5">
              क्या आप वाकई यह लेन-देन डिलीट करना चाहते हैं? इससे ग्राहक का बकाया हिसाब अपडेट हो जाएगा।
            </p>
            <div className="flex justify-end gap-2">
              <button
                onClick={() => setDeletingId(null)}
                className="px-4 py-2 text-xs font-bold text-slate-600 hover:bg-slate-100 rounded-xl"
              >
                कैंसिल
              </button>
              <button
                onClick={() => {
                  onDelete(deletingId);
                  setDeletingId(null);
                }}
                className="px-4 py-2 text-xs font-bold bg-rose-600 hover:bg-rose-700 text-white rounded-xl shadow-sm"
              >
                डिलीट करें
              </button>
            </div>
          </div>
        </div>
      )}

      {/* Manual Add Modal */}
      {showAddModal && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-slate-900/50 backdrop-blur-sm animate-in fade-in">
          <div className="bg-white rounded-3xl p-6 max-w-md w-full shadow-2xl border border-slate-200 animate-in zoom-in-95">
            <div className="flex items-center justify-between mb-4">
              <h4 className="text-base font-black text-slate-900">नया लेन-देन जोड़ें</h4>
              <button onClick={() => setShowAddModal(false)} className="text-slate-400 hover:text-slate-600">
                <X className="w-5 h-5" />
              </button>
            </div>

            <form onSubmit={handleSaveManual} className="space-y-3">
              <div>
                <label className="block text-[11px] font-bold text-slate-500 uppercase mb-1">
                  लेन-देन का प्रकार (Type)
                </label>
                <div className="grid grid-cols-3 gap-2">
                  {[
                    { id: 'udhaar', label: 'उधार (Credit)' },
                    { id: 'jama', label: 'जमा (Payment)' },
                    { id: 'sale', label: 'बिक्री (Sale)' }
                  ].map((t) => (
                    <button
                      key={t.id}
                      type="button"
                      onClick={() => setManualForm({ ...manualForm, transaction_type: t.id as TransactionType })}
                      className={`py-2 text-xs font-bold rounded-xl border transition-all ${
                        manualForm.transaction_type === t.id
                          ? 'bg-kirana-600 text-white border-kirana-600 shadow-sm'
                          : 'bg-slate-50 text-slate-700 border-slate-200 hover:bg-slate-100'
                      }`}
                    >
                      {t.label}
                    </button>
                  ))}
                </div>
              </div>

              <div>
                <label className="block text-[11px] font-bold text-slate-500 uppercase mb-1">
                  ग्राहक का नाम (Customer Name)
                </label>
                <input
                  type="text"
                  value={manualForm.customer_name}
                  onChange={(e) => setManualForm({ ...manualForm, customer_name: e.target.value })}
                  placeholder="जैसे: Ramesh Kumar (बिक्री के लिए खाली छोड़ सकते हैं)"
                  className="w-full text-xs font-semibold p-2.5 bg-slate-50 border border-slate-200 rounded-xl focus:bg-white focus:ring-2 focus:ring-kirana-500"
                />
              </div>

              <div>
                <label className="block text-[11px] font-bold text-slate-500 uppercase mb-1">
                  रकम (Amount ₹)
                </label>
                <input
                  type="number"
                  step="0.01"
                  required
                  value={manualForm.total_amount}
                  onChange={(e) => setManualForm({ ...manualForm, total_amount: e.target.value })}
                  placeholder="₹ 500"
                  className="w-full text-base font-black p-2.5 bg-slate-50 border border-slate-200 rounded-xl focus:bg-white focus:ring-2 focus:ring-kirana-500"
                />
              </div>

              <div>
                <label className="block text-[11px] font-bold text-slate-500 uppercase mb-1">
                  विवरण (Notes / Items)
                </label>
                <input
                  type="text"
                  value={manualForm.notes}
                  onChange={(e) => setManualForm({ ...manualForm, notes: e.target.value })}
                  placeholder="सामान का विवरण"
                  className="w-full text-xs font-medium p-2.5 bg-slate-50 border border-slate-200 rounded-xl focus:bg-white focus:ring-2 focus:ring-kirana-500"
                />
              </div>

              <div className="flex justify-end gap-2 pt-2">
                <button
                  type="button"
                  onClick={() => setShowAddModal(false)}
                  className="px-4 py-2 text-xs font-bold text-slate-600 hover:bg-slate-100 rounded-xl"
                >
                  रद्द करें
                </button>
                <button
                  type="submit"
                  className="px-5 py-2 text-xs font-bold bg-kirana-600 hover:bg-kirana-700 text-white rounded-xl shadow-sm"
                >
                  सेव करें
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* Edit Modal */}
      {editingTx && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-slate-900/50 backdrop-blur-sm animate-in fade-in">
          <div className="bg-white rounded-3xl p-6 max-w-md w-full shadow-2xl border border-slate-200 animate-in zoom-in-95">
            <div className="flex items-center justify-between mb-4">
              <h4 className="text-base font-black text-slate-900">एंट्री एडिट करें</h4>
              <button onClick={() => setEditingTx(null)} className="text-slate-400 hover:text-slate-600">
                <X className="w-5 h-5" />
              </button>
            </div>

            <form onSubmit={handleSaveEdit} className="space-y-3">
              <div>
                <label className="block text-[11px] font-bold text-slate-500 uppercase mb-1">ग्राहक</label>
                <input
                  type="text"
                  value={editingTx.customer_name || ''}
                  onChange={(e) => setEditingTx({ ...editingTx, customer_name: e.target.value })}
                  className="w-full text-xs font-bold p-2.5 bg-slate-50 border border-slate-200 rounded-xl"
                />
              </div>

              <div>
                <label className="block text-[11px] font-bold text-slate-500 uppercase mb-1">रकम (₹)</label>
                <input
                  type="number"
                  step="0.01"
                  required
                  value={editingTx.total_amount}
                  onChange={(e) => setEditingTx({ ...editingTx, total_amount: Number(e.target.value) })}
                  className="w-full text-base font-black p-2.5 bg-slate-50 border border-slate-200 rounded-xl"
                />
              </div>

              <div>
                <label className="block text-[11px] font-bold text-slate-500 uppercase mb-1">प्रकार (Type)</label>
                <select
                  value={editingTx.transaction_type}
                  onChange={(e) => setEditingTx({ ...editingTx, transaction_type: e.target.value as TransactionType })}
                  className="w-full text-xs font-bold p-2.5 bg-slate-50 border border-slate-200 rounded-xl"
                >
                  <option value="udhaar">उधार (Udhaar)</option>
                  <option value="jama">जमा (Jama)</option>
                  <option value="sale">बिक्री (Sale)</option>
                </select>
              </div>

              <div>
                <label className="block text-[11px] font-bold text-slate-500 uppercase mb-1">विवरण (Notes)</label>
                <input
                  type="text"
                  value={editingTx.notes || ''}
                  onChange={(e) => setEditingTx({ ...editingTx, notes: e.target.value })}
                  className="w-full text-xs font-medium p-2.5 bg-slate-50 border border-slate-200 rounded-xl"
                />
              </div>

              <div className="flex justify-end gap-2 pt-2">
                <button
                  type="button"
                  onClick={() => setEditingTx(null)}
                  className="px-4 py-2 text-xs font-bold text-slate-600 hover:bg-slate-100 rounded-xl"
                >
                  रद्द करें
                </button>
                <button
                  type="submit"
                  className="px-5 py-2 text-xs font-bold bg-kirana-600 hover:bg-kirana-700 text-white rounded-xl shadow-sm"
                >
                  अपडेट करें
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

    </div>
  );
};
