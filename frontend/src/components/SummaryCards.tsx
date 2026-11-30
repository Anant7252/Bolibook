import React from 'react';
import { ShoppingBag, ArrowUpRight, ArrowDownLeft, Scale } from 'lucide-react';
import type { DashboardMetrics, DashboardLanguage } from '../types';
import { TRANSLATIONS } from '../utils/translations';

interface SummaryCardsProps {
  metrics: DashboardMetrics;
  activeFilter?: string;
  onFilterChange?: (filter: string) => void;
  language?: DashboardLanguage;
}

export const SummaryCards: React.FC<SummaryCardsProps> = ({
  metrics,
  activeFilter,
  onFilterChange,
  language = 'hi'
}) => {
  const t = TRANSLATIONS[language];

  const cards = [
    {
      id: 'sale',
      label: t.today_sales,
      subtitle: t.today_sales_sub,
      amount: metrics.today_sales_formatted,
      numeric: metrics.today_sales,
      icon: ShoppingBag,
      color: 'border-emerald-200 bg-emerald-50/60 text-emerald-900',
      badgeBg: 'bg-emerald-100 text-emerald-800',
      iconBg: 'bg-emerald-600 text-white',
      accent: 'text-emerald-700'
    },
    {
      id: 'udhaar',
      label: t.today_udhaar,
      subtitle: t.today_udhaar_sub,
      amount: metrics.today_udhaar_formatted,
      numeric: metrics.today_udhaar,
      icon: ArrowUpRight,
      color: 'border-rose-200 bg-rose-50/60 text-rose-900',
      badgeBg: 'bg-rose-100 text-rose-800',
      iconBg: 'bg-rose-600 text-white',
      accent: 'text-rose-700'
    },
    {
      id: 'jama',
      label: t.today_jama,
      subtitle: t.today_jama_sub,
      amount: metrics.today_jama_formatted,
      numeric: metrics.today_jama,
      icon: ArrowDownLeft,
      color: 'border-blue-200 bg-blue-50/60 text-blue-900',
      badgeBg: 'bg-blue-100 text-blue-800',
      iconBg: 'bg-blue-600 text-white',
      accent: 'text-blue-700'
    },
    {
      id: 'all',
      label: t.total_outstanding,
      subtitle: t.total_outstanding_sub,
      amount: metrics.total_outstanding_formatted,
      numeric: metrics.total_outstanding,
      icon: Scale,
      color: 'border-amber-200 bg-amber-50/60 text-amber-900',
      badgeBg: 'bg-amber-100 text-amber-800',
      iconBg: 'bg-amber-600 text-white',
      accent: metrics.total_outstanding > 0 ? 'text-amber-800' : 'text-emerald-700'
    }
  ];

  return (
    <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
      {cards.map((card) => {
        const Icon = card.icon;
        const isSelected = activeFilter === card.id;

        return (
          <div
            key={card.id}
            onClick={() => onFilterChange && onFilterChange(card.id)}
            className={`p-5 rounded-2xl border transition-all duration-200 cursor-pointer shadow-sm hover:shadow-md ${card.color} ${
              isSelected ? 'ring-2 ring-slate-900 ring-offset-2' : ''
            }`}
          >
            <div className="flex items-center justify-between mb-3">
              <span className="text-xs font-bold uppercase tracking-wider text-slate-600">
                {card.label}
              </span>
              <div className={`w-9 h-9 rounded-xl flex items-center justify-center shadow-sm ${card.iconBg}`}>
                <Icon className="w-5 h-5 stroke-[2.2]" />
              </div>
            </div>

            <div className="flex items-baseline justify-between mt-1">
              <span className={`text-2xl sm:text-3xl font-black tracking-tight font-sans ${card.accent}`}>
                {card.amount}
              </span>
            </div>

            <p className="text-[11px] text-slate-500 font-medium mt-1">
              {card.subtitle}
            </p>
          </div>
        );
      })}
    </div>
  );
};
