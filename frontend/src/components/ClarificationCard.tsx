import React, { useState, useEffect } from 'react';
import { HelpCircle, Send, Volume2, UserCheck, Users } from 'lucide-react';
import type { DashboardLanguage } from '../types';
import { TRANSLATIONS } from '../utils/translations';
import { soundEffects } from '../utils/audioChime';

interface ClarificationCardProps {
  question: string;
  customerCandidates?: string[];
  onAnswer: (answer: string) => void;
  onSpeak: (text: string) => void;
  language?: DashboardLanguage;
}

export const ClarificationCard: React.FC<ClarificationCardProps> = ({
  question,
  customerCandidates,
  onAnswer,
  onSpeak,
  language = 'hi'
}) => {
  const [reply, setReply] = useState('');
  const t = TRANSLATIONS[language];

  // Play gentle question chime when clarification card appears
  useEffect(() => {
    soundEffects.playQuestionChime();
  }, [question]);

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (reply.trim()) {
      onAnswer(reply.trim());
      setReply('');
    }
  };

  const quickAnswers = ['50 rupaye', '100 rupaye', 'Udhaar diya', 'Jama mila', 'Cash sale'];

  return (
    <div className="bg-gradient-to-r from-amber-50 to-orange-50 border-2 border-amber-300 rounded-3xl p-5 sm:p-6 shadow-md animate-in slide-in-from-top-4 duration-200">
      <div className="flex items-start justify-between gap-3 mb-3">
        <div className="flex items-center gap-2.5">
          <div className="w-9 h-9 rounded-2xl bg-amber-500 text-white flex items-center justify-center shadow-sm">
            {customerCandidates && customerCandidates.length > 0 ? (
              <Users className="w-5 h-5 stroke-[2.5]" />
            ) : (
              <HelpCircle className="w-5 h-5 stroke-[2.5]" />
            )}
          </div>
          <div>
            <h3 className="text-base font-black text-amber-950">
              {customerCandidates && customerCandidates.length > 0
                ? (language === 'hi' ? 'ग्राहक चुनें (Choose Customer)' : 'Choose Customer')
                : t.clarify_title}
            </h3>
            <p className="text-xs text-amber-700 font-medium">
              {customerCandidates && customerCandidates.length > 0
                ? (language === 'hi' ? 'एक जैसे नाम वाले कई ग्राहक मिले हैं' : 'Multiple matching customers found')
                : t.clarify_sub}
            </p>
          </div>
        </div>

        <button
          onClick={() => onSpeak(question)}
          className="p-2 rounded-xl bg-amber-200/60 hover:bg-amber-200 text-amber-900 transition-all flex items-center gap-1 text-xs font-bold"
          title="प्रश्न सुनें"
        >
          <Volume2 className="w-4 h-4" />
          <span className="hidden sm:inline">सुनें</span>
        </button>
      </div>

      {/* The Question Text */}
      <div className="bg-white/80 backdrop-blur-sm rounded-2xl p-4 border border-amber-200/80 mb-4">
        <p className="text-base sm:text-lg font-bold text-amber-950">
          "{question}"
        </p>
      </div>

      {/* Multiple Customer Candidates Pills */}
      {customerCandidates && customerCandidates.length > 0 && (
        <div className="mb-4 bg-white/90 p-4 rounded-2xl border border-amber-300">
          <span className="text-xs font-black text-slate-700 uppercase tracking-wider block mb-2 flex items-center gap-1.5">
            <UserCheck className="w-4 h-4 text-kirana-600" />
            <span>{t.clarify_choose_customer}</span>
          </span>
          <div className="grid grid-cols-1 sm:grid-cols-3 gap-2">
            {customerCandidates.map((name, idx) => (
              <button
                key={idx}
                type="button"
                onClick={() => onAnswer(name)}
                className="flex items-center justify-center gap-2 p-3 rounded-xl bg-amber-100/70 hover:bg-kirana-600 hover:text-white border border-amber-300 hover:border-kirana-600 text-slate-900 font-bold text-sm transition-all shadow-xs text-center"
              >
                <span>{name}</span>
              </button>
            ))}
          </div>
        </div>
      )}

      {/* Answer Form */}
      <form onSubmit={handleSubmit} className="flex gap-2">
        <input
          type="text"
          value={reply}
          onChange={(e) => setReply(e.target.value)}
          placeholder={
            customerCandidates && customerCandidates.length > 0
              ? (language === 'hi' ? "ग्राहक का पूरा नाम बोलें या लिखें (जैसे: 'Ramesh Sahu')..." : "Type or speak customer name...")
              : (language === 'hi' ? "जवाब यहाँ लिखें या बोलें (जैसे: '100 rupaye' या 'Udhaar')..." : "Type answer here...")
          }
          className="flex-1 bg-white border border-amber-300 rounded-xl px-4 py-2.5 text-sm font-semibold text-slate-800 placeholder:text-slate-400 focus:outline-none focus:ring-2 focus:ring-amber-500"
        />

        <button
          type="submit"
          disabled={!reply.trim()}
          className="bg-amber-600 hover:bg-amber-700 disabled:opacity-40 text-white px-4 py-2.5 rounded-xl font-bold text-xs flex items-center gap-1.5 shadow-sm transition-all"
        >
          <span>{t.clarify_send}</span>
          <Send className="w-3.5 h-3.5" />
        </button>
      </form>

      {/* Quick Option Pills when not customer candidates */}
      {(!customerCandidates || customerCandidates.length === 0) && (
        <div className="flex flex-wrap items-center gap-1.5 mt-3 pt-2 border-t border-amber-200/60">
          <span className="text-[11px] font-bold text-amber-800 uppercase tracking-wider">{t.clarify_quick}</span>
          {quickAnswers.map((ans, idx) => (
            <button
              key={idx}
              type="button"
              onClick={() => onAnswer(ans)}
              className="text-xs font-semibold bg-white hover:bg-amber-100 text-amber-900 border border-amber-300 px-2.5 py-1 rounded-lg transition-all"
            >
              {ans}
            </button>
          ))}
        </div>
      )}
    </div>
  );
};
