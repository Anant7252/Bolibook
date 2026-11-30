import type { DashboardLanguage } from '../types';

export interface Translations {
  app_name: string;
  tagline: string;
  hackathon_badge: string;
  lang_toggle_btn: string;
  today_sales: string;
  today_sales_sub: string;
  today_udhaar: string;
  today_udhaar_sub: string;
  today_jama: string;
  today_jama_sub: string;
  total_outstanding: string;
  total_outstanding_sub: string;
  voice_heading: string;
  voice_subheading: string;
  tap_to_speak: string;
  stop_recording: string;
  cancel_recording: string;
  transcribing_audio: string;
  processing_ai: string;
  command_input_placeholder: string;
  process_btn: string;
  quick_suggestions: string;
  tab_transactions: string;
  tab_ledger: string;
  table_heading: string;
  table_subheading: string;
  col_datetime: string;
  col_customer: string;
  col_items: string;
  col_type: string;
  col_amount: string;
  col_status: string;
  col_receipt: string;
  col_actions: string;
  filter_all: string;
  filter_sales: string;
  filter_udhaar: string;
  filter_jama: string;
  badge_paid: string;
  badge_unpaid: string;
  badge_partial: string;
  btn_receipt: string;
  btn_edit: string;
  btn_delete: string;
  btn_add_manual: string;
  confirm_title: string;
  confirm_subtitle: string;
  btn_add_to_debt: string;
  btn_mark_as_paid: string;
  btn_view_receipt: string;
  btn_cancel: string;
  receipt_title: string;
  receipt_subtitle: string;
  receipt_shop_name: string;
  receipt_shop_tag: string;
  receipt_no_label: string;
  receipt_customer_label: string;
  receipt_subtotal: string;
  receipt_total: string;
  receipt_print_pdf: string;
  receipt_whatsapp: string;
  receipt_thank_you: string;
  ledger_heading: string;
  ledger_subheading: string;
  ledger_total_customers: string;
  ledger_search_placeholder: string;
  ledger_status_settled: string;
  ledger_status_dues: string;
  ledger_status_advance: string;
  clarify_title: string;
  clarify_sub: string;
  clarify_choose_customer: string;
  clarify_send: string;
  clarify_quick: string;
  reset_demo: string;
  clear_all: string;
  backend_status_online: string;
  backend_status_offline: string;
}

