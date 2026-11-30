import React, { useState, useEffect } from 'react';
import { Mic, Square, X, Send, Loader2, Sparkles } from 'lucide-react';
import type { DashboardLanguage } from '../types';
import { TRANSLATIONS } from '../utils/translations';

interface VoiceSectionProps {
  isRecording: boolean;
  recordingDuration: number;
  maxDuration: number;
  liveTranscript?: string;
  onStartRecording: () => void;
  onStopRecording: () => void;
  onCancelRecording: () => void;
  isTranscribing: boolean;
  isProcessing: boolean;
  transcript: string;
  setTranscript: (text: string) => void;
  onProcessCommand: (text: string) => void;
  errorMessage?: string | null;
  language?: DashboardLanguage;
}

const SAMPLE_COMMANDS = [
  { label: 'ग्राहक पहचान (Aarti ₹5 Chai)', text: 'Aarti ne ₹5 ki chai li' },
  { label: '4 सामान बिल (Multi-Item ₹1600)', text: 'user Ramesh ne ₹500 ki chai li, ₹500 ka shakkar liya, ₹200 ki dhaniya li, ₹400 ki sabzi li' },
  { label: 'उधार चुकता (Debt Settled)', text: 'Aarti ne apne udhaar ke ₹500 chuka rahi hai' },
  { label: 'Multi-Ramesh (Disambiguate)', text: 'Ramesh ka total udhaar kitna hai?' },
  { label: 'डिजिटल पर्ची (Bill & Receipt)', text: 'Calculate total bill for 2 kg sugar and 1 liter oil.' },
  { label: 'किराना सामान (Sugar/Chini)', text: 'Ramesh ne 2 kilo sugar li, 45 rupaye kilo.' },
  { label: 'दुकान बिक्री (Cash Sale)', text: 'Aaj 3500 rupaye ki sale hui.' },
  { label: 'उधार (Credit)', text: 'Ramesh ne 500 rupaye ka samaan udhaar liya.' }
];

