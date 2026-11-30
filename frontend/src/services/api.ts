import type { 
  AssistantProcessResponse, 
  TransactionRecord, 
  DashboardMetrics, 
  CustomerSummary 
} from '../types';

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

export async function checkBackendHealth() {
  try {
    const res = await fetch(`${API_BASE_URL}/health`);
    if (!res.ok) return { healthy: false };
    return await res.json();
  } catch (err) {
    return { healthy: false, error: String(err) };
  }
}

export async function transcribeAudio(
  audioBlob: Blob, 
  demoMode: boolean = false
): Promise<{ success: boolean; transcript: string; error?: string; is_demo?: boolean }> {
  const formData = new FormData();
  formData.append('file', audioBlob, 'voice_recording.webm');
  formData.append('language', 'hi-IN');
  formData.append('demo_mode', String(demoMode));

  try {
    const res = await fetch(`${API_BASE_URL}/api/voice/transcribe`, {
      method: 'POST',
      body: formData,
    });
    const data = await res.json();
    if (!res.ok || !data.success) {
      return {
        success: false,
        transcript: '',
        error: data.error || data.detail || 'Audio transcription me samasya aayi.'
      };
    }
    return data;
  } catch (err: any) {
    return {
      success: false,
      transcript: '',
      error: 'Backend se connect nahi ho paya. Kripya check karein ki server chal raha hai.'
    };
  }
}

export async function processAssistantCommand(
  text: string,
  conversationContext: any = {},
  existingTransactions: TransactionRecord[] = [],
  demoMode: boolean = false
): Promise<AssistantProcessResponse> {
  const payload = {
    text,
    conversation_context: conversationContext,
    existing_transactions: existingTransactions,
    demo_mode: demoMode
  };

  const res = await fetch(`${API_BASE_URL}/api/assistant/process`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload),
  });

  if (!res.ok) {
    const errData = await res.json().catch(() => ({}));
    throw new Error(errData.detail || 'AI Assistant processing failed.');
  }

  return await res.json();
}

export async function calculateLedgerAPI(
  transactions: TransactionRecord[],
  customerQuery?: string
): Promise<{
  metrics: DashboardMetrics;
  customer_summaries: Record<string, CustomerSummary>;
  today_sales: number;
  total_outstanding_udhaar: number;
  queried_customer?: CustomerSummary;
}> {
  const res = await fetch(`${API_BASE_URL}/api/transactions/calculate`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      transactions,
      customer_query: customerQuery
    }),
  });

  if (!res.ok) {
    throw new Error('Ledger calculation failed.');
  }

  return await res.json();
}

export async function playTTSVoice(text: string): Promise<HTMLAudioElement | null> {
  if (!text || !text.trim()) return null;
  try {
    const res = await fetch(`${API_BASE_URL}/api/tts/speak`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ text, voice: 'hi-IN-SwaraNeural' }),
    });
    if (!res.ok) {
      // Fallback to browser SpeechSynthesis if backend TTS fails
      if ('speechSynthesis' in window) {
        const utterance = new SpeechSynthesisUtterance(text);
        utterance.lang = 'hi-IN';
        window.speechSynthesis.speak(utterance);
      }
      return null;
    }
    const blob = await res.blob();
    const audioUrl = URL.createObjectURL(blob);
    const audio = new Audio(audioUrl);
    await audio.play();
    return audio;
  } catch (err) {
    console.warn('Backend TTS failed, using browser speech synthesis fallback', err);
    if ('speechSynthesis' in window) {
      const utterance = new SpeechSynthesisUtterance(text);
      utterance.lang = 'hi-IN';
      window.speechSynthesis.speak(utterance);
    }
    return null;
  }
}