export const TRANSLATIONS: Record<DashboardLanguage, Translations> = {
  hi: {
    app_name: "BoliBook",
    tagline: "किराना दुकान का आवाज़ से चलने वाला बही-खाता",
    hackathon_badge: "India Runs on Voice",
    lang_toggle_btn: "English में बदलें",
    today_sales: "आज की कुल बिक्री",
    today_sales_sub: "दुकान के काउंटर की नकद बिक्री",
    today_udhaar: "आज दिया गया उधार",
    today_udhaar_sub: "ग्राहकों को आज का दिया उधार",
    today_jama: "आज जमा भुगतान",
    today_jama_sub: "ग्राहकों से आज मिले पैसे (जमा)",
    total_outstanding: "कुल बकाया उधार",
    total_outstanding_sub: "बाजार में अटका कुल उधार",
    voice_heading: "आवाज़ से हिसाब जोड़ें (Voice Bookkeeping)",
    voice_subheading: "माइक दबाकर स्वाभाविक भाषा में बोलें, BoliBook सब समझकर दर्ज करेगा",
    tap_to_speak: "माइक दबाकर बोलें",
    stop_recording: "रिकॉर्डिंग रोकें",
    cancel_recording: "रद्द करें",
    transcribing_audio: "आवाज़ को शब्दों में बदला जा रहा है...",
    processing_ai: "AI हिसाब समझ रहा है...",
    command_input_placeholder: "बोलें या यहाँ लिखें (जैसे: 'Ramesh ne 500 ka samaan udhaar liya')...",
    process_btn: "हिसाब जोड़ें",
    quick_suggestions: "बोलने के उदाहरण:",
    tab_transactions: "हाल के लेन-देन (Transactions)",
    tab_ledger: "ग्राहक खाता बही (Customer Ledger)",
    table_heading: "दुकान की दैनिक डायरी",
    table_subheading: "बिक्री, उधार और जमा भुगतान का लाइव रिकॉर्ड",
    col_datetime: "तारीख / समय",
    col_customer: "ग्राहक (Customer)",
    col_items: "सामान / विवरण",
    col_type: "प्रकार",
    col_amount: "रकम (Amount)",
    col_status: "स्थिति (Status)",
    col_receipt: "पर्ची / रसीद",
    col_actions: "क्रियाएं",
    filter_all: "सभी (All)",
    filter_sales: "नकद बिक्री",
    filter_udhaar: "उधार (Debit)",
    filter_jama: "जमा (Credit)",
    badge_paid: "✓ बिल चुकता (Paid)",
    badge_unpaid: "⏳ उधार बाकी (Unpaid)",
    badge_partial: "⚡ आधा भुगतान (Partial)",
    btn_receipt: "रसीद",
    btn_edit: "बदलें",
    btn_delete: "हटाएं",
    btn_add_manual: "+ नया लेन-देन",
    confirm_title: "एंट्री कन्फर्म करें (Confirm Entry)",
    confirm_subtitle: "बही-खाते में दर्ज करने से पहले जांच लें",
    btn_add_to_debt: "उधार में जोड़ें (Add to Debt)",
    btn_mark_as_paid: "नकद मिला (Mark as Paid)",
    btn_view_receipt: "रसीद देखें (View Receipt)",
    btn_cancel: "रद्द करें (Cancel)",
    receipt_title: "डिजिटल रसीद / पर्ची (Digital Receipt)",
    receipt_subtitle: "दुकान का पक्का हिसाब व पर्ची",
    receipt_shop_name: "BoliBook Kirana Store",
    receipt_shop_tag: "आवाज़ से चलने वाला डिजिटल बही-खाता",
    receipt_no_label: "रसीद सं.",
    receipt_customer_label: "ग्राहक",
    receipt_subtotal: "Subtotal (उप-योग):",
    receipt_total: "कुल रकम (Total Bill):",
    receipt_print_pdf: "प्रिंट / PDF डाउनलोड",
    receipt_whatsapp: "WhatsApp पर भेजें",
    receipt_thank_you: "*** धन्यवाद! फिर पधारें ***",
    ledger_heading: "ग्राहक खाता बही (Customer Khata)",
    ledger_subheading: "प्रत्येक ग्राहक का कुल उधार, जमा और बकाया बैलेंस",
    ledger_total_customers: "कुल ग्राहक",
    ledger_search_placeholder: "ग्राहक का नाम खोजें...",
    ledger_status_settled: "हिसाब चुकता",
    ledger_status_dues: "उधार बाकी",
    ledger_status_advance: "जमा एडवांस",
    clarify_title: "स्पष्टीकरण चाहिए (Clarification Needed)",
    clarify_sub: "पूरी जानकारी के बिना गलत हिसाब दर्ज नहीं किया जा सकता",
    clarify_choose_customer: "कृपया ग्राहक चुनें (Tap to Select):",
    clarify_send: "भेजें",
    clarify_quick: "जल्दी चुनें:",
    reset_demo: "डेमो डेटा रीसेट",
    clear_all: "सब साफ़ करें",
    backend_status_online: "AI सर्वर कनेक्टेड",
    backend_status_offline: "कनेक्टिंग..."
  },
  en: {
    app_name: "BoliBook",
    tagline: "Voice-First AI Bookkeeping for Kirana Shopkeepers",
    hackathon_badge: "India Runs on Voice",
    lang_toggle_btn: "हिंदी में बदलें",
    today_sales: "Today's Sales",
    today_sales_sub: "Cash sales at store counter",
    today_udhaar: "Udhaar Given",
    today_udhaar_sub: "Credit given to customers today",
    today_jama: "Payments Received",
    today_jama_sub: "Money collected from customers today",
    total_outstanding: "Total Outstanding Udhaar",
    total_outstanding_sub: "Pending dues across all customers",
    voice_heading: "Voice-First Bookkeeping",
    voice_subheading: "Hold mic and speak naturally, BoliBook extracts and updates ledger",
    tap_to_speak: "Press Mic to Speak",
    stop_recording: "Stop Recording",
    cancel_recording: "Cancel",
    transcribing_audio: "Transcribing your voice...",
    processing_ai: "AI is parsing the transaction...",
    command_input_placeholder: "Speak or type (e.g. 'Ramesh bought 2kg sugar for 100 on credit')...",
    process_btn: "Process Command",
    quick_suggestions: "Example Spoken Commands:",
    tab_transactions: "Recent Transactions",
    tab_ledger: "Customer Ledger (Khata)",
    table_heading: "Daily Store Ledger",
    table_subheading: "Live real-time feed of sales, credits and collections",
    col_datetime: "Date & Time",
    col_customer: "Customer",
    col_items: "Items / Description",
    col_type: "Type",
    col_amount: "Amount",
    col_status: "Status",
    col_receipt: "Receipt",
    col_actions: "Actions",
    filter_all: "All Transactions",
    filter_sales: "Cash Sales",
    filter_udhaar: "Udhaar (Credit)",
    filter_jama: "Jama (Payments)",
    badge_paid: "✓ Paid",
    badge_unpaid: "⏳ Unpaid Udhaar",
    badge_partial: "⚡ Partial Payment",
    btn_receipt: "Receipt",
    btn_edit: "Edit",
    btn_delete: "Delete",
    btn_add_manual: "+ New Transaction",
    confirm_title: "Confirm Transaction Entry",
    confirm_subtitle: "Review details before adding to store ledger",
    btn_add_to_debt: "Add to Debt (Udhaar)",
    btn_mark_as_paid: "Mark as Paid (Cash)",
    btn_view_receipt: "View Digital Receipt",
    btn_cancel: "Cancel",
    receipt_title: "Digital Bill / Receipt",
    receipt_subtitle: "Official Kirana Store Bill Receipt",
    receipt_shop_name: "BoliBook Kirana Store",
    receipt_shop_tag: "Voice-First AI Kirana Bookkeeping",
    receipt_no_label: "Receipt No.",
    receipt_customer_label: "Customer",
    receipt_subtotal: "Subtotal:",
    receipt_total: "Total Bill Amount:",
    receipt_print_pdf: "Print / Save PDF",
    receipt_whatsapp: "Share on WhatsApp",
    receipt_thank_you: "*** Thank You! Visit Again ***",
    ledger_heading: "Customer Khata Book",
    ledger_subheading: "Detailed balances, total credit and payments per customer",
    ledger_total_customers: "Total Customers",
    ledger_search_placeholder: "Search customer name...",
    ledger_status_settled: "Settled (Zero Dues)",
    ledger_status_dues: "Dues Pending",
    ledger_status_advance: "Advance Credit",
    clarify_title: "Clarification Needed",
    clarify_sub: "Cannot record without complete information",
    clarify_choose_customer: "Please select customer (Tap to Select):",
    clarify_send: "Submit",
    clarify_quick: "Quick Answers:",
    reset_demo: "Reset Demo Data",
    clear_all: "Clear All Data",
    backend_status_online: "AI Server Online",
    backend_status_offline: "Connecting..."
  }
};