export const VoiceSection: React.FC<VoiceSectionProps> = ({
  isRecording,
  recordingDuration,
  maxDuration,
  liveTranscript,
  onStartRecording,
  onStopRecording,
  onCancelRecording,
  isTranscribing,
  isProcessing,
  transcript,
  setTranscript,
  onProcessCommand,
  errorMessage,
  language = 'hi'
}) => {
  const [typedText, setTypedText] = useState(transcript);
  const t = TRANSLATIONS[language];

  useEffect(() => {
    setTypedText(transcript);
  }, [transcript]);

  const handleSend = () => {
    const textToProcess = typedText.trim();
    if (textToProcess) {
      onProcessCommand(textToProcess);
    }
  };

  const handleChipClick = (cmd: string) => {
    setTypedText(cmd);
    setTranscript(cmd);
    onProcessCommand(cmd);
  };

  // Format seconds to mm:ss
  const formatSeconds = (sec: number) => {
    const m = Math.floor(sec / 60);
    const s = sec % 60;
    return `${m.toString().padStart(2, '0')}:${s.toString().padStart(2, '0')}`;
  };

  return (
    <div className="bg-white rounded-3xl p-6 sm:p-8 border border-slate-200/80 shadow-md">
      
      {/* Title & Guidance */}
      <div className="text-center max-w-xl mx-auto mb-6">
        <h2 className="text-xl sm:text-2xl font-black text-slate-900 tracking-tight flex items-center justify-center gap-2">
          <span>{t.voice_heading}</span>
        </h2>
        <p className="text-xs sm:text-sm text-slate-500 mt-1 font-medium">
          {t.voice_subheading}
        </p>
      </div>

      {/* Main Microphone Action Area */}
      <div className="flex flex-col items-center justify-center py-4">
        
        {/* Record Button Container */}
        <div className="relative flex items-center justify-center">
          
          {/* Animated Wave Rings when recording */}
          {isRecording && (
            <div className="absolute inset-0 rounded-full bg-kirana-400/30 mic-recording-pulse scale-150" />
          )}

          {!isRecording ? (
            <button
              onClick={onStartRecording}
              disabled={isTranscribing || isProcessing}
              className="relative z-10 w-24 h-24 sm:w-28 sm:h-28 rounded-full bg-gradient-to-tr from-kirana-700 via-kirana-600 to-emerald-500 text-white flex flex-col items-center justify-center shadow-lg shadow-kirana-600/35 hover:scale-105 active:scale-95 transition-all duration-200 disabled:opacity-50"
              title="बोलने के लिए माइक दबाएं"
            >
              <Mic className="w-10 h-10 sm:w-12 sm:h-12 stroke-[2.2]" />
              <span className="text-[11px] font-bold mt-1 tracking-wide uppercase">बोलें (Speak)</span>
            </button>
          ) : (
            <div className="relative z-10 flex items-center gap-4">
              {/* Cancel Button */}
              <button
                onClick={onCancelRecording}
                className="w-12 h-12 rounded-full bg-slate-100 hover:bg-slate-200 text-slate-600 flex items-center justify-center transition-transform active:scale-90"
                title="रद्द करें (Cancel)"
              >
                <X className="w-5 h-5" />
              </button>

              {/* Stop Button */}
              <button
                onClick={onStopRecording}
                className="w-24 h-24 sm:w-28 sm:h-28 rounded-full bg-rose-600 hover:bg-rose-700 text-white flex flex-col items-center justify-center shadow-lg shadow-rose-600/30 scale-105 active:scale-95 transition-all"
                title="रिकॉर्डिंग रोकें (Stop)"
              >
                <Square className="w-8 h-8 fill-current" />
                <span className="text-[11px] font-bold mt-1 tracking-wide uppercase">रोकें (Stop)</span>
              </button>
            </div>
          )}
        </div>

        {/* Live Recording Timer & Audio Visualizer Bars */}
        {isRecording && (
          <div className="mt-5 flex flex-col items-center gap-2">
            <div className="flex items-center gap-1.5 h-8">
              {[...Array(9)].map((_, i) => (
                <div
                  key={i}
                  className="w-1.5 bg-kirana-600 rounded-full wave-bar"
                  style={{ animationDelay: `${i * 0.12}s` }}
                />
              ))}
            </div>
            <div className="flex items-center gap-2 text-rose-600 font-bold text-sm bg-rose-50 px-3 py-1 rounded-full border border-rose-200">
              <span className="w-2.5 h-2.5 rounded-full bg-rose-600 animate-ping" />
              <span>सुन रहे हैं: {formatSeconds(recordingDuration)} / {formatSeconds(maxDuration)}</span>
            </div>
            {liveTranscript && (
              <div className="mt-2 text-xs font-bold text-emerald-800 bg-emerald-50 px-4 py-1.5 rounded-xl border border-emerald-200 max-w-md animate-pulse">
                "{liveTranscript}"
              </div>
            )}
          </div>
        )}

        {/* Transcribing Spinner */}
        {isTranscribing && (
          <div className="mt-4 flex items-center gap-2 text-sm text-kirana-700 font-bold bg-kirana-50 px-4 py-2 rounded-xl border border-kirana-200 animate-pulse">
            <Loader2 className="w-4 h-4 animate-spin text-kirana-600" />
            <span>आवाज़ को टेक्स्ट में बदला जा रहा है (Transcribing Voice)...</span>
          </div>
        )}

        {/* Processing Spinner */}
        {isProcessing && (
          <div className="mt-4 flex items-center gap-2 text-sm text-indigo-700 font-bold bg-indigo-50 px-4 py-2 rounded-xl border border-indigo-200 animate-pulse">
            <Sparkles className="w-4 h-4 animate-spin text-indigo-600" />
            <span>AI हिसाब समझकर प्रोसेस कर रहा है...</span>
          </div>
        )}

        {/* Error message */}
        {errorMessage && (
          <div className="mt-4 max-w-md text-xs font-semibold text-rose-700 bg-rose-50 border border-rose-200 rounded-xl px-4 py-2.5 text-center">
            {errorMessage}
          </div>
        )}

      </div>

      {/* Transcript Input & Edit Area */}
      <div className="mt-4 max-w-2xl mx-auto">
        <label className="block text-xs font-bold text-slate-700 mb-1.5 uppercase tracking-wider">
          पहचानी गई आवाज़ / टेक्स्ट (Recognized Speech or Type Command)
        </label>
        
        <div className="relative">
          <textarea
            value={typedText}
            onChange={(e) => setTypedText(e.target.value)}
            onKeyDown={(e) => {
              if (e.key === 'Enter' && !e.shiftKey) {
                e.preventDefault();
                handleSend();
              }
            }}
            placeholder="जैसे: 'Ramesh ne 500 rupaye udhaar liya' ya 'Aaj 2000 ki sale hui'..."
            rows={2}
            className="w-full text-base sm:text-lg font-medium text-slate-800 bg-slate-50 border border-slate-300 rounded-2xl p-4 pr-14 focus:bg-white focus:outline-none focus:ring-2 focus:ring-kirana-500 focus:border-kirana-500 transition-all placeholder:text-slate-400 resize-none"
          />

          <button
            onClick={handleSend}
            disabled={!typedText.trim() || isProcessing || isTranscribing}
            className="absolute right-3 bottom-3 w-10 h-10 rounded-xl bg-kirana-600 hover:bg-kirana-700 disabled:opacity-40 text-white flex items-center justify-center shadow-md shadow-kirana-600/20 transition-all"
            title="प्रोसेस करें"
          >
            <Send className="w-5 h-5 stroke-[2.2]" />
          </button>
        </div>
      </div>

      {/* Quick Test Voice Chips for Shopkeepers & Judges */}
      <div className="mt-6 pt-5 border-t border-slate-100">
        <div className="flex items-center gap-2 mb-2.5">
          <Sparkles className="w-4 h-4 text-amber-500" />
          <span className="text-xs font-bold text-slate-600 uppercase tracking-wider">
            क्लिक करके टेस्ट करें (Quick Spoken Commands)
          </span>
        </div>
        
        <div className="flex flex-wrap gap-2">
          {SAMPLE_COMMANDS.map((cmd, idx) => (
            <button
              key={idx}
              onClick={() => handleChipClick(cmd.text)}
              disabled={isProcessing || isTranscribing}
              className="text-xs font-semibold bg-slate-100 hover:bg-kirana-50 hover:text-kirana-800 hover:border-kirana-300 text-slate-700 px-3 py-1.5 rounded-xl border border-slate-200 transition-all text-left flex items-center gap-1.5 disabled:opacity-50"
            >
              <span className="w-1.5 h-1.5 rounded-full bg-kirana-500" />
              <span>{cmd.text}</span>
            </button>
          ))}
        </div>
      </div>

    </div>
  );
};
