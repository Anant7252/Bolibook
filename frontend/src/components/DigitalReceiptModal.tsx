import React from 'react';
import { 
  Receipt, 
  Printer, 
  MessageCircle, 
  X, 
  ShoppingBag,
  ExternalLink,
  ArrowUpRight 
} from 'lucide-react';
import type { BillReceipt, DashboardLanguage } from '../types';
import { formatINR } from '../utils/formatters';
import { TRANSLATIONS } from '../utils/translations';

interface DigitalReceiptModalProps {
  receipt: BillReceipt;
  language?: DashboardLanguage;
  readOnly?: boolean;
  onClose: () => void;
  onSaveToLedger?: (receipt: BillReceipt, type: 'sale' | 'udhaar') => void;
}

export const DigitalReceiptModal: React.FC<DigitalReceiptModalProps> = ({
  receipt,
  language = 'hi',
  readOnly = false,
  onClose,
  onSaveToLedger
}) => {
  const t = TRANSLATIONS[language];

  const handlePrint = () => {
    window.print();
  };

  const generateWhatsAppReceipt = () => {
    let msg = `🛒 *BoliBook Kirana Store*\n`;
    msg += `📄 *${t.receipt_no_label}:* ${receipt.receipt_no}\n`;
    msg += `📅 *दिनांक (Date):* ${receipt.created_at}\n`;
    if (receipt.customer_name) {
      msg += `👤 *${t.receipt_customer_label}:* ${receipt.customer_name}\n`;
    }
    if (receipt.payment_type) {
      msg += `💳 *भुगतान प्रकार:* ${receipt.payment_type}\n`;
    }
    msg += `--------------------------------\n`;
    receipt.items.forEach((item, idx) => {
      const qtyStr = item.quantity ? ` x ${item.quantity}${item.unit || ''}` : '';
      const priceStr = item.total_price ? ` = ${formatINR(item.total_price)}` : '';
      msg += `${idx + 1}. ${item.name}${qtyStr}${priceStr}\n`;
    });
    msg += `--------------------------------\n`;
    msg += `💰 *${t.receipt_total}* ${formatINR(receipt.total_amount)}\n\n`;
    msg += `${t.receipt_thank_you}`;
    return msg;
  };

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-slate-900/60 backdrop-blur-sm animate-in fade-in duration-150">
      <div className="bg-white rounded-3xl shadow-2xl border border-slate-200 max-w-lg w-full overflow-hidden animate-in zoom-in-95 duration-200 flex flex-col max-h-[90vh]">
        
        {/* Header */}
        <div className="bg-gradient-to-r from-kirana-700 to-emerald-600 px-6 py-4 text-white flex items-center justify-between no-print">
          <div className="flex items-center gap-2.5">
            <div className="w-9 h-9 rounded-xl bg-white/20 flex items-center justify-center backdrop-blur-sm">
              <Receipt className="w-5 h-5 stroke-[2.5]" />
            </div>
            <div>
              <h3 className="text-lg font-black tracking-tight">{t.receipt_title}</h3>
              <p className="text-xs text-white/80">{t.receipt_subtitle}</p>
            </div>
          </div>

          <button
            onClick={onClose}
            className="p-1.5 rounded-xl bg-white/10 hover:bg-white/20 text-white transition-all"
          >
            <X className="w-5 h-5" />
          </button>
        </div>

        {/* Printable Thermal Receipt Container */}
        <div className="p-6 overflow-y-auto flex-1 bg-slate-50/50">
          <div 
            id="printable-thermal-receipt" 
            className="bg-white border-2 border-dashed border-slate-300 rounded-2xl p-6 shadow-sm text-slate-800 font-mono text-xs max-w-sm mx-auto"
          >
            
            {/* Shop Header */}
            <div className="text-center pb-3 border-b border-dashed border-slate-300 mb-3">
              <h4 className="font-black text-lg tracking-wider uppercase font-sans text-slate-900">
                {t.receipt_shop_name}
              </h4>
              <p className="text-[11px] text-slate-500 font-sans">
                {t.receipt_shop_tag}
              </p>
              <div className="flex justify-between items-center text-[10px] text-slate-500 mt-2 font-sans border-t border-slate-100 pt-1">
                <span>{t.receipt_no_label}: <b className="text-slate-800">{receipt.receipt_no}</b></span>
                <span>{receipt.created_at}</span>
              </div>
              {receipt.customer_name && (
                <div className="text-left mt-1 text-[11px] font-sans font-bold text-slate-800">
                  {t.receipt_customer_label}: {receipt.customer_name}
                </div>
              )}
              {receipt.payment_type && (
                <div className="text-left text-[10px] font-sans text-slate-500">
                  Type: {receipt.payment_type}
                </div>
              )}
            </div>

            {/* Items Table */}
            <div className="space-y-2 mb-4">
              <div className="flex justify-between text-[11px] font-bold text-slate-500 uppercase border-b border-slate-200 pb-1">
                <span>सामान (Item)</span>
                <span>मात्रा (Qty)</span>
                <span className="text-right">रकम (Total)</span>
              </div>

              {receipt.items.length === 0 ? (
                <div className="py-2 text-center text-slate-400 italic">
                  किराना सामान
                </div>
              ) : (
                receipt.items.map((item, idx) => (
                  <div key={idx} className="flex justify-between items-center text-xs py-0.5">
                    <span className="font-sans font-semibold text-slate-800 max-w-[160px] truncate">
                      {idx + 1}. {item.name}
                    </span>
                    <span className="text-slate-500">
                      {item.quantity ? `${item.quantity} ${item.unit || ''}` : '1'}
                    </span>
                    <span className="font-bold text-slate-900 text-right">
                      {item.total_price ? formatINR(item.total_price) : formatINR(item.quantity ? item.quantity * 50 : 50)}
                    </span>
                  </div>
                ))
              )}
            </div>

            {/* Total Calculation Summary */}
            <div className="border-t border-dashed border-slate-300 pt-3 space-y-1">
              <div className="flex justify-between text-xs text-slate-600">
                <span>{t.receipt_subtotal}</span>
                <span>{formatINR(receipt.subtotal)}</span>
              </div>
              {receipt.discount && receipt.discount > 0 ? (
                <div className="flex justify-between text-xs text-emerald-600">
                  <span>Discount:</span>
                  <span>- {formatINR(receipt.discount)}</span>
                </div>
              ) : null}
              <div className="flex justify-between items-baseline text-base font-black text-slate-900 pt-1 border-t border-slate-200 font-sans">
                <span>{t.receipt_total}</span>
                <span className="text-kirana-700 text-xl font-black">{formatINR(receipt.total_amount)}</span>
              </div>
            </div>

            {/* Barcode representation */}
            <div className="text-center pt-4 border-t border-dashed border-slate-300 mt-4 space-y-1 font-sans">
              <div className="text-[10px] tracking-widest text-slate-400 font-mono">
                ||| | ||||| || |||| ||| |||| |
              </div>
              <p className="text-[10px] text-slate-400 italic">
                {t.receipt_thank_you}
              </p>
            </div>

          </div>
        </div>

        {/* Action Controls */}
        <div className="bg-slate-50 border-t border-slate-200 px-6 py-4 flex flex-wrap items-center justify-between gap-2.5 no-print">
          
          <div className="flex items-center gap-2">
            <button
              onClick={handlePrint}
              className="flex items-center gap-1.5 text-xs font-bold text-slate-700 hover:text-slate-900 bg-white border border-slate-300 hover:bg-slate-100 px-3.5 py-2 rounded-xl transition-all shadow-xs"
              title="रसीद प्रिंट / डाउनलोड करें"
            >
              <Printer className="w-3.5 h-3.5" />
              <span>{t.receipt_print_pdf}</span>
            </button>

            <a
              href={`https://wa.me/?text=${encodeURIComponent(generateWhatsAppReceipt())}`}
              target="_blank"
              rel="noreferrer"
              className="flex items-center gap-1 text-xs font-bold bg-emerald-600 hover:bg-emerald-700 text-white px-3.5 py-2 rounded-xl shadow-xs transition-all"
            >
              <MessageCircle className="w-3.5 h-3.5" />
              <span>{t.receipt_whatsapp}</span>
              <ExternalLink className="w-3 h-3 ml-0.5" />
            </a>
          </div>

          {!readOnly && onSaveToLedger && (
            <div className="flex items-center gap-2">
              <button
                onClick={() => onSaveToLedger(receipt, 'sale')}
                className="flex items-center gap-1.5 text-xs font-bold bg-emerald-100 hover:bg-emerald-200 text-emerald-900 px-3 py-2 rounded-xl transition-all border border-emerald-300"
              >
                <ShoppingBag className="w-3.5 h-3.5 text-emerald-700" />
                <span>{language === 'hi' ? 'बिक्री में जोड़ें' : 'Add to Sales'}</span>
              </button>

              {receipt.customer_name && (
                <button
                  onClick={() => onSaveToLedger(receipt, 'udhaar')}
                  className="flex items-center gap-1.5 text-xs font-bold bg-rose-600 hover:bg-rose-700 text-white px-3.5 py-2 rounded-xl transition-all shadow-sm"
                >
                  <ArrowUpRight className="w-3.5 h-3.5" />
                  <span>{language === 'hi' ? 'उधार में जोड़ें' : 'Add to Udhaar'}</span>
                </button>
              )}
            </div>
          )}

        </div>

      </div>
    </div>
  );
};
