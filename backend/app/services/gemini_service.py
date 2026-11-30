import json
import logging
import random
from datetime import datetime, timezone
from decimal import Decimal
from typing import Optional, Dict, Any, List
from ..core.config import settings
from ..schemas.assistant import AssistantProcessRequest, AssistantProcessResponse, AssistantIntent, BillReceipt, QueryResult, CustomerCandidateInfo, DebtSettlement
from ..schemas.transaction import TransactionBase, TransactionType, PaymentStatus, ItemDetail
from .demo_fallback import process_rule_based_fallback
from .calculation import (
    to_decimal, 
    normalize_customer_name, 
    compute_transaction_items_total,
    find_matching_customers,
    find_matching_customer_details,
    get_customer_latest_transaction_info,
    calculate_customer_balance,
    settle_customer_debt,
    format_inr
)
from .kirana_catalog import match_kirana_item

logger = logging.getLogger("bolibook.gemini")

GEMINI_SYSTEM_INSTRUCTION = """
You are BoliBook's AI core, an intelligent bookkeeping assistant for Indian Kirana (grocery) shopkeepers.
Your job is to understand spoken Hindi, Hinglish, and English commands and extract structured financial transactions, queries, or calculate bills/receipts.

STRICT RULES:
1. Indian Kirana Grocery Understanding:
   - "Sugar" / "Chini" / "Cheeni" / "Shakkar" = Sugar (चीनी/शक्कर).
   - "Oil" / "Tel" / "Mustard Oil" / "Sarson" / "Fortune" = Cooking Oil.
   - "Aata" / "Atta" / "Flour" / "Wheat" = Wheat Flour.
   - "Namak" / "Salt" / "Tata Namak" = Salt.
   - "Doodh" / "Milk" / "Amul" = Milk.
   - "Dal" / "Toor" / "Chana" / "Moong" = Pulses.
   - Always recognize quantities (kg, gram, liter, packet, piece, bori, darjan) accurately.
2. NEVER invent: customer names, product prices, quantities, payment status, or totals.
3. If price is missing (e.g. "Ramesh ne 2 kilo shakkar li"), DO NOT invent a price. Mark missing_information: ["total_amount"] and generate a natural Hindi clarification question: "Shakkar ka total price kitna hua?".
4. If intent is ambiguous (e.g. "Ramesh ko 500 diye" - could be udhaar given or payment received), DO NOT guess. Mark missing_information: ["transaction_type"] and ask: "Kya aapne Ramesh ko udhaar diya ya Ramesh se payment receive ki?".
5. Ambiguous Customer Names (CRITICAL RULE):
   - ONLY ask clarification ("Aapke paas Ramesh naam ke kayi grahak hain...") when the shopkeeper is QUERYING balance or hisaab (e.g. "Ramesh ka hisaab dikhao", "Ramesh ka udhaar kitna hai", intent="query_customer_balance").
   - When the shopkeeper is CREATING a transaction or adding udhaar/sale (e.g. "Ramesh ne 500 rupaye ka rashan liya, 250 nagad...", "2 kilo cheeni...", intent="create_transaction"), DO NOT ask clarification on customer name! Set intent="create_transaction", clarification_question=null, and requires_confirmation=true so the Confirmation Dialog Box with "उधार में जोड़ें / नकद मिला" appears on screen.
6. Calculate Bill / Receipt:
   - When asked to "calculate bill for 2 kg sugar, 1 liter oil..." or "receipt banao", calculate total amount and set intent to "calculate_bill".
7. Transaction Types:
   - "sale": General walk-in cash sale.
   - "udhaar": Credit given to customer (balance increases).
   - "jama": Payment/money received from customer (balance decreases).
8. Supported intents:
   - "create_transaction", "record_payment", "query_customer_balance", "query_daily_sales", "query_transaction_history", "update_transaction", "delete_transaction", "calculate_bill", "unknown_intent".
9. UNLIMITED ITEMS SUPPORT (NO 3-ITEM LIMIT):
   - Kirana shopkeepers frequently list 4, 5, 8, 10 or more grocery items in a single spoken transaction or bill (e.g. "500 ki chai, 500 ka shakkar, 200 ki dhaniya, 400 ki sabzi, 100 ka tel, 50 ka namak, 80 ka doodh" or "2 kg sugar, 1 kg rice, 2 kg flour, 1 liter oil, 500g dal, 1 pkt salt").
   - You MUST extract EVERY SINGLE item mentioned into the `items` array with its respective quantity, unit, and price.
   - NEVER truncate, omit, or limit items to 3 items. Support unlimited items!
10. PARTIAL PAYMENT / SPLIT UDHAAR:
   - When a customer purchases or takes udhaar and pays part of it upfront (e.g. "Ramesh ne 500 rupped udhaar dediya hai jisme se 250 ruppe usne de diye hai ar 250 udharr hai"):
     - "transaction_type": "udhaar"
     - "total_amount": 500.0 (total goods/udhaar amount)
     - "paid_amount": 250.0 (amount paid upfront / cash)
     - "payment_status": "partial"
     - "notes": "₹500 कुल, ₹250 नकद जमा, ₹250 बाकी उधार"
     - "explanation_hi": "Ramesh ke ₹500 ke hisaab mein se ₹250 jama hue aur ₹250 baaki udhaar darj kiya jayega."

Return valid JSON adhering to:
{
  "intent": "create_transaction | record_payment | query_customer_balance | query_daily_sales | query_transaction_history | update_transaction | delete_transaction | calculate_bill | unknown_intent",
  "language": "hi-en",
  "customer_name": "Ramesh",
  "customer_candidates": [],
  "transactions": [
    {
      "customer_name": "Ramesh",
      "transaction_type": "udhaar | jama | sale",
      "items": [
        {
          "name": "Shakkar (Sugar)",
          "quantity": 2.0,
          "unit": "kg",
          "unit_price": 50.0,
          "total_price": 100.0
        }
      ],
      "total_amount": 100.0,
      "paid_amount": 0.0,
      "payment_status": "unpaid | paid | partial",
      "notes": "optional description"
    }
  ],
  "missing_information": [],
  "clarification_question": null,
  "explanation_hi": "Ramesh ke account mein ₹100 udhaar add kiya jayega.",
  "requires_confirmation": true,
  "confidence": 0.95
}
"""

