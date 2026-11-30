<div align="center">

# 🎙️ BoliBook — बोली-बुक

### **Voice-First AI Bookkeeping for Bharat's 13M Kirana Stores**

*बोलो, और बही-खाता खुद भर जाएगा।*
*(Speak, and the ledger fills itself.)*

<br/>

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python](https://img.shields.io/badge/Python-3.11+-3776AB?logo=python&logoColor=white)](https://python.org)
[![React](https://img.shields.io/badge/React-18-61DAFB?logo=react&logoColor=black)](https://react.dev)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.100+-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)
[![Gemini AI](https://img.shields.io/badge/Gemini-AI-4285F4?logo=google&logoColor=white)](https://ai.google.dev)
[![Hackathon](https://img.shields.io/badge/Scaler_×_Wispr_Flow-India_Runs_on_Voice-orange)](https://scaler.com)

<br/>

> **Built for the Scaler × Wispr Flow — "India Runs on Voice" Hackathon**

</div>

---

## 📖 Table of Contents

- [The Problem](#-the-problem)
- [The Solution](#-the-solution)
- [Demo](#-demo)
- [Features](#-features)
- [How It Works](#-how-it-works)
- [Tech Stack](#-tech-stack)
- [Getting Started](#-getting-started)
- [Voice Commands](#-voice-commands-examples)
- [Project Structure](#-project-structure)
- [Hackathon](#-hackathon)
- [License](#-license)

---

## 🛒 The Problem

India has **13 million kirana (corner grocery) stores** generating over ₹40 lakh crore in annual sales.

Every day, shopkeepers manually write hundreds of credit entries in paper **bahi-khata** (ledgers):
- Who owes how much udhaar (credit)?
- What was sold today?
- How much cash came in?

**The painful reality:**
- 📝 Paper is slow, error-prone, and gets lost
- 📱 Typing apps are too complex for shop rush hour
- 🌐 English-only apps don't work for most shopkeepers
- 🧮 Manual math causes daily ₹100–₹500 losses per shop

> **During rush hour, a shopkeeper serves 5 customers in 2 minutes. Typing is impossible.**

---

## 💡 The Solution

**BoliBook** lets a kirana shopkeeper speak naturally in **Hindi or Hinglish** and the AI:
1. 🎙️ **Transcribes** the voice command instantly
2. 🧠 **Understands** the intent, items, amounts, customer name
3. ✅ **Shows a confirmation** with exact math breakdown
4. 📒 **Records** it in the digital ledger — in under 2 seconds

### Just say:
> *"Ramesh ne 500 rupaye ka rashan liya, 250 nagad diye aur 250 udhaar"*

**BoliBook records:**
| Field | Value |
|---|---|
| Customer | Ramesh |
| Total Sale | ₹500 |
| Cash Collected | ₹250 |
| Udhaar (Credit) | ₹250 |
| Math Error | ₹0 — always exact |

---

## 🎬 Demo

> **Watch the full 2-minute product demo** showing all voice features in action.

| Timestamp | Feature |
|---|---|
| `00:55` | 🎙️ Mic activated — speaking Ramesh's split payment |
| `01:00` | ⚡ AI processes — ConfirmationModal appears with ₹500/₹250/₹250 breakdown |
| `01:13` | ✅ Shopkeeper confirms — confetti! Entry saved |
| `01:21` | 🛒 Multi-item bill — "2 kg cheeni + 1 liter tel" |
| `01:27` | 🧮 Auto-calculates Sugar ₹90 + Oil ₹140 = **₹230** |
| `01:44` | 👥 "Ramesh ka hisaab" → AI asks *which* Ramesh? |
| `01:54` | ✅ Shopkeeper selects → balance shown instantly |
| `01:59` | 🧾 Digital thermal receipt generated |

---

## ✨ Features

### 🎙️ Voice-First Experience
- Real-time **pulsing mic animation** with dancing audio wave bars
- Live **speech-to-text** streaming as you speak
- Processes command the moment you stop speaking

### 🧠 AI Command Understanding
- Powered by **Google Gemini** (`gemini-2.0-flash-lite`)
- Understands **Hindi, Hinglish, English** mix naturally
- Extracts: customer name, items, quantities, prices, payment split

### ⚡ Instant Math — Always Exact
- Split payments: `₹500 total → ₹250 cash + ₹250 udhaar`
- Multi-item bills: `2kg sugar × ₹45 + 1L oil × ₹140 = ₹230`
- Running udhaar balance per customer updated live

### 📋 Confirmation Before Saving
- Beautiful **ConfirmationModal** shows full breakdown
- Shopkeeper reviews and taps **"उधार में जोड़ें"** or **"नकद मिला"**
- Edit amounts inline if needed

### 👥 Smart Customer Disambiguation
- Two customers named "Ramesh"? AI asks: *"Ramesh Kumar या Ramesh Sahu?"*
- Context-aware follow-ups in conversation

### 🧾 Digital Thermal Receipts
- Generates printable thermal-style receipts
- WhatsApp share button for instant customer delivery

### 📊 Live Dashboard
- **Today's Sales**, **Total Udhaar**, **Payments Received** — always up to date
- Full transaction table with filter, edit, delete
- Customer ledger view — per-customer udhaar summary

### 🌐 Bilingual UI
- Full **Hindi + English** toggle
- All labels, messages, buttons in both languages

---

## ⚙️ How It Works

```
Shopkeeper speaks
        ↓
🎙️  Whisper AI transcribes audio → text
        ↓
🧠  Gemini AI parses intent + extracts fields
        ↓
⚡  Backend validates & calculates exact amounts
        ↓
📋  Frontend shows ConfirmationModal (review)
        ↓
✅  Shopkeeper confirms → Ledger updated instantly
        ↓
🧾  Optional: Digital receipt generated
```

---

## 🏗️ Tech Stack

### Frontend
| Technology | Purpose |
|---|---|
| React 18 + TypeScript | UI framework |
| Vite | Build tool & dev server |
| Tailwind CSS | Styling — mobile-first |
| canvas-confetti | Celebration on save |
| Lucide React | Icons |

### Backend
| Technology | Purpose |
|---|---|
| FastAPI (Python) | Async REST API |
| Google Gemini AI | NLP command parsing |
| OpenAI Whisper | Voice-to-text transcription |
| Edge TTS | Hindi text-to-speech |
| Pydantic v2 | Data validation & schemas |

---

## 🚀 Getting Started

### Prerequisites
- Python 3.11+
- Node.js 18+
- Google Gemini API key — [get one free here](https://aistudio.google.com/app/apikey)

### 1. Clone the repo
```bash
git clone https://github.com/Anant7252/Bolibook.git
cd Bolibook
```

### 2. Backend Setup
```bash
cd backend

# Create virtual environment
python -m venv .venv

# Activate it
.venv\Scripts\activate        # Windows
source .venv/bin/activate    # Mac / Linux

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Open .env and add your GEMINI_API_KEY

# Start the backend
uvicorn app.main:app --port 8000 --reload
```

### 3. Frontend Setup
```bash
cd frontend
npm install
npm run dev
```

### 4. Open the app
Visit **[http://localhost:5173](http://localhost:5173)** 🎉

> **Tip:** Click **"Demo Data Load"** to pre-load sample customers and transactions for testing.

---

## 🗣️ Voice Commands (Examples)

| Speak (Hindi/Hinglish) | What BoliBook records |
|---|---|
| *"Ramesh ne 500 rupaye ka rashan liya, 250 nagad diye aur 250 udhaar"* | ₹500 sale, ₹250 cash, ₹250 udhaar for Ramesh |
| *"2 kilo cheeni 45 rupaye kilo aur 1 liter tel 140 rupaye nagad sale likho"* | Sugar ₹90 + Oil ₹140 = ₹230 cash sale |
| *"Ramesh ka hisaab dikhao"* | Shows Ramesh's total udhaar balance |
| *"Aarti ne 200 rupaye jama kiye"* | Records ₹200 payment received from Aarti |
| *"Suresh ko 1000 rupaye ka udhaar de diya"* | Records ₹1000 credit for Suresh |
| *"Aaj ki total sale kitni hai?"* | Shows today's total sales dashboard |

---

## 📂 Project Structure

```
Bolibook/
├── 📁 frontend/
│   ├── src/
│   │   ├── App.tsx                    # Main app + voice command orchestration
│   │   ├── components/
│   │   │   ├── VoiceSection.tsx       # Mic button + live wave animation
│   │   │   ├── ConfirmationModal.tsx  # Review & confirm before saving
│   │   │   ├── ClarificationCard.tsx  # Customer disambiguation UI
│   │   │   ├── TransactionTable.tsx   # Full ledger table
│   │   │   ├── CustomerLedger.tsx     # Per-customer balance view
│   │   │   ├── DigitalReceiptModal.tsx # Thermal receipt
│   │   │   ├── SummaryCards.tsx       # Dashboard metric cards
│   │   │   └── Header.tsx
│   │   ├── services/api.ts            # Backend API calls
│   │   ├── hooks/
│   │   │   ├── useAudioRecorder.ts    # Mic recording hook
│   │   │   └── useLedgerStorage.ts    # Local state + demo data
│   │   └── utils/
│   │       ├── translations.ts        # Hindi + English strings
│   │       ├── formatters.ts          # INR formatting
│   │       └── audioChime.ts          # Success sound effects
│   └── package.json
│
├── 📁 backend/
│   ├── app/
│   │   ├── main.py                    # FastAPI app entrypoint
│   │   ├── routers/
│   │   │   ├── assistant.py           # /api/assistant/process
│   │   │   ├── voice.py               # /api/voice/transcribe
│   │   │   └── tts.py                 # /api/tts/speak
│   │   ├── services/
│   │   │   ├── gemini_service.py      # Gemini AI NLP engine
│   │   │   └── demo_fallback.py       # Rule-based fallback engine
│   │   └── schemas/assistant.py       # Pydantic request/response models
│   ├── requirements.txt
│   └── .env.example
│
├── BoliBook_Pitch_Deck.pdf            # Hackathon pitch deck
├── README.md
├── LICENSE
└── .gitignore
```

---

## 🏆 Hackathon

**Event:** Scaler × Wispr Flow — "India Runs on Voice"

**Track:** Voice-First Application for Real India

| Judging Criteria | How BoliBook Delivers |
|---|---|
| ✅ Real-world impact | 13M kirana stores, daily udhaar problem |
| ✅ Voice-first UX | Zero typing required — full flow by voice |
| ✅ AI-powered NLP | Gemini understands Hindi/Hinglish naturally |
| ✅ Working product | Live demo with real transactions, not a prototype |

---

## 🤝 Contributing

Pull requests are welcome! For major changes, please open an issue first.

```bash
# Fork → Clone → Create branch
git checkout -b feature/your-feature

# Make changes, then
git commit -m "Add: your feature description"
git push origin feature/your-feature
# Open a Pull Request
```

---

## 📄 License

This project is licensed under the **MIT License** — see the [LICENSE](LICENSE) file for details.

---

<div align="center">

**Made with ❤️ for India's kirana shopkeepers**

*"India's 13M kirana stores run on trust, voice, and community.*
*BoliBook brings AI to that conversation — in their language."*

⭐ **Star this repo if you believe in voice-first India!** ⭐

</div>
