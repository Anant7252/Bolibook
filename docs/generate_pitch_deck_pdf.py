import os
import base64
from playwright.sync_api import sync_playwright

def img_to_base64(path):
    if os.path.exists(path):
        with open(path, "rb") as f:
            return f"data:image/png;base64,{base64.b64encode(f.read()).decode('utf-8')}"
    return ""

img_dashboard = img_to_base64("d:/bolibook/docs/screenshots/dashboard_english.png")
img_voice_res = img_to_base64("d:/bolibook/docs/screenshots/voice_transaction_result.png")
img_receipt   = img_to_base64("d:/bolibook/docs/screenshots/thermal_receipt.png")
img_ledger    = img_to_base64("d:/bolibook/docs/screenshots/ledger_table.png")

html_content = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>BoliBook - Pitch Deck</title>
<style>
  @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&family=JetBrains+Mono:wght@500;700&display=swap');

  @page {{
    size: 297mm 210mm; /* A4 Landscape */
    margin: 0;
  }}

  * {{
    box-sizing: border-box;
    margin: 0;
    padding: 0;
  }}

  body {{
    font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
    background-color: #0f172a;
    color: #f8fafc;
    -webkit-print-color-adjust: exact;
    print-color-adjust: exact;
  }}

  .slide {{
    width: 297mm;
    height: 210mm;
    page-break-after: always;
    position: relative;
    padding: 22mm 24mm 18mm 24mm;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    background: linear-gradient(135deg, #0b1120 0%, #0f172a 100%);
    overflow: hidden;
  }}

  /* Top Accent Bar */
  .slide::before {{
    content: '';
    position: absolute;
    top: 0;
    left: 0;
    right: 0;
    height: 6px;
    background: linear-gradient(90deg, #10b981 0%, #3b82f6 50%, #f59e0b 100%);
  }}

  /* Slide Header */
  .slide-header {{
    display: flex;
    justify-content: space-between;
    align-items: flex-start;
    margin-bottom: 12px;
  }}

  .tagline-badge {{
    display: inline-block;
    padding: 4px 12px;
    border-radius: 9999px;
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 0.05em;
    text-transform: uppercase;
    background: rgba(16, 185, 129, 0.15);
    color: #34d399;
    border: 1px solid rgba(16, 185, 129, 0.3);
    margin-bottom: 6px;
  }}

  .slide-title {{
    font-size: 26px;
    font-weight: 800;
    color: #ffffff;
    line-height: 1.2;
    letter-spacing: -0.02em;
  }}

  .slide-subtitle {{
    font-size: 13.5px;
    color: #94a3b8;
    margin-top: 4px;
    font-weight: 500;
  }}

  .slide-number {{
    font-family: 'JetBrains Mono', monospace;
    font-size: 12px;
    color: #64748b;
    font-weight: 700;
    background: rgba(255, 255, 255, 0.05);
    padding: 4px 10px;
    border-radius: 6px;
    border: 1px solid rgba(255, 255, 255, 0.08);
  }}

  /* Content area */
  .slide-content {{
    flex: 1;
    display: flex;
    flex-direction: column;
    justify-content: center;
    gap: 14px;
  }}

  /* Grid Layouts */
  .grid-2 {{
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 16px;
  }}

  .grid-3 {{
    display: grid;
    grid-template-columns: 1fr 1fr 1fr;
    gap: 14px;
  }}

  .grid-4 {{
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 14px;
  }}

  /* Cards */
  .card {{
    background: rgba(30, 41, 59, 0.7);
    border: 1px solid rgba(255, 255, 255, 0.08);
    border-radius: 12px;
    padding: 15px;
    position: relative;
  }}

  .card-highlight {{
    background: rgba(16, 185, 129, 0.08);
    border-color: rgba(16, 185, 129, 0.3);
  }}

  .card-blue {{
    background: rgba(59, 130, 246, 0.08);
    border-color: rgba(59, 130, 246, 0.3);
  }}

  .card-amber {{
    background: rgba(245, 158, 11, 0.08);
    border-color: rgba(245, 158, 11, 0.3);
  }}

  .card-title {{
    font-size: 14.5px;
    font-weight: 700;
    color: #ffffff;
    margin-bottom: 8px;
    display: flex;
    align-items: center;
    gap: 8px;
  }}

  .card-text {{
    font-size: 11.8px;
    color: #cbd5e1;
    line-height: 1.5;
  }}

  .card-text p {{
    margin-bottom: 6px;
  }}

  .card-text p:last-child {{
    margin-bottom: 0;
  }}

  ul.card-list {{
    list-style: none;
    padding: 0;
  }}

  ul.card-list li {{
    font-size: 11.5px;
    color: #cbd5e1;
    line-height: 1.45;
    position: relative;
    padding-left: 16px;
    margin-bottom: 6px;
  }}

  ul.card-list li::before {{
    content: "•";
    color: #10b981;
    font-weight: bold;
    font-size: 16px;
    position: absolute;
    left: 2px;
    top: -2px;
  }}

  ul.card-list.danger li::before {{
    color: #f43f5e;
  }}

  ul.card-list.blue li::before {{
    color: #3b82f6;
  }}

  /* Stat Box */
  .stat-box {{
    background: rgba(255, 255, 255, 0.04);
    border: 1px solid rgba(255, 255, 255, 0.08);
    border-radius: 10px;
    padding: 12px 14px;
    text-align: center;
  }}

  .stat-value {{
    font-family: 'JetBrains Mono', monospace;
    font-size: 23px;
    font-weight: 800;
    color: #10b981;
    line-height: 1.1;
  }}

  .stat-label {{
    font-size: 11px;
    color: #94a3b8;
    margin-top: 4px;
    font-weight: 600;
  }}

  /* Slide Footer */
  .slide-footer {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    border-top: 1px solid rgba(255, 255, 255, 0.08);
    padding-top: 10px;
    margin-top: 10px;
    font-size: 11px;
    color: #64748b;
  }}

  .footer-badge {{
    color: #10b981;
    font-weight: 600;
  }}

  /* Cover Slide Styling - Refined for zero overlap */
  .cover-container {{
    display: flex;
    flex-direction: column;
    justify-content: center;
    align-items: flex-start;
    height: 100%;
    padding: 10px 0;
    gap: 18px;
  }}

  .cover-track-badge {{
    display: inline-flex;
    align-items: center;
    gap: 8px;
    background: rgba(59, 130, 246, 0.15);
    border: 1px solid rgba(59, 130, 246, 0.35);
    padding: 6px 14px;
    border-radius: 9999px;
    color: #60a5fa;
    font-size: 12.5px;
    font-weight: 700;
    letter-spacing: 0.02em;
  }}

  .cover-title-group {{
    display: flex;
    flex-direction: column;
    gap: 8px;
  }}

  .cover-main-title {{
    font-size: 46px;
    font-weight: 800;
    color: #ffffff;
    letter-spacing: -0.03em;
    line-height: 1.1;
  }}

  .cover-main-title span {{
    color: #10b981;
  }}

  .cover-sub-title {{
    font-size: 24px;
    font-weight: 700;
    line-height: 1.25;
    background: linear-gradient(90deg, #38bdf8 0%, #818cf8 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
  }}

  .cover-tagline {{
    font-size: 15.5px;
    color: #cbd5e1;
    font-weight: 400;
    max-width: 840px;
    line-height: 1.5;
  }}

  /* Images */
  .screenshot-frame {{
    border-radius: 8px;
    overflow: hidden;
    border: 1px solid rgba(255, 255, 255, 0.15);
    box-shadow: 0 10px 25px -5px rgba(0, 0, 0, 0.5);
    background: #000;
  }}

  .screenshot-frame img {{
    width: 100%;
    height: auto;
    display: block;
  }}

  .screenshot-caption {{
    font-size: 11px;
    color: #94a3b8;
    text-align: center;
    margin-top: 6px;
    font-weight: 500;
  }}

  /* Comparison Table */
  table.comp-table {{
    width: 100%;
    border-collapse: collapse;
    font-size: 11.5px;
  }}

  table.comp-table th {{
    background: rgba(255, 255, 255, 0.05);
    padding: 8px 10px;
    text-align: left;
    color: #94a3b8;
    font-weight: 700;
    border-bottom: 1px solid rgba(255, 255, 255, 0.1);
  }}

  table.comp-table td {{
    padding: 8px 10px;
    border-bottom: 1px solid rgba(255, 255, 255, 0.06);
    color: #cbd5e1;
  }}

  table.comp-table tr.highlight {{
    background: rgba(16, 185, 129, 0.1);
  }}

  table.comp-table tr.highlight td {{
    color: #ffffff;
    font-weight: 600;
  }}

  .check-green {{
    color: #10b981;
    font-weight: bold;
  }}

  .cross-red {{
    color: #f43f5e;
    font-weight: bold;
  }}

</style>
</head>
<body>

  <!-- SLIDE 1: COVER (Clean, 100% English, Zero Overlap) -->
  <div class="slide">
    <div class="cover-container">
      <div class="cover-track-badge">
        <span>🏆 Scaler × Wispr Flow Hackathon | Track: MSME & Voice-First Access</span>
      </div>

      <div class="cover-title-group">
        <h1 class="cover-main-title">BoliBook <span>AI</span></h1>
        <div class="cover-sub-title">Voice-First Bookkeeping for Bharat's 13 Million Retail Stores</div>
      </div>

      <p class="cover-tagline">
        A zero-friction, voice-first intelligent ledger assistant that replaces slow paper diaries and complicated keyboards. Shopkeepers simply speak to record credit, cash sales, and split payments in natural conversational language.
      </p>

      <div class="grid-4" style="width: 100%; margin-top: 6px;">
        <div class="stat-box">
          <div class="stat-value">13M+</div>
          <div class="stat-label">Retail Grocery Stores (India)</div>
        </div>
        <div class="stat-box">
          <div class="stat-value">&lt; 3 Sec</div>
          <div class="stat-label">Spoken Entry to Ledger</div>
        </div>
        <div class="stat-box">
          <div class="stat-value">₹0.02</div>
          <div class="stat-label">Inference Cost / Transaction</div>
        </div>
        <div class="stat-box">
          <div class="stat-value">100%</div>
          <div class="stat-label">Zero Secret Keys Needed to Run</div>
        </div>
      </div>
    </div>

    <div class="slide-footer">
      <div><strong>Product Pitch Deck</strong> — BoliBook (Voice AI Bookkeeping)</div>
      <div class="footer-badge">Built for Scaler & Wispr Flow "India Runs on Voice" Hackathon</div>
      <div class="slide-number">01 / 08</div>
    </div>
  </div>

  <!-- SLIDE 2: PROBLEM & SOLUTION -->
  <div class="slide">
    <div class="slide-header">
      <div>
        <div class="tagline-badge">Evaluation Pillar 1: Problem & Solution</div>
        <div class="slide-title">The Kirana Bookkeeping Crisis & The Voice Solution</div>
        <div class="slide-subtitle">Why traditional paper and mobile keyboards fail 13 million micro-merchants</div>
      </div>
      <div class="slide-number">02 / 08</div>
    </div>

    <div class="slide-content">
      <div class="grid-2">
        <!-- The Problem -->
        <div class="card" style="border-color: rgba(244, 63, 94, 0.3);">
          <div class="card-title" style="color: #fb7185;">
            <span>⚠️ The Problem (Kirana Friction)</span>
          </div>
          <div class="card-text">
            <p><strong>Paper Ledgers Cause Lost Revenue:</strong> Over 85% of India's grocery retail flows through 13 million micro-merchants. Shopkeepers lose ₹10,000 to ₹25,000 annually due to forgotten customer credit, damaged ledger pages, and mental calculation errors.</p>
            <p><strong>Typing is Impossible During Rush Hours:</strong> Existing apps (Khatabook, OkCredit) force shopkeepers to type customer names, item rates, and quantities on small phone touchscreens while simultaneously weighing items, bagging groceries, and exchanging cash.</p>
            <p><strong>The Tech & UI Literacy Barrier:</strong> Nested menus, English-centric form designs, and dropdowns intimidate Tier-2 and Tier-3 merchants who are comfortable sending voice notes on WhatsApp but avoid complex software.</p>
          </div>
          <ul class="card-list danger" style="margin-top: 8px;">
            <li>High churn and abandonment on mobile keyboard accounting apps.</li>
            <li>Lack of customer name disambiguation leads to credit misattributions.</li>
          </ul>
        </div>

        <!-- The Solution -->
        <div class="card card-highlight">
          <div class="card-title" style="color: #34d399;">
            <span>💡 The BoliBook Solution</span>
          </div>
          <div class="card-text">
            <p><strong>Just Press & Speak:</strong> BoliBook replaces keyboards with a single intuitive microphone action. Shopkeepers speak naturally as they talk to customers, with zero syntax memorization.</p>
            <p><strong>Single-Breath Split Payments:</strong> Automatically handles partial cash payments alongside customer credit in one sentence: <em>"Ramesh took ₹500 groceries, paid ₹250 cash and ₹250 on credit."</em> The ledger updates in one clean row.</p>
            <p><strong>Intelligent Customer Disambiguation:</strong> When duplicate customer names exist, BoliBook verbally clarifies: <em>"You have Ramesh Kumar and Ramesh Sahu. Whose ledger should I update?"</em></p>
          </div>
          <ul class="card-list" style="margin-top: 8px;">
            <li><strong>Zero Learning Curve:</strong> As simple as recording a WhatsApp voice note.</li>
            <li><strong>Deterministic Math Engine:</strong> AI extracts entities; Python Decimal executes math (zero calculation hallucinations).</li>
          </ul>
        </div>
      </div>

      <!-- Quick Flow Highlight -->
      <div class="card card-blue" style="padding: 10px 16px;">
        <div style="display: flex; justify-content: space-between; align-items: center; font-size: 12px; font-weight: 600;">
          <span style="color: #60a5fa;">1. Spoken Audio Command</span>
          <span style="color: #94a3b8;">➔</span>
          <span style="color: #38bdf8;">2. Whisper/Browser STT & Gemini Flash NLU</span>
          <span style="color: #94a3b8;">➔</span>
          <span style="color: #34d399;">3. Deterministic Python Decimal Engine</span>
          <span style="color: #94a3b8;">➔</span>
          <span style="color: #a78bfa;">4. Instant WhatsApp Receipt & Ledger Update</span>
        </div>
      </div>
    </div>

    <div class="slide-footer">
      <div>Problem & Solution Analysis</div>
      <div class="footer-badge">Zero Friction • Voice-First • Indian Retail Focused</div>
      <div class="slide-number">02 / 08</div>
    </div>
  </div>

  <!-- SLIDE 3: WHO IT IS FOR & MARKET SIZE -->
  <div class="slide">
    <div class="slide-header">
      <div>
        <div class="tagline-badge">Evaluation Pillar 2: Target Audience & TAM</div>
        <div class="slide-title">Who It Is For & Market Opportunity</div>
        <div class="slide-subtitle">Serving India's massive unorganized retail economy with voice-native technology</div>
      </div>
      <div class="slide-number">03 / 08</div>
    </div>

    <div class="slide-content">
      <div class="grid-3">
        <!-- Target Persona -->
        <div class="card">
          <div class="card-title">👤 The Primary User</div>
          <div class="card-text">
            <p><strong>Kirana & General Stores:</strong> Neighborhood grocers extending informal short-term credit to 50–200 regular local families.</p>
            <p><strong>Vegetable Vendors & Wholesale Mandis:</strong> Fast-paced traders handling dozens of small cash/credit transactions per hour with busy hands.</p>
            <p><strong>Retail Kiosks & Tea Stalls:</strong> High-frequency micro-purchases (₹5 to ₹50) where opening an app and typing is impractical.</p>
            <p><strong>User Characteristics:</strong> Comfortable with YouTube and WhatsApp voice notes, but avoids complex forms or English software interfaces.</p>
          </div>
        </div>

        <!-- TAM SAM SOM -->
        <div class="card card-highlight">
          <div class="card-title" style="color: #34d399;">📊 Market Size (India)</div>
          <div style="display: flex; flex-direction: column; gap: 10px;">
            <div style="background: rgba(255,255,255,0.04); padding: 8px 12px; border-radius: 8px; border-left: 3px solid #10b981;">
              <div style="font-size: 11px; color: #94a3b8; font-weight: 700;">TAM (Total Addressable Market)</div>
              <div style="font-size: 16px; font-weight: 800; color: #fff;">13+ Million Stores</div>
              <div style="font-size: 11px; color: #cbd5e1;">$600B+ annual grocery retail market</div>
            </div>
            <div style="background: rgba(255,255,255,0.04); padding: 8px 12px; border-radius: 8px; border-left: 3px solid #3b82f6;">
              <div style="font-size: 11px; color: #94a3b8; font-weight: 700;">SAM (Serviceable Market)</div>
              <div style="font-size: 16px; font-weight: 800; color: #fff;">6.5 Million Stores</div>
              <div style="font-size: 11px; color: #cbd5e1;">Smartphone-connected stores extending active customer credit</div>
            </div>
            <div style="background: rgba(255,255,255,0.04); padding: 8px 12px; border-radius: 8px; border-left: 3px solid #f59e0b;">
              <div style="font-size: 11px; color: #94a3b8; font-weight: 700;">SOM (Year 1–2 Target)</div>
              <div style="font-size: 16px; font-weight: 800; color: #fff;">250,000 Stores</div>
              <div style="font-size: 11px; color: #cbd5e1;">Hindi heartland states (UP, Bihar, MP, Rajasthan, Maharashtra)</div>
            </div>
          </div>
        </div>

        <!-- Market Drivers -->
        <div class="card">
          <div class="card-title">🚀 Key Market Tailwinds</div>
          <div class="card-text">
            <p><strong>Smartphone & 5G Proliferation:</strong> 90%+ shopkeepers now keep an active 4G/5G Android smartphone on their retail counter.</p>
            <p><strong>Soundbox Audio Familiarity:</strong> UPI soundboxes (Paytm, PhonePe) have accustomed merchants to trust audio feedback on financial transactions.</p>
            <p><strong>Voice Adoption Growth:</strong> Voice searches and voice messages in India are growing at 2.7x the rate of text queries.</p>
          </div>
          <div class="stat-box" style="margin-top: 10px; padding: 8px;">
            <div class="stat-value" style="font-size: 18px; color: #38bdf8;">85% of Retail</div>
            <div class="stat-label">Remains unorganized and credit-driven</div>
          </div>
        </div>
      </div>
    </div>

    <div class="slide-footer">
      <div>Target Audience & Market Sizing</div>
      <div class="footer-badge">Massive Headroom • 13M Stores • High Credit Volume</div>
      <div class="slide-number">03 / 08</div>
    </div>
  </div>

  <!-- SLIDE 4: PRODUCT SHOWCASE & REAL SCREENSHOTS -->
  <div class="slide">
    <div class="slide-header">
      <div>
        <div class="tagline-badge">Working Prototype Showcase</div>
        <div class="slide-title">BoliBook Live Product Walkthrough</div>
        <div class="slide-subtitle">Tested, verified, and running on Docker & localhost:3000 / localhost:5173</div>
      </div>
      <div class="slide-number">04 / 08</div>
    </div>

    <div class="slide-content">
      <div class="grid-3">
        <!-- Screenshot 1 -->
        <div class="card" style="padding: 10px;">
          <div class="card-title" style="font-size: 13px;">1. Full Dashboard & Modern UI</div>
          <div class="screenshot-frame">
            <img src="{img_dashboard}" alt="Dashboard Screen">
          </div>
          <div class="screenshot-caption">Real-time daily sales, total credit, quick voice action chips, and customer directory</div>
        </div>

        <!-- Screenshot 2 -->
        <div class="card card-highlight" style="padding: 10px;">
          <div class="card-title" style="font-size: 13px; color: #34d399;">2. Voice Extraction & Split Payment</div>
          <div class="screenshot-frame">
            <img src="{img_voice_res}" alt="Voice Extraction Result">
          </div>
          <div class="screenshot-caption">Voice command parsed into items, ₹250 cash collected, ₹250 credit in 1 unified record</div>
        </div>

        <!-- Screenshot 3 -->
        <div class="card card-amber" style="padding: 10px;">
          <div class="card-title" style="font-size: 13px; color: #fbbf24;">3. Instant Thermal Digital Receipt</div>
          <div class="screenshot-frame">
            <img src="{img_receipt}" alt="Thermal Receipt">
          </div>
          <div class="screenshot-caption">Itemized thermal slip with printable layout and one-tap WhatsApp sharing</div>
        </div>
      </div>
    </div>

    <div class="slide-footer">
      <div>Live Prototype Screenshots</div>
      <div class="footer-badge">Docker Ready • Fully Tested (33/33 Pytest) • Instant Voice Response</div>
      <div class="slide-number">04 / 08</div>
    </div>
  </div>

  <!-- SLIDE 5: SYSTEM ARCHITECTURE & DEPENDENCIES -->
  <div class="slide">
    <div class="slide-header">
      <div>
        <div class="tagline-badge">Evaluation Pillar 3: Technology Dependencies</div>
        <div class="slide-title">System Architecture & Core Dependencies</div>
        <div class="slide-subtitle">Decoupled, resilient voice pipeline with deterministic mathematical guardrails</div>
      </div>
      <div class="slide-number">05 / 08</div>
    </div>

    <div class="slide-content">
      <div class="grid-2">
        <!-- Dependency Stack -->
        <div class="card">
          <div class="card-title">🛠️ Technology & Voice Stack</div>
          <div class="card-text">
            <p><strong>1. Speech-to-Text (STT) Layer:</strong></p>
            <ul class="card-list blue">
              <li><strong>Whisper Voice AI:</strong> High-precision transcription for conversational Indian English and regional accents.</li>
              <li><strong>Browser-Native Web Speech API:</strong> Zero-latency, zero-cost on-device recognition running directly in Chrome/Android browsers with zero cloud overhead.</li>
            </ul>
            <p style="margin-top: 8px;"><strong>2. Natural Language Understanding (NLU):</strong></p>
            <ul class="card-list">
              <li><strong>Google Gemini 2.5 Flash:</strong> Structured entity extraction engine using strict Pydantic schemas. Understands colloquial weights and measures (half kilo, quarter kilo, dozens).</li>
            </ul>
            <p style="margin-top: 8px;"><strong>3. Application Backend & Client:</strong></p>
            <ul class="card-list">
              <li><strong>FastAPI & Python 3.11+:</strong> Asynchronous endpoints, OpenAPI contracts, and typed validation.</li>
              <li><strong>React 19 & Tailwind CSS:</strong> High-contrast, responsive mobile-first dashboard.</li>
            </ul>
          </div>
        </div>

        <!-- Architectural Diagram & Guardrail -->
        <div class="card card-highlight">
          <div class="card-title" style="color: #34d399;">🛡️ Deterministic Guardrails (Zero AI Math Errors)</div>
          <div class="card-text">
            <p><strong>Core Architectural Rule:</strong> Generative AI is strictly used for linguistic understanding and entity extraction. <em>All arithmetic calculations are handled exclusively by Python's Decimal calculation engine.</em></p>
            
            <div style="background: rgba(0,0,0,0.3); padding: 12px; border-radius: 8px; margin: 10px 0; border: 1px solid rgba(255,255,255,0.08);">
              <div style="color: #38bdf8; font-family: 'JetBrains Mono', monospace; font-size: 11px;">Spoken: "Ramesh took 2kg sugar at 45 rupees and 1L oil at 140 rupees on credit"</div>
              <div style="margin: 6px 0; color: #94a3b8; font-size: 11px;">↓ Gemini Flash extracts items and unit rates into structured JSON</div>
              <div style="color: #34d399; font-family: 'JetBrains Mono', monospace; font-size: 11px;">Python Decimal Engine: (2 × 45.00) + (1 × 140.00) = ₹230.00</div>
              <div style="margin-top: 6px; color: #a78bfa; font-size: 11px;">Validated ledger balance updated & digital WhatsApp receipt prepared</div>
            </div>

            <p><strong>Local-First Resilience:</strong> Transactions persist in browser localStorage with local export/import. The store never loses records during power cuts or network drops.</p>
          </div>
        </div>
      </div>
    </div>

    <div class="slide-footer">
      <div>Dependencies & Architecture</div>
      <div class="footer-badge">Whisper AI • Gemini Flash • FastAPI • Decimal Guardrails</div>
      <div class="slide-number">05 / 08</div>
    </div>
  </div>

  <!-- SLIDE 6: CONTINGENCY PLAN & UNIT ECONOMICS -->
  <div class="slide">
    <div class="slide-header">
      <div>
        <div class="tagline-badge">Evaluation Pillar 3: Contingency & Cost Plan</div>
        <div class="slide-title">Contingency Plan: What If APIs Get Costly or Fail?</div>
        <div class="slide-subtitle">Detailed unit economics, rate-limit resilience, and failover architecture</div>
      </div>
      <div class="slide-number">06 / 08</div>
    </div>

    <div class="slide-content">
      <div class="grid-3">
        <!-- Unit Economics -->
        <div class="card card-highlight">
          <div class="card-title" style="color: #34d399;">💰 Unit Economics (Per Entry)</div>
          <div class="card-text">
            <p><strong>Speech-to-Text:</strong> ₹0.00 (On-device Web Speech API in browser).</p>
            <p><strong>Gemini Flash NLU:</strong> ~₹0.02 (Input 120 tokens, output 80 tokens).</p>
            <p><strong>Storage & Hosting:</strong> ₹0.00 (Client-side localStorage + CDN).</p>
            <div class="stat-box" style="margin: 10px 0; padding: 10px;">
              <div class="stat-value">₹0.02</div>
              <div class="stat-label">Total Cost per Spoken Entry (2 Paise)</div>
            </div>
            <p style="font-size: 11px; color: #94a3b8;">At 30 voice transactions/day, monthly cloud cost per retail store is <strong>~₹18/month ($0.22/month)</strong>.</p>
          </div>
        </div>

        <!-- Contingency: If Costly -->
        <div class="card card-blue">
          <div class="card-title" style="color: #60a5fa;">⚡ If APIs Get Costly</div>
          <div class="card-text">
            <p><strong>1. On-Device Whisper Tiny:</strong> Run lightweight quantized models directly in the browser via WebAssembly or on edge devices.</p>
            <p><strong>2. Smart Pattern Caching:</strong> Over 70% of bookkeeping entries follow standard formats. Rule-based pre-parsing filters reduce unnecessary LLM token calls.</p>
            <p><strong>3. Batch Queries:</strong> Daily balancing calculations and weekly customer summaries are batched to optimize token usage.</p>
          </div>
        </div>

        <!-- Contingency: If APIs Fail/Down -->
        <div class="card card-amber">
          <div class="card-title" style="color: #fbbf24;">🛡️ If Cloud APIs Timeout or Fail</div>
          <div class="card-text">
            <p><strong>1. Instant Fallback Parser:</strong> Built-in deterministic pattern engine takes over automatically if cloud LLM APIs experience rate limits or timeouts.</p>
            <p><strong>2. Graceful Degraded State:</strong> If voice service drops, quick-tap numpad and suggestion chips appear so shopkeeper is never blocked.</p>
            <p><strong>3. Local-First Zero Data Loss:</strong> Transactions are saved instantly to localStorage, keeping past customer records safe and accessible.</p>
          </div>
        </div>
      </div>
    </div>

    <div class="slide-footer">
      <div>Cost & Reliability Contingency Plan</div>
      <div class="footer-badge">₹0.02 / Entry • Rate-Limit Fallback • High Reliability</div>
      <div class="slide-number">06 / 08</div>
    </div>
  </div>

  <!-- SLIDE 7: LAUNCH PLAN & GO-TO-MARKET -->
  <div class="slide">
    <div class="slide-header">
      <div>
        <div class="tagline-badge">Evaluation Pillar 4: Launch Plan & Growth</div>
        <div class="slide-title">Go-To-Market (GTM) & Launch Strategy</div>
        <div class="slide-subtitle">A 3-phase rollout leveraging FMCG distribution networks and WhatsApp virality</div>
      </div>
      <div class="slide-number">07 / 08</div>
    </div>

    <div class="slide-content">
      <div class="grid-3">
        <!-- Phase 1 -->
        <div class="card">
          <div class="card-title">📍 Phase 1: Hyper-Local Pilot (M 1–3)</div>
          <div class="card-text">
            <p><strong>Target:</strong> 500 Kirana stores in concentrated wholesale market hubs.</p>
            <p><strong>FMCG Distributor Partnerships:</strong> Distribute BoliBook counter QR standees via FMCG delivery fleets (HUL, ITC, Parle distributors) who already visit these 500 stores weekly.</p>
            <p><strong>Hands-On Onboarding:</strong> Field reps demonstrate 1 spoken transaction: <em>"Speak to record your ledger"</em>.</p>
          </div>
          <div class="stat-box" style="margin-top: 10px; padding: 6px;">
            <div class="stat-value" style="font-size: 16px;">500 Stores</div>
            <div class="stat-label">Initial Pilot Density</div>
          </div>
        </div>

        <!-- Phase 2 -->
        <div class="card card-highlight">
          <div class="card-title" style="color: #34d399;">📲 Phase 2: WhatsApp Virality (M 4–6)</div>
          <div class="card-text">
            <p><strong>Product-Led Organic Loop:</strong> Whenever a shopkeeper shares a thermal digital receipt or payment reminder via WhatsApp, the bill footer features:</p>
            <div style="background: rgba(0,0,0,0.3); padding: 8px; border-radius: 6px; font-size: 11px; color: #34d399; margin: 6px 0; text-align: center;">
              "🧾 Bill generated via BoliBook — Voice-First Bookkeeping"
            </div>
            <p><strong>Viral Peer Adoption:</strong> Neighboring merchants and customers see the digital bill and open the web app instantly without app store download barriers.</p>
          </div>
          <div class="stat-box" style="margin-top: 10px; padding: 6px;">
            <div class="stat-value" style="font-size: 16px; color: #38bdf8;">10,000+ Stores</div>
            <div class="stat-label">Organic Viral Expansion</div>
          </div>
        </div>

        <!-- Phase 3 -->
        <div class="card card-blue">
          <div class="card-title" style="color: #60a5fa;">💎 Phase 3: Monetization (M 7–12)</div>
          <div class="card-text">
            <p><strong>100% Free Core Ledger:</strong> Unlimited voice transactions, customer ledgers, and thermal receipts remain free forever to protect retention.</p>
            <p><strong>BoliBook Pro (₹199/month):</strong></p>
            <ul class="card-list">
              <li><strong>Audio Payment Reminders:</strong> Automated polite WhatsApp audio notes sent to overdue credit customers.</li>
              <li><strong>Supplier Voice Re-ordering:</strong> <em>"Send a WhatsApp order for 10 bags of rice to wholesaler"</em>.</li>
              <li><strong>Multi-Counter Sync:</strong> Connect multiple devices across checkout counters.</li>
            </ul>
          </div>
          <div class="stat-box" style="margin-top: 10px; padding: 6px;">
            <div class="stat-value" style="font-size: 16px; color: #a78bfa;">₹5 Cr ARR</div>
            <div class="stat-label">Projected at 2% Pro conversion</div>
          </div>
        </div>
      </div>
    </div>

    <div class="slide-footer">
      <div>GTM & Growth Plan</div>
      <div class="footer-badge">Hyper-Local Pilot • WhatsApp Virality • Sustainable SaaS</div>
      <div class="slide-number">07 / 08</div>
    </div>
  </div>

  <!-- SLIDE 8: COMPETITIVE MATRIX -->
  <div class="slide">
    <div class="slide-header">
      <div>
        <div class="tagline-badge">Market Positioning</div>
        <div class="slide-title">Competitive Landscape: Why BoliBook Wins</div>
        <div class="slide-subtitle">How BoliBook out-executes legacy paper ledgers and keyboard-first mobile apps</div>
      </div>
      <div class="slide-number">08 / 08</div>
    </div>

    <div class="slide-content">
      <div class="card" style="padding: 12px 16px;">
        <table class="comp-table">
          <thead>
            <tr>
              <th style="width: 28%;">Feature / Capability</th>
              <th style="width: 18%;">Paper Register</th>
              <th style="width: 22%;">Khatabook / OkCredit</th>
              <th style="width: 32%; color: #34d399;">BoliBook (Our App)</th>
            </tr>
          </thead>
          <tbody>
            <tr class="highlight">
              <td><strong>Primary Input Method</strong></td>
              <td>Manual Pen & Diary</td>
              <td>Typing on Touch Keyboard</td>
              <td class="check-green">🎙️ 1-Tap Voice (Conversational Speech)</td>
            </tr>
            <tr>
              <td><strong>Time per Transaction</strong></td>
              <td>30–45 seconds</td>
              <td>40–60 seconds</td>
              <td class="check-green">⚡ &lt; 3 seconds (Hands-free)</td>
            </tr>
            <tr class="highlight">
              <td><strong>Split Credit / Cash Detection</strong></td>
              <td><span class="cross-red">✗</span> 2 manual calculations</td>
              <td><span class="cross-red">✗</span> Requires 2 separate entries</td>
              <td class="check-green">✓ Single Spoken Sentence (1 Record)</td>
            </tr>
            <tr>
              <td><strong>Multi-Customer Disambiguation</strong></td>
              <td><span class="cross-red">✗</span> Frequent misattributions</td>
              <td><span class="cross-red">✗</span> Manual search & scroll</td>
              <td class="check-green">✓ Verbal Clarification ("Which Ramesh?")</td>
            </tr>
            <tr class="highlight">
              <td><strong>Thermal Digital Receipt</strong></td>
              <td><span class="cross-red">✗</span> None</td>
              <td>Basic text summary</td>
              <td class="check-green">✓ Printable & WhatsApp-Ready Slip</td>
            </tr>
            <tr>
              <td><strong>Data Safety & Storage</strong></td>
              <td><span class="cross-red">✗</span> Risk of lost/damaged diary</td>
              <td>Server sync required</td>
              <td class="check-green">✓ Instant Local Persistence + Fast AI Sync</td>
            </tr>
            <tr class="highlight">
              <td><strong>Setup Friction</strong></td>
              <td>Buy paper register</td>
              <td>Account creation & OTPs</td>
              <td class="check-green">✓ Zero-Login, Starts Instantly</td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>

    <div class="slide-footer">
      <div>Competitive Advantage & Market Positioning</div>
      <div class="footer-badge">Voice-Native • 10x Faster • Scaler × Wispr Flow 2026</div>
      <div class="slide-number">08 / 08</div>
    </div>
  </div>

</body>
</html>
"""

html_path = "d:/bolibook/docs/pitch_deck.html"
pdf_path  = "d:/bolibook/BoliBook_Pitch_Deck.pdf"

with open(html_path, "w", encoding="utf-8") as f:
    f.write(html_content)

print("HTML Pitch Deck created at:", html_path)

with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page()
    page.goto(f"file:///{os.path.abspath(html_path).replace(os.sep, '/')}")
    page.wait_for_timeout(1000)
    page.pdf(
        path=pdf_path,
        format="A4",
        landscape=True,
        print_background=True,
        margin={"top": "0mm", "bottom": "0mm", "left": "0mm", "right": "0mm"}
    )
    
    # Also capture screenshot of slide 1 to visually verify zero overlap
    slide1 = page.locator('.slide').first
    slide1.screenshot(path="d:/bolibook/docs/screenshots/slide_1_cover_preview.png")
    print("Slide 1 preview captured at: d:/bolibook/docs/screenshots/slide_1_cover_preview.png")
    
    browser.close()

print("PDF Pitch Deck regenerated successfully at:", pdf_path)
