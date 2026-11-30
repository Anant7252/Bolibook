import React, { useState, useEffect, useCallback } from 'react';
import { Header } from './components/Header';
import { SummaryCards } from './components/SummaryCards';
import { VoiceSection } from './components/VoiceSection';
import { ConfirmationModal } from './components/ConfirmationModal';
import { ClarificationCard } from './components/ClarificationCard';
import { AssistantResponseCard } from './components/AssistantResponseCard';
import { TransactionTable } from './components/TransactionTable';
import { CustomerLedger } from './components/CustomerLedger';
import { DigitalReceiptModal } from './components/DigitalReceiptModal';

import { useAudioRecorder } from './hooks/useAudioRecorder';
import { useLedgerStorage } from './hooks/useLedgerStorage';
import { 
  checkBackendHealth, 
  transcribeAudio, 
  processAssistantCommand, 
  playTTSVoice 
} from './services/api';
import type { 
  TransactionBase, 
  AssistantProcessResponse, 
  BillReceipt, 
  DashboardLanguage, 
  DebtSettlement 
} from './types';
import { TRANSLATIONS } from './utils/translations';

export const App: React.FC = () => {
  // Language State (Hindi by default, toggleable to English)
  const [language, setLanguage] = useState<DashboardLanguage>(() => {
    try {
      const saved = localStorage.getItem('bolibook_language');
      if (saved === 'hi' || saved === 'en') return saved;
    } catch {}
    return 'hi';
  });

  const handleLanguageChange = (newLang: DashboardLanguage) => {
    setLanguage(newLang);
    try {
      localStorage.setItem('bolibook_language', newLang);
    } catch {}
  };

  const t = TRANSLATIONS[language];

  // Ledger state & persistence
  const {
    transactions,
    metrics,
    customerSummaries,
    addTransaction,
    updateTransaction,
    deleteTransaction,
    applyDebtSettlement,
    resetDemoData,
    clearAllData
  } = useLedgerStorage();

  // Audio Recording Hook
  const {
    isRecording,
    duration,
    maxDuration,
    audioBlob,
    liveTranscript,
    error: micError,
    startRecording,
    stopRecording,
    cancelRecording,
    clearAudioBlob,
    clearLiveTranscript
  } = useAudioRecorder();

  // App UI & Workflow States
  const [demoMode, setDemoMode] = useState(false);
  const [backendOnline, setBackendOnline] = useState(false);
  const [isTranscribing, setIsTranscribing] = useState(false);
  const [isProcessing, setIsProcessing] = useState(false);
  const [transcript, setTranscript] = useState('');
  const [activeTab, setActiveTab] = useState<'transactions' | 'ledger'>('transactions');
  const [tableFilter, setTableFilter] = useState('all');

  // Automated Voice Demonstration state (shows real visual mic waves, timers & speech bubbles)
  const [simulatedRecording, setSimulatedRecording] = useState(false);
  const [simulatedLiveTranscript, setSimulatedLiveTranscript] = useState('');
  const [simulatedDuration, setSimulatedDuration] = useState(0);

  // Confirmation, Clarification, & Digital Receipt Modals
  const [pendingDrafts, setPendingDrafts] = useState<TransactionBase[] | null>(null);
  const [pendingExplanation, setPendingExplanation] = useState<string>('');
  const [pendingDebtSettlement, setPendingDebtSettlement] = useState<DebtSettlement | null>(null);
  const [clarificationQuestion, setClarificationQuestion] = useState<string | null>(null);
  const [customerCandidates, setCustomerCandidates] = useState<string[] | null>(null);
  const [billReceipt, setBillReceipt] = useState<BillReceipt | null>(null);
  const [viewOnlyReceipt, setViewOnlyReceipt] = useState<BillReceipt | null>(null);
  const [assistantMessage, setAssistantMessage] = useState<string>(
    language === 'hi'
      ? 'नमस्ते! मैं BoliBook AI हूँ। अपनी दुकान का कोई भी हिसाब बोलकर दर्ज करें।'
      : 'Hello! I am BoliBook AI. Maintain your store ledger simply by speaking naturally.'
  );
  const [queryResult, setQueryResult] = useState<any>(null);

  // Conversational Context for follow-ups
  const [conversationContext, setConversationContext] = useState<{
    last_customer?: string | null;
    pending_draft?: TransactionBase | null;
    customer_candidates?: string[] | null;
  }>({});

  // Check backend health periodically
  useEffect(() => {
    let isMounted = true;
    const check = async () => {
      const res = await checkBackendHealth();
      if (isMounted) {
        setBackendOnline(res.healthy);
        if (res.gemini_configured) {
          setDemoMode(false);
        }
      }
    };
    check();
    const interval = setInterval(check, 10000);
    return () => {
      isMounted = false;
      clearInterval(interval);
    };
  }, []);

  // Play audio TTS
  const handleSpeak = useCallback((text: string) => {
    playTTSVoice(text);
  }, []);

  // When audio recording finishes, process real audio or live transcript
  useEffect(() => {
    if (audioBlob) {
      handleAudioUploaded(audioBlob);
    }
  }, [audioBlob]);

  const handleAudioUploaded = async (blob: Blob) => {
    setIsTranscribing(true);
    clearAudioBlob();

    let finalTranscript = liveTranscript.trim();

    // If browser speech recognition was not available or empty, check backend STT
    if (!finalTranscript) {
      try {
        const sttResult = await transcribeAudio(blob, demoMode);
        if (sttResult.success && sttResult.transcript) {
          finalTranscript = sttResult.transcript.trim();
        }
      } catch (err) {
        console.warn('Backend STT failed:', err);
      }
    }

    clearLiveTranscript();
    setIsTranscribing(false);

    if (finalTranscript) {
      setTranscript(finalTranscript);
      await handleProcessCommand(finalTranscript);
    } else {
      setAssistantMessage(
        language === 'hi'
          ? 'आवाज़ साफ़ सुनाई नहीं दी। कृपया माइक के पास आकर दोबारा बोलें या नीचे टाइप करें।'
          : 'Could not hear voice clearly. Please speak closer to microphone or type below.'
      );
    }
  };

  // Main Command Processing
  const handleProcessCommand = async (commandText: string) => {
    if (!commandText || !commandText.trim()) return;

    setIsProcessing(true);
    setClarificationQuestion(null);
    setCustomerCandidates(null);
    setQueryResult(null);
    setPendingDebtSettlement(null);

    try {
      const resp: AssistantProcessResponse = await processAssistantCommand(
        commandText.trim(),
        conversationContext,
        transactions,
        demoMode
      );

      setAssistantMessage(resp.explanation_hi);

      // CRITICAL SPEAKING POLICY: Only speak when asking a question or clarification!
      if (resp.should_speak || resp.clarification_question || (resp.customer_candidates && resp.customer_candidates.length > 1)) {
        const textToSpeak = resp.clarification_question || resp.explanation_hi;
        handleSpeak(textToSpeak);
      }

      // Handle queries
      if (resp.query_result) {
        setQueryResult(resp.query_result);
      }

      // Handle Digital Bill / Receipt Generation
      if (resp.bill_receipt) {
        setBillReceipt(resp.bill_receipt);
      }

      // Handle Debt Settlement (In-place update of target udhaar row, no duplicate row!)
      if (resp.debt_settlement) {
        setPendingDebtSettlement(resp.debt_settlement);
        setPendingDrafts([]); // Triggers ConfirmationModal for in-place settlement
        setPendingExplanation(resp.explanation_hi);
      }

      // Handle Multiple Customer Ambiguity Candidates (Disambiguation)
      if (resp.customer_candidates && resp.customer_candidates.length > 0) {
        setCustomerCandidates(resp.customer_candidates);
        setClarificationQuestion(
          resp.clarification_question || 
          (language === 'hi' ? 'कृपया बताएं किस ग्राहक का हिसाब देखना या जोड़ना है:' : 'Please choose which customer:')
        );
        const draft = (resp.transactions && resp.transactions.length > 0) ? resp.transactions[0] : null;
        setConversationContext((prev) => ({
          ...prev,
          customer_candidates: resp.customer_candidates,
          pending_draft: draft || prev.pending_draft
        }));
      }
      // Handle other clarifications (missing price, ambiguous transaction)
      else if (resp.clarification_question || (resp.missing_information && resp.missing_information.length > 0)) {
        setClarificationQuestion(
          resp.clarification_question || 
          (language === 'hi' ? 'कुछ जानकारी अधूरी है। कृपया दोबारा बताएं।' : 'Information is incomplete. Please clarify.')
        );
        if (resp.transactions && resp.transactions.length > 0) {
          setConversationContext((prev) => ({
            ...prev,
            pending_draft: resp.transactions[0]
          }));
        }
      } 
      // Handle corrections / updates
      else if (resp.correction) {
        if (resp.correction.action === 'update' && resp.correction.target_id && resp.correction.new_amount) {
          updateTransaction(resp.correction.target_id, {
            total_amount: Number(resp.correction.new_amount)
          });
        } else if (resp.correction.action === 'delete' && resp.correction.target_id) {
          deleteTransaction(resp.correction.target_id);
        }
      }
      // Handle transaction creations: Ask confirmation before saving!
      else if (resp.transactions && resp.transactions.length > 0) {
        if (resp.requires_confirmation) {
          setPendingDrafts(resp.transactions);
          setPendingExplanation(resp.explanation_hi);
        } else {
          resp.transactions.forEach((tx) => addTransaction(tx));
        }

        const firstCust = resp.transactions[0]?.customer_name;
        if (firstCust) {
          setConversationContext({
            last_customer: firstCust,
            pending_draft: null,
            customer_candidates: null
          });
        }
      }

    } catch (err: any) {
      console.error('Command processing failed:', err);
      setAssistantMessage('त्रुटि (Error): ' + (err.message || String(err)));
    } finally {
      setIsProcessing(false);
    }
  };

  // Confirm pending transaction(s) - Handles Udhaar, Cash Sale, and In-Place Debt Settlement!
  const handleConfirmSave = (confirmed: TransactionBase[]) => {
    if (pendingDebtSettlement) {
      // In-place debt settlement: updates the existing udhaar row directly without adding a new row!
      applyDebtSettlement(pendingDebtSettlement);
      const isFull = pendingDebtSettlement.fully_settled;
      const confirmMsg = language === 'hi'
        ? `${pendingDebtSettlement.customer_name} का ₹${pendingDebtSettlement.payment_amount} जमा कर दिया गया है। ${isFull ? 'उधार पूरा चुकता हो गया है (Paid)। कोई नया रो नहीं बनाया गया।' : `बाकी उधार ₹${pendingDebtSettlement.remaining_balance} है। पुराना बिल अपडेट हो गया है।`}`
        : `Payment of ₹${pendingDebtSettlement.payment_amount} updated in-place for ${pendingDebtSettlement.customer_name}. ${isFull ? 'Marked as Fully Paid!' : `Remaining dues: ₹${pendingDebtSettlement.remaining_balance}.`}`;
      setAssistantMessage(confirmMsg);
    } else {
      confirmed.forEach((tx) => {
        addTransaction(tx);
      });
      const first = confirmed[0];
      const isPartial = first?.payment_status === 'partial' && (first?.paid_amount || 0) > 0;
      const confirmMsg = language === 'hi'
        ? (isPartial
            ? `${first?.customer_name || 'साधारण लेन-देन'} का ₹${first?.total_amount} में से ₹${first?.paid_amount} जमा हुआ और ₹${Number(first?.total_amount) - Number(first?.paid_amount || 0)} बाकी उधार दर्ज हो गया।`
            : `${first?.customer_name || 'साधारण लेन-देन'} का ₹${first?.total_amount} खाते में दर्ज हो गया है।`)
        : (isPartial
            ? `Recorded ₹${first?.total_amount} for ${first?.customer_name || 'Walk-in'} (₹${first?.paid_amount} paid, ₹${Number(first?.total_amount) - Number(first?.paid_amount || 0)} remaining udhaar).`
            : `Recorded ₹${first?.total_amount} for ${first?.customer_name || 'Walk-in'} in ledger.`);
      setAssistantMessage(confirmMsg);
    }

    setPendingDrafts(null);
    setPendingExplanation('');
    setPendingDebtSettlement(null);
  };

  // Save digital receipt directly to ledger
  const handleSaveReceiptToLedger = (rcp: BillReceipt, type: 'sale' | 'udhaar') => {
    addTransaction({
      customer_name: type === 'udhaar' ? rcp.customer_name || 'Customer' : null,
      transaction_type: type,
      items: rcp.items,
      total_amount: rcp.total_amount,
      payment_status: type === 'sale' ? 'paid' : 'unpaid',
      notes: `Bill #${rcp.receipt_no}`,
      date: new Date().toISOString()
    });
    setBillReceipt(null);
    const msg = language === 'hi'
      ? `रसीद #${rcp.receipt_no} (₹${rcp.total_amount}) ${type === 'sale' ? 'बिक्री' : 'उधार'} में दर्ज कर ली गई है।`
      : `Receipt #${rcp.receipt_no} (₹${rcp.total_amount}) recorded as ${type}.`;
    setAssistantMessage(msg);
  };

  // Clarification answered (including customer candidate selection)
  const handleClarificationAnswer = (answer: string) => {
    setClarificationQuestion(null);
    setCustomerCandidates(null);

    // If there was a pending transaction draft waiting for customer name:
    if (conversationContext.pending_draft) {
      const draft = { ...conversationContext.pending_draft, customer_name: answer };
      setConversationContext({
        last_customer: answer,
        pending_draft: null,
        customer_candidates: null
      });
      setPendingDrafts([draft]);
      setPendingExplanation(
        language === 'hi'
          ? `${answer} के खाते में ₹${draft.total_amount} जोड़ने के लिए तैयार है।`
          : `Ready to record ₹${draft.total_amount} for ${answer}.`
      );
      return;
    }

    handleProcessCommand(answer);
  };

  useEffect(() => {
    const startVoice = (initialText: string = '') => {
      setSimulatedRecording(true);
      setSimulatedLiveTranscript(initialText);
      setSimulatedDuration(1);
    };

    const updateVoice = (speechText: string, sec: number) => {
      setSimulatedLiveTranscript(speechText);
      setSimulatedDuration(sec);
    };

    const finishVoice = async (finalText: string) => {
      setSimulatedRecording(false);
      setIsTranscribing(true);
      await new Promise((r) => setTimeout(r, 600));
      setIsTranscribing(false);
      setTranscript(finalText);
      await handleProcessCommand(finalText);
    };

    (window as any).__startVoiceRecording = startVoice;
    (window as any).__updateVoiceSpeech = updateVoice;
    (window as any).__finishVoiceRecording = finishVoice;
    (window as any).__startSimulatedVoice = startVoice;
    (window as any).__streamSimulatedVoice = updateVoice;
    (window as any).__stopSimulatedVoice = finishVoice;
  }, [handleProcessCommand]);

  return (
    <div className="min-h-screen bg-slate-100/70 text-slate-800 flex flex-col font-sans">
      
      {/* Top Header with Language Switcher */}
      <Header
        demoMode={demoMode}
        setDemoMode={setDemoMode}
        onResetDemo={resetDemoData}
        onClearAll={clearAllData}
        backendOnline={backendOnline}
        language={language}
        onLanguageChange={handleLanguageChange}
      />

      {/* Main Container */}
      <main className="flex-1 max-w-7xl w-full mx-auto px-4 sm:px-6 lg:px-8 py-6 space-y-6">
        
        {/* Metric Summary Cards */}
        <SummaryCards
          metrics={metrics}
          activeFilter={tableFilter}
          language={language}
          onFilterChange={(f) => {
            setTableFilter(f);
            setActiveTab('transactions');
          }}
        />

        {/* Voice Recording & Prompt Action Area */}
        <VoiceSection
          isRecording={isRecording || simulatedRecording}
          recordingDuration={simulatedRecording ? simulatedDuration : duration}
          maxDuration={maxDuration}
          liveTranscript={simulatedRecording ? simulatedLiveTranscript : liveTranscript}
          onStartRecording={startRecording}
          onStopRecording={() => {
            if (simulatedRecording) {
              setSimulatedRecording(false);
            } else {
              stopRecording();
            }
          }}
          onCancelRecording={cancelRecording}
          isTranscribing={isTranscribing}
          isProcessing={isProcessing}
          transcript={transcript}
          setTranscript={setTranscript}
          onProcessCommand={handleProcessCommand}
          errorMessage={micError}
          language={language}
        />

        {/* Clarification Alert Card (handles missing price & multiple customer disambiguation) */}
        {clarificationQuestion && (
          <ClarificationCard
            question={clarificationQuestion}
            customerCandidates={customerCandidates || undefined}
            onAnswer={handleClarificationAnswer}
            onSpeak={handleSpeak}
            language={language}
          />
        )}

        {/* AI Assistant Feedback Card */}
        <AssistantResponseCard
          message={assistantMessage}
          onSpeak={handleSpeak}
          queryResult={queryResult}
        />

        {/* View Switcher Tabs (Transactions Table vs Customer Ledger) */}
        <div className="flex items-center gap-3 border-b border-slate-200 pb-2">
          <button
            onClick={() => setActiveTab('transactions')}
            className={`text-sm font-black pb-2 transition-all relative ${
              activeTab === 'transactions'
                ? 'text-kirana-700 after:absolute after:bottom-0 after:left-0 after:right-0 after:h-0.5 after:bg-kirana-600'
                : 'text-slate-500 hover:text-slate-800'
            }`}
          >
            {t.tab_transactions}
          </button>

          <button
            onClick={() => setActiveTab('ledger')}
            className={`text-sm font-black pb-2 transition-all relative ${
              activeTab === 'ledger'
                ? 'text-kirana-700 after:absolute after:bottom-0 after:left-0 after:right-0 after:h-0.5 after:bg-kirana-600'
                : 'text-slate-500 hover:text-slate-800'
            }`}
          >
            {t.tab_ledger}
          </button>
        </div>

        {/* View Content */}
        {activeTab === 'transactions' ? (
          <TransactionTable
            transactions={transactions}
            onUpdate={updateTransaction}
            onDelete={deleteTransaction}
            onAddManual={addTransaction}
            activeFilter={tableFilter}
            onFilterChange={setTableFilter}
            language={language}
            onViewReceipt={(rcp) => setViewOnlyReceipt(rcp)}
          />
        ) : (
          <CustomerLedger
            customerSummaries={customerSummaries}
            transactions={transactions}
            language={language}
            onViewReceipt={(rcp) => setViewOnlyReceipt(rcp)}
          />
        )}

      </main>

      {/* Confirmation Modal with Paid vs Udhaar Decision Buttons OR In-Place Settlement */}
      {((pendingDrafts && pendingDrafts.length > 0) || pendingDebtSettlement !== null) && (
        <ConfirmationModal
          pendingTransactions={pendingDrafts || []}
          explanation={pendingExplanation}
          debtSettlement={pendingDebtSettlement}
          language={language}
          onConfirm={handleConfirmSave}
          onCancel={() => {
            setPendingDrafts(null);
            setPendingDebtSettlement(null);
          }}
          onSpeak={handleSpeak}
          onOpenReceipt={(rcp) => setViewOnlyReceipt(rcp)}
        />
      )}

      {/* Digital Receipt Modal (Generated from Voice Command) */}
      {billReceipt && (
        <DigitalReceiptModal
          receipt={billReceipt}
          language={language}
          onClose={() => setBillReceipt(null)}
          onSaveToLedger={handleSaveReceiptToLedger}
        />
      )}

      {/* View-Only Digital Receipt Modal (Opened from Table or Ledger) */}
      {viewOnlyReceipt && (
        <DigitalReceiptModal
          receipt={viewOnlyReceipt}
          language={language}
          readOnly={true}
          onClose={() => setViewOnlyReceipt(null)}
        />
      )}

      {/* Footer */}
      <footer className="border-t border-slate-200 bg-white py-4 mt-12 text-center text-xs text-slate-500 no-print">
        <p className="font-semibold text-slate-700">
          BoliBook – Voice-First AI Bookkeeping for Indian Kirana Shopkeepers
        </p>
        <p className="text-[11px] text-slate-400 mt-0.5">
          Built for the "India Runs on Voice" Hackathon • Powered by Whisper Voice AI & Google Gemini
        </p>
      </footer>

    </div>
  );
};

export default App;
