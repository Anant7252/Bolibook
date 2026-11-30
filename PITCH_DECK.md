# BoliBook (बोली-बुक) – Pitch Deck Content

> **Note for Judges**: This deck covers the 4 required evaluation areas with detailed text, unit economics, risk analysis, and our go-to-market plan.

---

## Slide 1: Title & Vision
- **Product Name**: BoliBook (बोली-बुक)
- **Tagline**: "बोलिए और हिसाब लिखिए" — Voice-First AI Bookkeeping for Bharat's 13 Million Kirana Stores.
- **Hackathon Track**: Small Business (MSMEs) & Voice-First Access (Scaler × Wispr Flow).
- **One-Line Elevator Pitch**: BoliBook replaces slow, manual paper bahi-khatas and complicated accounting apps with a zero-friction voice assistant that understands natural Hindi and Hinglish.

---

## Slide 2: Problem & Solution
### The Problem:
- **India runs on 13+ million micro-retailers (Kirana stores)** who power over 85% of India's grocery retail.
- **The Bookkeeping Dilemma**:
  - Paper diaries (*bahi-khatas*) lead to lost entries, forgotten customer credit (*udhaar*), and delayed collections ($12,000–$25,000 in uncollected credit per store).
  - Existing digital ledger apps (Khatabook, OkCredit) require **typing**, navigating nested menus, and literacy in UI conventions.
  - During morning and evening peak rush hours, shopkeepers cannot stop to type names, item rates, and numbers into an app while handling cash and handing over packages.

### Our Solution:
- **BoliBook**: A voice-first bookkeeping assistant that allows shopkeepers to simply press one button and speak naturally:
  - *"Ramesh ne ₹500 ka udhaar liya, jisme se ₹250 de diye aur ₹250 udhaar hai."*
- **End-to-End Pipeline**: Speak ➔ Understand (Gemini/Whisper Voice) ➔ Extract Items & Math ➔ Confirm ➔ Ledger Updated.
- **Zero Tech Barrier**: No login, no keyboard, no English required. Works with local accents, Hindi numbers (*aadha kilo, paav kilo, darjan*), and Kirana slang.

---

## Slide 3: Who It Is For (Market Opportunity & Target Audience)
### Target Audience:
- Tier 2, Tier 3, and rural Indian micro-merchants: Kirana shops, local chemists, vegetable vendors (*sabzi mandi*), and pan shops.
- Users who are comfortable with WhatsApp voice notes but find traditional SaaS software intimidating or cumbersome.

### Market Size (TAM / SAM / SOM):
1. **Total Addressable Market (TAM)**:
   - **13+ Million Kirana Stores** across India generating **$600+ Billion** in annual retail grocery sales.
2. **Serviceable Addressable Market (SAM)**:
   - **6.5 Million** smartphone-connected Kirana shopkeepers in Tier 1–3 cities who actively extend customer credit (*udhaar*).
3. **Serviceable Obtainable Market (SOM)**:
   - **250,000 Kiranas** across Hindi-speaking belt states (UP, Bihar, MP, Rajasthan, Haryana, Maharashtra) in Year 1–2.

---

## Slide 4: Unique Differentiators (Why BoliBook Wins)
1. **Customer Disambiguation**:
   - Real-world shops have multiple customers named "Ramesh" or "Aarti". BoliBook actively checks the ledger and politely asks: *"Aapke paas Ramesh Kumar aur Ramesh Sahu hain. Kiska hisaab dekhna hai?"*
2. **Single-Row Split/Partial Payments**:
   - Handles partial cash + credit in one spoken breath without cluttering the ledger with redundant rows.
3. **Multi-Item Grocery Catalog & Thermal Receipts**:
   - Recognizes 10+ grocery items in one sentence (sugar, oil, atta, spices) and creates a printable, WhatsApp-shareable digital receipt.
4. **Deterministic Calculation Guardrail**:
   - LLMs parse intent and extract entities; exact arithmetic is computed via Python `Decimal` math. Zero AI calculation hallucinations.
5. **Noisy Counter Voice Etiquette**:
   - BoliBook only speaks out loud when it needs clarification or disambiguation, keeping the counter quiet during routine entries.

---

## Slide 5: Dependencies & Technology Stack
### Core Dependencies:
- **Speech-to-Text (STT)**: Whisper Voice AI & Browser-Native Real-Time Speech Recognition.
- **Natural Language Understanding (NLU)**: Google Gemini 2.5 Flash with structured schema constraints.
- **Application Backend**: Python 3.11+, FastAPI, Pydantic v2.
- **Frontend & Persistence**: React 19, TypeScript, Tailwind CSS, LocalStorage (zero database maintenance for shopkeepers).
- **Containerization**: Docker Compose (multi-stage builds, single-command run).

---

## Slide 6: Contingency Plan (What If APIs Get Costly or Stop Working?)
### 1. Cost & Unit Economics:
- **Current Cost per Voice Transaction**:
  - Voice STT: ₹0.00 (On-device browser-native Web Speech API / Whisper).
  - Gemini Flash: ~₹0.02 per structured JSON extraction.
  - **Total Cost per Entry: ~₹0.02 (less than 2 paise)**.
  - At 30 voice entries per day, the monthly AI inference cost per store is **~₹18/month**.

### 2. If APIs Get Costly:
- **Tiered Fallback Architecture**:
  - Shift short commands (e.g. "Ramesh 500 udhaar") to our **Offline Rule-Based Regex Engine** (zero API cost).
  - Use on-device Whisper Tiny / Web Speech API in the browser to eliminate cloud STT costs entirely.
  - Batch daily summaries instead of querying LLMs on every card click.

### 3. If APIs Go Down or Network Drops:
- **Zero-Crash Offline Engine**: BoliBook has a fully integrated deterministic Kirana rule engine that immediately takes over when cloud APIs timeout or fail.
- **Local First Storage**: Transactions are stored in browser localStorage and synced locally, ensuring the ledger opens and functions even during zero-internet power cuts.

---

## Slide 7: Launch Plan & Go-To-Market (GTM) Strategy
### Phase 1: Hyper-Local Pilot (Months 1–3)
- **Target**: 500 Kirana stores in 3 wholesale markets (e.g., Sadar Bazar / Khari Baoli, Delhi & Mandi areas in Kanpur/Jaipur).
- **Merchant Acquisition**:
  - Partner with local FMCG distributors and delivery agents who already visit these 500 shops weekly.
  - Offer a free laminated QR standee with BoliBook counter web-app shortcut.

### Phase 2: Community & WhatsApp Virality (Months 4–6)
- **WhatsApp Receipts as Organic Growth**: Every time a shopkeeper shares a voice-generated bill with a customer on WhatsApp, the bottom of the receipt features a *"Powered by BoliBook"* badge.
- Customer trust increases, and neighboring shopkeepers inquire about the app.

### Phase 3: Monetization & Sustainable Growth (Months 7–12)
- **Free Core Tier**: Unlimited voice entries, daily sales, and ledger records are 100% free forever.
- **Premium B2B Features (₹199/month)**:
  - Automated WhatsApp payment reminder audio notes to customers.
  - Supplier order voice automation (*"Wholesaler ko 10 bori chawal ka order WhatsApp kar do"*).
  - Low-stock audio alerts.
