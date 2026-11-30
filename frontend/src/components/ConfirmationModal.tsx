import React, { useState } from 'react';
import { 
  Check, 
  Edit3, 
  X, 
  Volume2, 
  AlertCircle, 
  ShoppingBag, 
  ArrowUpRight, 
  ArrowDownLeft, 
  Receipt, 
  CheckCircle2 
} from 'lucide-react';
import confetti from 'canvas-confetti';
import type { TransactionBase, DashboardLanguage, DebtSettlement, BillReceipt } from '../types';
import { formatINR } from '../utils/formatters';
import { TRANSLATIONS } from '../utils/translations';
import { soundEffects } from '../utils/audioChime';

interface ConfirmationModalProps {
  pendingTransactions: TransactionBase[];
  explanation: string;
  debtSettlement?: DebtSettlement | null;
  language?: DashboardLanguage;
  onConfirm: (confirmed: TransactionBase[]) => void;
  onCancel: () => void;
  onSpeak: (text: string) => void;
  onOpenReceipt?: (receipt: BillReceipt) => void;
}

export const ConfirmationModal: React.FC<ConfirmationModalProps> = ({
  pendingTransactions,
  explanation,
  debtSettlement,
  language = 'hi',
  onConfirm,
  onCancel,
  onSpeak,
  onOpenReceipt
}) => {
  const [drafts, setDrafts] = useState<TransactionBase[]>(pendingTransactions);
  const [isEditing, setIsEditing] = useState(false);
  const t = TRANSLATIONS[language];

  const handleFieldChange = (index: number, field: keyof TransactionBase, val: any) => {
    setDrafts((prev) => {
      const copy = [...prev];
      copy[index] = { ...copy[index], [field]: val };
      return copy;
    });
  };

  const handleConfirmSave = (forcedType?: 'udhaar' | 'paid' | 'partial') => {
    // If this is an in-place debt settlement with no new transaction draft
    if (drafts.length === 0 && debtSettlement) {
      try {
        soundEffects.playSuccessChime();
        confetti({
          particleCount: 80,
          spread: 60,
          origin: { y: 0.7 }
        });
      } catch {}
      onConfirm([]);
      return;
    }

    let finalDrafts = drafts;
    if (forcedType === 'partial') {
      finalDrafts = drafts.map((d) => ({
        ...d,
        transaction_type: 'udhaar' as const,
        payment_status: 'partial' as const,
        paid_amount: d.paid_amount || 0
      }));
    } else if (forcedType === 'udhaar') {
      finalDrafts = drafts.map((d) => ({
        ...d,
        transaction_type: 'udhaar' as const,
        payment_status: d.payment_status === 'partial' ? 'partial' : ('unpaid' as const),
        paid_amount: d.paid_amount || 0
      }));
    } else if (forcedType === 'paid') {
      finalDrafts = drafts.map((d) => ({
        ...d,
        transaction_type: d.customer_name ? ('jama' as const) : ('sale' as const),
        payment_status: 'paid' as const,
        paid_amount: d.total_amount,
        notes: (d.notes ? d.notes + ' ' : '') + '[Cash/Paid]'
      }));
    }

    try {
      soundEffects.playSuccessChime();
      confetti({
        particleCount: 80,
        spread: 60,
        origin: { y: 0.7 }
      });
    } catch {}

    onConfirm(finalDrafts);
  };

  const handleViewReceipt = () => {
    if (!onOpenReceipt) return;
    const first = drafts[0];
    const items = first?.items || [];
    const total = Number(first?.total_amount) || 0;
    const rcp: BillReceipt = {
      receipt_no: `RCP-${Math.floor(1000 + Math.random() * 9000)}`,
      customer_name: first?.customer_name,
      items: items,
      subtotal: total,
      total_amount: total,
      payment_type: first?.transaction_type === 'udhaar' ? 'Udhaar (Credit)' : 'Cash',
      created_at: new Date().toLocaleDateString('en-IN', {
        day: 'numeric',
        month: 'short',
        year: 'numeric',
        hour: '2-digit',
        minute: '2-digit'
      })
    };
    onOpenReceipt(rcp);
  };

  const getTypeBadge = (type: string, status: string) => {
    if (status === 'paid') {
      return (
        <span className="inline-flex items-center gap-1 bg-emerald-100 text-emerald-800 text-xs font-bold px-2.5 py-1 rounded-lg border border-emerald-200">
          <CheckCircle2 className="w-3.5 h-3.5" />
          {t.badge_paid}
        </span>
      );
    }
    if (status === 'partial') {
      return (
        <span className="inline-flex items-center gap-1 bg-amber-100 text-amber-800 text-xs font-bold px-2.5 py-1 rounded-lg border border-amber-300">
          <AlertCircle className="w-3.5 h-3.5 text-amber-600" />
          {language === 'hi' ? '⚡ आंशिक उधार (Partial)' : '⚡ Partial Udhaar'}
        </span>
      );
    }
    switch (type) {
      case 'udhaar':
        return (
          <span className="inline-flex items-center gap-1 bg-rose-100 text-rose-800 text-xs font-bold px-2.5 py-1 rounded-lg border border-rose-200">
            <ArrowUpRight className="w-3.5 h-3.5" />
            {language === 'hi' ? 'उधार (Udhaar)' : 'Udhaar (Credit)'}
          </span>
        );
      case 'jama':
        return (
          <span className="inline-flex items-center gap-1 bg-blue-100 text-blue-800 text-xs font-bold px-2.5 py-1 rounded-lg border border-blue-200">
            <ArrowDownLeft className="w-3.5 h-3.5" />
            {language === 'hi' ? 'जमा भुगतान (Payment)' : 'Payment Received'}
          </span>
        );
      case 'sale':
      default:
        return (
          <span className="inline-flex items-center gap-1 bg-emerald-100 text-emerald-800 text-xs font-bold px-2.5 py-1 rounded-lg border border-emerald-200">
            <ShoppingBag className="w-3.5 h-3.5" />
            {language === 'hi' ? 'नकद बिक्री (Cash Sale)' : 'Cash Sale'}
          </span>
        );
    }
  };

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-slate-900/60 backdrop-blur-sm animate-in fade-in duration-150">
      <div className="bg-white rounded-3xl shadow-2xl border border-slate-200 max-w-lg w-full overflow-hidden animate-in zoom-in-95 duration-200">
        
        {/* Header */}
        <div className="bg-gradient-to-r from-kirana-700 to-emerald-600 px-6 py-4 text-white flex items-center justify-between">
          <div className="flex items-center gap-2.5">
            <div className="w-9 h-9 rounded-xl bg-white/20 flex items-center justify-center backdrop-blur-sm">
              <Check className="w-5 h-5 stroke-[2.5]" />
            </div>
            <div>
              <h3 className="text-lg font-black tracking-tight">{t.confirm_title}</h3>
              <p className="text-xs text-white/80">{t.confirm_subtitle}</p>
            </div>
          </div>

          <button
            onClick={() => onSpeak(explanation)}
            className="p-2 rounded-xl bg-white/20 hover:bg-white/30 text-white transition-all flex items-center gap-1.5 text-xs font-semibold"
            title="आवाज़ में सुनें"
          >
            <Volume2 className="w-4 h-4" />
            <span className="hidden sm:inline">सुनें</span>
          </button>
        </div>

        {/* AI Explanation Banner */}
        <div className="bg-slate-50 border-b border-slate-200 px-6 py-3 flex items-start gap-2.5">
          <AlertCircle className="w-4 h-4 text-kirana-600 shrink-0 mt-0.5" />
          <p className="text-xs sm:text-sm font-semibold text-slate-700 leading-snug">
            {explanation}
          </p>
        </div>

        {/* Debt Settlement Alert Banner if applicable */}
        {debtSettlement && (
          <div className="bg-emerald-50 border-b border-emerald-200 px-6 py-2.5 flex items-center gap-2 text-emerald-800 text-xs font-bold">
            <CheckCircle2 className="w-4 h-4 text-emerald-600 shrink-0" />
            <span>
              {language === 'hi' 
                ? `यह भुगतान ग्राहक के पिछले ${debtSettlement.settled_transaction_ids.length} बिल को चुकता (PAID) मार्क करेगा!`
                : `This payment settles & marks ${debtSettlement.settled_transaction_ids.length} previous credit bill(s) as PAID!`}
            </span>
          </div>
        )}

        {/* Transaction Cards List or In-Place Debt Settlement Card */}
        {drafts.length === 0 && debtSettlement ? (
          <div className="p-6 space-y-4">
            <div className="bg-emerald-50/80 border border-emerald-200 rounded-2xl p-5 space-y-3.5 shadow-sm">
              <div className="flex items-center justify-between">
                <span className="inline-flex items-center gap-1.5 bg-emerald-100 text-emerald-800 text-xs font-black px-3 py-1 rounded-lg border border-emerald-300">
                  <CheckCircle2 className="w-4 h-4 text-emerald-600" />
                  {debtSettlement.fully_settled 
                    ? (language === 'hi' ? 'पूरा बिल चुकता (Full Paid)' : 'Fully Paid')
                    : (language === 'hi' ? 'आंशिक जमा (Partial Payment)' : 'Partial Payment')}
                </span>
                <span className="text-2xl font-black text-slate-900">
                  {formatINR(debtSettlement.payment_amount)}
                </span>
              </div>

              <div className="flex items-center justify-between text-sm py-1.5 border-t border-emerald-200/60">
                <span className="text-xs font-bold text-slate-500 uppercase tracking-wide">
                  {language === 'hi' ? 'ग्राहक (Customer):' : 'Customer:'}
                </span>
                <span className="font-bold text-slate-900 text-base">
                  {debtSettlement.customer_name}
                </span>
              </div>

              {debtSettlement.settled_updates && debtSettlement.settled_updates.length > 0 && (
                <div className="border-t border-emerald-200/60 pt-2.5 space-y-2">
                  <span className="text-[11px] font-bold text-slate-600 uppercase tracking-wider block">
                    {language === 'hi' ? 'मौजूदा बिल में बदलाव (In-Place Row Update):' : 'Existing Row In-Place Update:'}
                  </span>
                  {debtSettlement.settled_updates.map((upd, idx) => (
                    <div key={idx} className="bg-white p-3 rounded-xl border border-emerald-200 text-xs text-slate-700 space-y-1.5 shadow-xs">
                      <div className="flex items-center justify-between font-bold text-slate-900">
                        <span>मूल उधार: {formatINR(upd.total_amount)}</span>
                        <span className={upd.payment_status === 'paid' ? 'text-emerald-700' : 'text-amber-700'}>
                          {upd.payment_status === 'paid' 
                            ? (language === 'hi' ? '✓ पूरा चुकता (Paid)' : '✓ Full Paid')
                            : (language === 'hi' ? `⚡ ${formatINR(upd.paid_amount)} जमा (बाकी ${formatINR(upd.remaining_amount)})` : `⚡ Paid ${formatINR(upd.paid_amount)} (Bal ${formatINR(upd.remaining_amount)})`)}
                        </span>
                      </div>
                      <div className="text-[11px] text-emerald-800 font-medium bg-emerald-50 px-2 py-1 rounded border border-emerald-100 flex items-center gap-1">
                        <span>👉</span>
                        <span>{language === 'hi' ? 'नया रो (row) नहीं बनेगा, मौजूदा रो में ही स्टेटस चुकता/जमा होगा।' : 'No new row created. Existing row updated directly.'}</span>
                      </div>
                    </div>
                  ))}
                </div>
              )}

              <div className="flex items-center justify-between text-xs py-1.5 border-t border-emerald-200/60 text-slate-600 font-semibold">
                <span>{language === 'hi' ? 'बाकी बकाया उधार (Remaining Balance):' : 'Remaining Balance:'}</span>
                <span className="font-black text-slate-900 text-sm">{formatINR(debtSettlement.remaining_balance)}</span>
              </div>
            </div>
          </div>
        ) : (
          <div className="p-6 space-y-4 max-h-[55vh] overflow-y-auto">
            {drafts.map((tx, idx) => (
              <div
                key={idx}
                className="bg-slate-50/70 border border-slate-200 rounded-2xl p-4.5 space-y-3"
              >
                {/* Type and Amount Header */}
                <div className="flex items-center justify-between gap-2">
                  <div>{getTypeBadge(tx.transaction_type, tx.payment_status)}</div>
                  
                  {isEditing ? (
                    <div className="flex items-center gap-1">
                      <span className="text-sm font-bold text-slate-500">₹</span>
                      <input
                        type="number"
                        value={tx.total_amount}
                        onChange={(e) => handleFieldChange(idx, 'total_amount', Number(e.target.value))}
                        className="w-28 font-black text-lg text-slate-900 border border-slate-300 rounded-lg px-2 py-1 text-right focus:ring-2 focus:ring-kirana-500"
                      />
                    </div>
                  ) : tx.payment_status === 'partial' && tx.paid_amount ? (
                    <div className="text-right">
                      <span className="text-2xl font-black text-slate-900">
                        {formatINR(tx.total_amount)}
                      </span>
                      <div className="text-xs font-bold text-amber-700 mt-0.5">
                        ₹{tx.paid_amount} नकद जमा • ₹{Number(tx.total_amount) - Number(tx.paid_amount)} बाकी उधार
                      </div>
                    </div>
                  ) : (
                    <span className="text-2xl font-black text-slate-900">
                      {formatINR(tx.total_amount)}
                    </span>
                  )}
                </div>

                {/* Customer Row */}
                <div className="flex items-center justify-between text-sm py-1 border-t border-slate-200/60">
                  <span className="text-xs font-bold text-slate-500 uppercase tracking-wide">
                    {language === 'hi' ? 'ग्राहक:' : 'Customer:'}
                  </span>
                  {isEditing ? (
                    <input
                      type="text"
                      value={tx.customer_name || ''}
                      placeholder="ग्राहक का नाम"
                      onChange={(e) => handleFieldChange(idx, 'customer_name', e.target.value)}
                      className="font-bold text-slate-800 border border-slate-300 rounded-lg px-2 py-1 text-sm focus:ring-2 focus:ring-kirana-500"
                    />
                  ) : (
                    <span className="font-bold text-slate-800">
                      {tx.customer_name || (language === 'hi' ? 'साधारण ग्राहक (Walk-in)' : 'Walk-in Customer')}
                    </span>
                  )}
                </div>

                {/* Multi-Item Breakdown List */}
                {tx.items && tx.items.length > 0 && (
                  <div className="border-t border-slate-200/60 pt-2">
                    <span className="text-[11px] font-bold text-slate-500 uppercase tracking-wider block mb-1">
                      {language === 'hi' ? 'सामान (Items Breakdown):' : 'Items Breakdown:'}
                    </span>
                    <div className="space-y-1">
                      {tx.items.map((itm, i) => (
                        <div key={i} className="flex items-center justify-between text-xs font-medium text-slate-700 bg-white px-2.5 py-1.5 rounded-lg border border-slate-200/50">
                          <span className="font-semibold text-slate-800">
                            {i + 1}. {itm.name} {itm.quantity ? `(${itm.quantity} ${itm.unit || ''})` : ''}
                          </span>
                          {itm.total_price && (
                            <span className="font-bold text-slate-900">{formatINR(itm.total_price)}</span>
                          )}
                        </div>
                      ))}
                    </div>
                  </div>
                )}

                {/* Notes */}
                {tx.notes && (
                  <div className="text-[11px] text-slate-500 italic">
                    "{tx.notes}"
                  </div>
                )}

              </div>
            ))}
          </div>
        )}

        {/* Action Buttons: Instant Paid vs Udhaar vs Receipt OR In-Place Settlement */}
        {drafts.length === 0 && debtSettlement ? (
          <div className="bg-slate-50 border-t border-slate-200 px-6 py-4 space-y-2.5">
            <button
              onClick={() => handleConfirmSave()}
              className="w-full flex items-center justify-center gap-2 text-sm font-black bg-emerald-600 hover:bg-emerald-700 active:scale-95 text-white py-3.5 px-4 rounded-xl shadow-md transition-all"
            >
              <Check className="w-5 h-5 stroke-[3]" />
              <span>{language === 'hi' ? 'हाँ, पुराना बिल सीधे अपडेट करें (In-Place Update)' : 'Yes, Update Existing Bill (In-Place)'}</span>
            </button>
            <div className="flex justify-end">
              <button
                onClick={onCancel}
                className="flex items-center gap-1 text-xs font-bold text-rose-600 hover:bg-rose-50 px-3 py-1.5 rounded-lg transition-all"
              >
                <X className="w-3.5 h-3.5" />
                <span>{t.btn_cancel}</span>
              </button>
            </div>
          </div>
        ) : (
          <div className="bg-slate-50 border-t border-slate-200 px-6 py-4 space-y-2.5">
            {/* If draft has partial payment, render a dedicated primary partial confirmation button */}
            {drafts.some((d) => d.payment_status === 'partial') ? (
              <div className="space-y-2">
                <button
                  onClick={() => handleConfirmSave('partial')}
                  className="w-full flex items-center justify-center gap-2 text-sm font-black bg-amber-600 hover:bg-amber-700 active:scale-95 text-white py-3.5 px-4 rounded-xl shadow-md transition-all"
                >
                  <Check className="w-5 h-5 stroke-[3]" />
                  <span>
                    {language === 'hi'
                      ? `हाँ, आंशिक उधार दर्ज करें (₹${drafts[0].paid_amount || 0} जमा / ₹${Number(drafts[0].total_amount) - Number(drafts[0].paid_amount || 0)} बाकी उधार)`
                      : `Confirm Partial Udhaar (₹${drafts[0].paid_amount || 0} Paid / ₹${Number(drafts[0].total_amount) - Number(drafts[0].paid_amount || 0)} Due)`}
                  </span>
                </button>
                <div className="grid grid-cols-2 gap-2">
                  <button
                    onClick={() => handleConfirmSave('udhaar')}
                    className="text-xs font-bold text-slate-700 hover:text-slate-900 bg-white border border-slate-300 hover:bg-slate-50 py-2 px-2 rounded-lg transition-all"
                  >
                    {language === 'hi' ? 'पूरा उधार (Full Udhaar)' : 'Full Udhaar'}
                  </button>
                  <button
                    onClick={() => handleConfirmSave('paid')}
                    className="text-xs font-bold text-slate-700 hover:text-slate-900 bg-white border border-slate-300 hover:bg-slate-50 py-2 px-2 rounded-lg transition-all"
                  >
                    {language === 'hi' ? 'पूरा नकद (Full Cash)' : 'Full Cash'}
                  </button>
                </div>
              </div>
            ) : (
              /* Main Decision Buttons: Udhaar vs Paid */
              <div className="grid grid-cols-2 gap-2.5">
                <button
                  onClick={() => handleConfirmSave('udhaar')}
                  className="flex items-center justify-center gap-1.5 text-xs font-black bg-rose-600 hover:bg-rose-700 active:scale-95 text-white py-3 px-3 rounded-xl shadow-sm transition-all"
                >
                  <ArrowUpRight className="w-4 h-4 stroke-[2.5]" />
                  <span>{t.btn_add_to_debt}</span>
                </button>

                <button
                  onClick={() => handleConfirmSave('paid')}
                  className="flex items-center justify-center gap-1.5 text-xs font-black bg-kirana-600 hover:bg-kirana-700 active:scale-95 text-white py-3 px-3 rounded-xl shadow-sm transition-all"
                >
                  <Check className="w-4 h-4 stroke-[3]" />
                  <span>{t.btn_mark_as_paid}</span>
                </button>
              </div>
            )}

            {/* Secondary Actions: Receipt, Edit, Cancel */}
            <div className="flex items-center justify-between pt-1">
              <div className="flex items-center gap-2">
                <button
                  onClick={() => setIsEditing(!isEditing)}
                  className="flex items-center gap-1 text-xs font-bold text-slate-600 hover:text-slate-900 bg-white border border-slate-300 hover:bg-slate-100 px-3 py-1.5 rounded-lg transition-all"
                >
                  <Edit3 className="w-3.5 h-3.5" />
                  <span>{isEditing ? (language === 'hi' ? 'डन' : 'Done') : t.btn_edit}</span>
                </button>

                {onOpenReceipt && (
                  <button
                    onClick={handleViewReceipt}
                    className="flex items-center gap-1 text-xs font-bold text-blue-700 bg-blue-50 hover:bg-blue-100 border border-blue-200 px-3 py-1.5 rounded-lg transition-all"
                  >
                    <Receipt className="w-3.5 h-3.5" />
                    <span>{t.btn_view_receipt}</span>
                  </button>
                )}
              </div>

              <button
                onClick={onCancel}
                className="flex items-center gap-1 text-xs font-bold text-rose-600 hover:bg-rose-50 px-3 py-1.5 rounded-lg transition-all"
              >
                <X className="w-3.5 h-3.5" />
                <span>{t.btn_cancel}</span>
              </button>
            </div>
          </div>
        )}

      </div>
    </div>
  );
};
