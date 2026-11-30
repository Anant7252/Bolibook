import React, { useState } from 'react';
import { Mic, RefreshCw, Trash2, Sparkles, Volume2 } from 'lucide-react';
import type { DashboardLanguage } from '../types';
import { TRANSLATIONS } from '../utils/translations';

interface HeaderProps {
  demoMode: boolean;
  setDemoMode: (val: boolean) => void;
  onResetDemo: () => void;
  onClearAll: () => void;
  backendOnline: boolean;
  language?: DashboardLanguage;
  onLanguageChange?: (lang: DashboardLanguage) => void;
}

export const Header: React.FC<HeaderProps> = ({
  demoMode,
  setDemoMode,
  onResetDemo,
  onClearAll,
  backendOnline,
  language = 'hi',
  onLanguageChange
}) => {
  const [showConfirmReset, setShowConfirmReset] = useState(false);
  const t = TRANSLATIONS[language];
  const currentDate = new Date().toLocaleDateString(language === 'hi' ? 'hi-IN' : 'en-IN', {
    weekday: 'long',
    day: 'numeric',
    month: 'short',
    year: 'numeric'
  });

  return (
    <header className="bg-white border-b border-slate-200 sticky top-0 z-30 shadow-sm">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-3.5 flex flex-wrap items-center justify-between gap-4">
        
        {/* Brand & Tagline */}
        <div className="flex items-center gap-3">
          <div className="w-11 h-11 rounded-2xl bg-gradient-to-tr from-kirana-700 via-kirana-600 to-emerald-400 flex items-center justify-center text-white shadow-md shadow-kirana-600/25 ring-2 ring-kirana-500/20">
            <Mic className="w-6 h-6 stroke-[2.5]" />
          </div>
          <div>
            <div className="flex items-center gap-2">
              <h1 className="text-2xl font-black tracking-tight text-slate-900 font-sans">
                Boli<span className="text-kirana-600">Book</span>
              </h1>
              <span className="bg-amber-100 text-amber-800 text-[11px] font-bold px-2 py-0.5 rounded-full uppercase tracking-wider border border-amber-200">
                Kirana AI
              </span>
            </div>
            <p className="text-xs text-slate-500 font-medium hidden sm:block">
              {t.tagline}
            </p>
          </div>
        </div>

        {/* Date & System Status */}
        <div className="flex items-center gap-2 sm:gap-4 flex-wrap">
          {/* Indian Date */}
          <div className="hidden md:flex flex-col text-right">
            <span className="text-xs font-semibold text-slate-700">{currentDate}</span>
            <div className="flex items-center gap-1.5 justify-end">
              <span className={`w-2 h-2 rounded-full ${backendOnline ? 'bg-emerald-500 animate-pulse' : 'bg-amber-500'}`} />
              <span className="text-[11px] text-slate-500">
                {backendOnline ? 'AI Connected' : 'Connecting...'}
              </span>
            </div>
          </div>

          {/* Language Switcher (Hindi / English) */}
          {onLanguageChange && (
            <div className="flex items-center bg-slate-100 p-1 rounded-xl border border-slate-200 text-xs font-bold">
              <button
                type="button"
                onClick={() => onLanguageChange('hi')}
                className={`flex items-center gap-1 px-2.5 py-1 rounded-lg transition-all ${
                  language === 'hi'
                    ? 'bg-kirana-600 text-white shadow-xs'
                    : 'text-slate-600 hover:text-slate-900'
                }`}
                title="हिंदी भाषा चुनें"
              >
                <span>हिंदी</span>
              </button>
              <button
                type="button"
                onClick={() => onLanguageChange('en')}
                className={`flex items-center gap-1 px-2.5 py-1 rounded-lg transition-all ${
                  language === 'en'
                    ? 'bg-kirana-600 text-white shadow-xs'
                    : 'text-slate-600 hover:text-slate-900'
                }`}
                title="Switch to English"
              >
                <span>English</span>
              </button>
            </div>
          )}

          {/* Voice Language Indicator */}
          <div className="hidden xl:flex items-center gap-1.5 bg-slate-100 text-slate-700 text-xs font-medium px-3 py-1.5 rounded-lg border border-slate-200">
            <Volume2 className="w-3.5 h-3.5 text-kirana-600" />
            <span>{language === 'hi' ? 'हिंदी / Hinglish / English' : 'Hinglish / English / Hindi'}</span>
          </div>

          {/* Demo Mode Toggle */}
          <button
            onClick={() => setDemoMode(!demoMode)}
            className={`flex items-center gap-2 px-3.5 py-1.5 rounded-xl text-xs font-bold transition-all shadow-sm border ${
              demoMode
                ? 'bg-amber-500 text-white border-amber-600 ring-2 ring-amber-400/30'
                : 'bg-emerald-50 text-emerald-800 border-emerald-300 hover:bg-emerald-100'
            }`}
            title="Toggle between Demo Mock Mode and Real AI Services"
          >
            <Sparkles className="w-3.5 h-3.5" />
            <span>{demoMode ? 'Demo Mode Active' : 'Live AI Mode'}</span>
          </button>

          {/* Reset / Clear Data */}
          <div className="relative">
            <button
              onClick={() => setShowConfirmReset(!showConfirmReset)}
              className="flex items-center gap-1.5 text-xs font-medium text-slate-600 hover:text-slate-900 bg-slate-100 hover:bg-slate-200 px-3 py-1.5 rounded-xl border border-slate-200 transition-colors"
            >
              <RefreshCw className="w-3.5 h-3.5" />
              <span className="hidden sm:inline">Data Reset</span>
            </button>

            {/* Confirmation Dropdown */}
            {showConfirmReset && (
              <div className="absolute right-0 mt-2 w-64 bg-white rounded-2xl shadow-xl border border-slate-200 p-3 z-50 animate-in fade-in zoom-in-95 duration-100">
                <p className="text-xs font-bold text-slate-800 mb-2">Ledger Data Manage</p>
                <div className="space-y-1.5">
                  <button
                    onClick={() => {
                      onResetDemo();
                      setShowConfirmReset(false);
                    }}
                    className="w-full text-left px-2.5 py-1.5 text-xs text-slate-700 hover:bg-emerald-50 hover:text-emerald-800 rounded-lg font-medium flex items-center gap-2"
                  >
                    <RefreshCw className="w-3.5 h-3.5 text-emerald-600" />
                    Demo Data Load Karein
                  </button>
                  <button
                    onClick={() => {
                      if (window.confirm('Kya aap sach me saara data delete karke khali ledger shuru karna chahte hain?')) {
                        onClearAll();
                      }
                      setShowConfirmReset(false);
                    }}
                    className="w-full text-left px-2.5 py-1.5 text-xs text-rose-600 hover:bg-rose-50 rounded-lg font-medium flex items-center gap-2"
                  >
                    <Trash2 className="w-3.5 h-3.5" />
                    Khali Ledger (Delete All)
                  </button>
                </div>
              </div>
            )}
          </div>

        </div>

      </div>
    </header>
  );
};
