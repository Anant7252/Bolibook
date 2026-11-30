import React from 'react';
import { Bot, Volume2, CheckCircle2 } from 'lucide-react';

interface AssistantResponseCardProps {
  message: string;
  source?: string;
  onSpeak: (text: string) => void;
  queryResult?: any;
}

export const AssistantResponseCard: React.FC<AssistantResponseCardProps> = ({
  message,
  source,
  onSpeak,
  queryResult
}) => {
  if (!message) return null;

  return (
    <div className="bg-slate-900 text-white rounded-3xl p-5 sm:p-6 shadow-lg border border-slate-800 animate-in fade-in duration-200">
      <div className="flex items-center justify-between gap-3 mb-2">
        <div className="flex items-center gap-2.5">
          <div className="w-8 h-8 rounded-xl bg-kirana-600 flex items-center justify-center text-white shadow-sm">
            <Bot className="w-4 h-4 stroke-[2.5]" />
          </div>
          <span className="text-xs font-bold uppercase tracking-wider text-kirana-400">
            BoliBook AI सहायक (Assistant)
          </span>
          {source && (
            <span className="text-[10px] bg-slate-800 text-slate-400 px-2 py-0.5 rounded-full uppercase font-medium">
              {source}
            </span>
          )}
        </div>

        <button
          onClick={() => onSpeak(message)}
          className="p-2 rounded-xl bg-slate-800 hover:bg-slate-700 text-kirana-400 hover:text-kirana-300 transition-all flex items-center gap-1.5 text-xs font-bold"
          title="आवाज़ सुनें (Listen)"
        >
          <Volume2 className="w-4 h-4" />
          <span className="hidden sm:inline">सुनें</span>
        </button>
      </div>

      <p className="text-base sm:text-lg font-bold text-slate-100 leading-snug">
        "{message}"
      </p>

      {queryResult && queryResult.display_message && (
        <div className="mt-3 pt-3 border-t border-slate-800 text-xs font-semibold text-emerald-400 flex items-center gap-1.5">
          <CheckCircle2 className="w-4 h-4 text-emerald-400 shrink-0" />
          <span>{queryResult.display_message}</span>
        </div>
      )}
    </div>
  );
};