class GeminiService:
    def __init__(self, api_key: Optional[str] = None, model: Optional[str] = None):
        self.api_key = api_key or settings.GEMINI_API_KEY
        self.model = model or settings.GEMINI_MODEL or "gemini-2.5-flash"
        self._client = None

    def is_configured(self) -> bool:
        return bool(self.api_key and self.api_key.strip() and not self.api_key.startswith("your_"))

    def _get_client(self):
        if self._client is None and self.is_configured():
            try:
                from google import genai
                self._client = genai.Client(api_key=self.api_key)
            except Exception as e:
                logger.error(f"Failed to initialize google-genai client: {e}")
                self._client = None
        return self._client

    async def process_text(self, request: AssistantProcessRequest) -> AssistantProcessResponse:
        """
        Processes voice transcript using Gemini API with structured JSON output.
        If Gemini is not configured, API fails, or demo_mode is True, safely uses the rule-based fallback engine.
        """
        # Check customer disambiguation first across existing transactions
        existing = request.existing_transactions or []
        
        # If demo mode is explicitly requested or Gemini key is missing, use fallback engine directly
        if request.demo_mode or not self.is_configured():
            logger.info("Using Rule-Based Engine / Demo Mode for assistant processing")
            return process_rule_based_fallback(
                text=request.text,
                conversation_context=request.conversation_context,
                existing_transactions=existing
            )

        client = self._get_client()
        if not client:
            logger.warning("Gemini client not initialized, falling back to rule engine")
            return process_rule_based_fallback(
                text=request.text,
                conversation_context=request.conversation_context,
                existing_transactions=existing
            )

        # Build prompt with conversational context & existing transaction summary
        prompt_content = f"Spoken Command: \"{request.text}\"\n"
        if request.conversation_context:
            prompt_content += f"Conversation Context: {json.dumps(request.conversation_context)}\n"
        if existing:
            unique_custs = list({t.customer_name for t in existing if t.customer_name})
            prompt_content += f"Known Customer Names in Shop Ledger: {json.dumps(unique_custs)}\n"

        try:
            from google.genai import types
            
            response = client.models.generate_content(
                model=self.model,
                contents=prompt_content,
                config=types.GenerateContentConfig(
                    system_instruction=GEMINI_SYSTEM_INSTRUCTION,
                    response_mime_type="application/json",
                    temperature=0.1
                )
            )

            raw_resp = response.text.strip()
            data = json.loads(raw_resp)

            intent_str = data.get("intent", "create_transaction")
            intent = AssistantIntent(intent_str) if intent_str in [i.value for i in AssistantIntent] else AssistantIntent.UNKNOWN_INTENT

            # Handle Customer Ambiguity: For balance queries, disambiguate if multiple customers match
            target_cust = data.get("customer_name")
            matched_custs = find_matching_customers(existing, target_cust) if target_cust else []
            if len(matched_custs) > 1 and intent == AssistantIntent.QUERY_CUSTOMER_BALANCE:
                details_list = find_matching_customer_details(existing, target_cust)
                candidate_infos = [
                    CustomerCandidateInfo(
                        name=d["name"],
                        customer_id=d["customer_id"],
                        phone=d.get("phone"),
                        balance=d["balance"],
                        status=d["status"]
                    ) for d in details_list
                ]
                names_with_ids = [f"{d['name']} (#{d['customer_id']})" for d in details_list]
                
                draft_txs = []
                if intent in [AssistantIntent.CREATE_TRANSACTION, AssistantIntent.RECORD_PAYMENT]:
                    for tx_data in data.get("transactions", []):
                        items_data = tx_data.get("items", [])
                        items = [
                            ItemDetail(
                                name=itm.get("name", "Item"),
                                quantity=to_decimal(itm.get("quantity")) if itm.get("quantity") is not None else None,
                                unit=itm.get("unit"),
                                unit_price=to_decimal(itm.get("unit_price")) if itm.get("unit_price") is not None else None,
                                total_price=to_decimal(itm.get("total_price")) if itm.get("total_price") is not None else None
                            ) for itm in items_data
                        ]
                        paid_amt = to_decimal(tx_data.get("paid_amount")) if tx_data.get("paid_amount") is not None else Decimal("0.00")
                        draft_txs.append(TransactionBase(
                            customer_name=target_cust,
                            transaction_type=TransactionType(tx_data.get("transaction_type", "udhaar")),
                            items=items,
                            total_amount=to_decimal(tx_data.get("total_amount")),
                            paid_amount=paid_amt,
                            payment_status=PaymentStatus(tx_data.get("payment_status", "unpaid")),
                            notes=tx_data.get("notes") or request.text
                        ))

                q_action = "Kiske khate mein jodna hai?" if intent == AssistantIntent.CREATE_TRANSACTION else "Aap kiska hisaab dekhna chahte hain?"
                return AssistantProcessResponse(
                    intent=intent,
                    raw_text=request.text,
                    transactions=draft_txs,
                    customer_candidates=matched_custs,
                    customer_candidates_details=candidate_infos,
                    clarification_question=f"Aapke paas '{target_cust}' naam ke {len(matched_custs)} grahak hain: {', '.join(names_with_ids)}। {q_action}",
                    explanation_hi=f"'{target_cust}' naam ke {len(matched_custs)} grahak hain: {', '.join(names_with_ids)}। Kripya chunein.",
                    should_speak=True,  # Speak only on questions/clarifications!
                    requires_confirmation=bool(draft_txs),
                    source="gemini"
                )

            # Handle Bill / Receipt Calculation
            if intent == AssistantIntent.CALCULATE_BILL:
                items_data = data.get("transactions", [{}])[0].get("items", []) if data.get("transactions") else []
                items = [
                    ItemDetail(
                        name=itm.get("name", "Item"),
                        quantity=to_decimal(itm.get("quantity")) if itm.get("quantity") is not None else Decimal("1"),
                        unit=itm.get("unit", "unit"),
                        unit_price=to_decimal(itm.get("unit_price")) if itm.get("unit_price") is not None else None,
                        total_price=to_decimal(itm.get("total_price")) if itm.get("total_price") is not None else None
                    ) for itm in items_data
                ]
                subtotal = sum([to_decimal(i.total_price or (i.quantity * (i.unit_price or Decimal('50')))) for i in items])
                receipt = BillReceipt(
                    receipt_no=f"RCP-{random.randint(1000, 9999)}",
                    customer_name=target_cust,
                    items=items,
                    subtotal=subtotal,
                    total_amount=subtotal,
                    created_at=datetime.now(timezone.utc).strftime("%d %b %Y, %I:%M %p")
                )
                return AssistantProcessResponse(
                    intent=AssistantIntent.CALCULATE_BILL,
                    raw_text=request.text,
                    bill_receipt=receipt,
                    explanation_hi=f"कुल बिल {format_inr(subtotal)} हुआ है। डिजिटल रसीद तैयार है।",
                    requires_confirmation=False,
                    source="gemini"
                )

            # Re-verify calculations deterministically
            validated_transactions: List[TransactionBase] = []
            for tx_data in data.get("transactions", []):
                items_data = tx_data.get("items", [])
                items = [
                    ItemDetail(
                        name=itm.get("name", "Item"),
                        quantity=to_decimal(itm.get("quantity")) if itm.get("quantity") is not None else None,
                        unit=itm.get("unit"),
                        unit_price=to_decimal(itm.get("unit_price")) if itm.get("unit_price") is not None else None,
                        total_price=to_decimal(itm.get("total_price")) if itm.get("total_price") is not None else None
                    ) for itm in items_data
                ]

                spoken_total = to_decimal(tx_data.get("total_amount"))
                computed_total = compute_transaction_items_total(items, explicit_total=spoken_total)
                final_amount = computed_total if computed_total > 0 else spoken_total

                norm_customer = normalize_customer_name(tx_data.get("customer_name"))
                paid_amt = to_decimal(tx_data.get("paid_amount")) if tx_data.get("paid_amount") is not None else Decimal("0.00")
                status = PaymentStatus(tx_data.get("payment_status", "unpaid"))

                # Fallback extraction: If status is partial or text mentions partial upfront cash, ensure paid_amount is set
                if (status == PaymentStatus.PARTIAL or "jisme se" in request.text.lower()) and paid_amt == Decimal("0.00"):
                    part_m = re.search(r'(?:jisme\s*se|jisme|aur|par|lekin|,)\s*(\d+)\s*(?:rupaye|rupped|ruppe|rs|₹)?.*?(?:de\s*diye|jama|cash|diye)', request.text.lower())
                    if part_m:
                        paid_amt = to_decimal(part_m.group(1))
                        status = PaymentStatus.PARTIAL

                validated_transactions.append(TransactionBase(
                    customer_name=norm_customer,
                    transaction_type=TransactionType(tx_data.get("transaction_type", "udhaar")),
                    items=items,
                    total_amount=final_amount,
                    paid_amount=paid_amt,
                    payment_status=status,
                    notes=tx_data.get("notes") or request.text
                ))

            missing_info = data.get("missing_information", [])
            clarification = data.get("clarification_question")

            # For creating transactions with full items and amount, show confirmation dialog
            if intent == AssistantIntent.CREATE_TRANSACTION and validated_transactions and validated_transactions[0].total_amount:
                clarification = None
                missing_info = []

            # If querying customer balance and customer is unambiguous:
            query_res = None
            if intent == AssistantIntent.QUERY_CUSTOMER_BALANCE and target_cust:
                u, j, out = calculate_customer_balance(existing, target_cust)
                latest_info = get_customer_latest_transaction_info(existing, target_cust)
                status_text = f"₹{abs(out)} advance jama hai" if out < 0 else f"{format_inr(out)} udhaar baaki hai"
                date_text = f" (Aakhri hisaab {latest_info['date']} ko {latest_info['amount_formatted']} ka tha)" if latest_info else ""
                query_res = QueryResult(
                    query_type="customer_balance",
                    target_name=target_cust,
                    amount=out,
                    latest_transaction_date=latest_info["date"] if latest_info else None,
                    display_message=f"{target_cust} ka total udhaar: {status_text}{date_text}."
                )

            # If recording payment / debt settlement:
            debt_settle = None
            if (intent == AssistantIntent.RECORD_PAYMENT or "chuka" in request.text.lower() or "chukta" in request.text.lower()) and target_cust and validated_transactions:
                first_amt = validated_transactions[0].total_amount
                settlement_dict = settle_customer_debt(existing, target_cust, first_amt)
                debt_settle = DebtSettlement(**settlement_dict)
                validated_transactions = []  # Do not create a new row! Update in-place.

            needs_speak = bool(clarification or (missing_info and len(missing_info) > 0))

            return AssistantProcessResponse(
                intent=intent,
                language=data.get("language", "hi-en"),
                raw_text=request.text,
                transactions=validated_transactions,
                query_result=query_res,
                debt_settlement=debt_settle,
                missing_information=missing_info,
                clarification_question=clarification,
                explanation_hi=data.get("explanation_hi", "Command process kar li gayi hai."),
                should_speak=needs_speak,
                requires_confirmation=data.get("requires_confirmation", True),
                confidence=float(data.get("confidence", 0.95)),
                source="gemini"
            )

        except Exception as e:
            logger.error(f"Gemini API processing failed: {e}. Falling back to rule engine.", exc_info=True)
            fallback_res = process_rule_based_fallback(
                text=request.text,
                conversation_context=request.conversation_context,
                existing_transactions=existing
            )
            fallback_res.source = "rule_engine_fallback"
            return fallback_res

gemini_service = GeminiService()
