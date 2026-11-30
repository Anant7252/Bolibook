import re
import random
from datetime import datetime, timezone
from decimal import Decimal
from typing import Optional, List, Dict, Any, Tuple
from ..schemas.transaction import TransactionBase, TransactionType, PaymentStatus, ItemDetail, TransactionRecord
from ..schemas.assistant import AssistantProcessResponse, AssistantIntent, QueryResult, CorrectionTarget, BillReceipt, CustomerCandidateInfo, DebtSettlement
from .calculation import (
    to_decimal, 
    normalize_customer_name, 
    calculate_customer_balance, 
    calculate_daily_sales, 
    calculate_all_customer_summaries, 
    format_inr,
    find_matching_customers,
    find_matching_customer_details,
    get_customer_latest_transaction_info,
    settle_customer_debt,
    compute_transaction_items_total
)
from .kirana_catalog import match_kirana_item, KIRANA_ITEMS_CATALOG

# Hindi number words mapping
HINDI_NUMBERS = {
    "ek": 1, "do": 2, "teen": 3, "char": 4, "chaar": 4, "paanch": 5, "panch": 5,
    "chhah": 6, "chhe": 6, "saat": 7, "aath": 8, "nau": 9, "das": 10,
    "gyarah": 11, "barah": 12, "pandrah": 15, "bees": 20, "pachees": 25,
    "tees": 30, "chalis": 40, "pachas": 50, "pachaas": 50, "sau": 100,
    "dedh": 1.5, "dhai": 2.5, "adha": 0.5, "aadha": 0.5, "half": 0.5
}

def extract_amount(text: str) -> Optional[Decimal]:
    """Finds numeric amount or rupee amount in text."""
    patterns = [
        r'(?:rs\.?|inr|₹|rupaye|rupayee?|rs)\s*([0-9]+(?:\.[0-9]{1,2})?)',
        r'([0-9]+(?:\.[0-9]{1,2})?)\s*(?:rs\.?|inr|₹|rupaye|rupayee?|rupya|roopaye|kilo|kg)?',
    ]
    for pattern in patterns:
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            val = match.group(1)
            return to_decimal(val)
    return None

def extract_quantities_and_items(text: str) -> List[ItemDetail]:
    """
    Enhanced extraction of grocery items using the Kirana catalog with NO limits on item count:
    Handles any number of items (3, 5, 8, 10+ items) in one spoken sentence.
    1. Pattern: (amount) (ki/ka/ke) (item) e.g. "500 ki chai, 500 ka shakkar, 200 ki dhaniya, 400 ki sabzi, 100 ka tel..."
    2. Pattern: (quantity) (unit) (item) e.g. "2 kilo shakkar, 1 kilo chawal, 2 kilo aata, 1 liter tel, 500 gram daal, 2 packet namak..."
    3. Standalone catalog match: "sugar, chawal, aata, tel, namak, chai, dhaniya..."
    """
    items: List[ItemDetail] = []
    lower = text.lower()
    
    # 1. Price-first pattern: (amount) (ki/ka/ke) (item name) e.g. "500 ki chai, 200 ka shakkar, 400 ki sabzi"
    price_first_pattern = r'\b(\d+)\s*(?:rupaye|rs|₹)?\s*(?:ki|ka|ke)\s+([a-zA-Z\u0900-\u097F]+)'
    price_first_matches = list(re.finditer(price_first_pattern, lower))
    if price_first_matches:
        price_items = []
        for m in price_first_matches:
            amt_val = to_decimal(m.group(1))
            raw_itm = m.group(2).strip()
            # filter out non-item words like 'sale', 'entry', 'jagah'
            if raw_itm in ['sale', 'entry', 'jagah', 'udhaar', 'jama', 'rupaye', 'rs']:
                continue
            cat_match = match_kirana_item(raw_itm)
            display_name = cat_match[1]["display_name"] if cat_match else raw_itm.title()
            price_items.append(ItemDetail(
                name=display_name,
                quantity=Decimal("1"),
                unit=cat_match[1]["default_unit"] if cat_match else "item",
                total_price=amt_val
            ))
        if price_items:
            return price_items
    
    # 2. Quantity & unit pattern: (quantity) (unit) (item name/words)
    # Number can be digits or Hindi/English number words, followed by unit
    # Delimiters: comma, period, 'aur', 'and', 'total', 'liya', 'li', 'diya', next number with unit, or end of string.
    unit_pattern = r'\b(\d+(?:\.\d+)?|ek|do|teen|chaar|paanch|chhah|saat|aath|nau|das|aadha|paav|one|two|three|four|five|six|seven|eight|nine|ten)\s*(kilo|kg|gm|gram|liter|litre|l|packet|pkt|bori|dabba|piece|pc|darjan)\s+([a-zA-Z\u0900-\u097F\s]+?)(?=(?:[\,]|[\.]|\b(?:aur|and|total|ke|ka|ki|rs|rupaye|₹|liya|li|diya|diye|chahiye)\b|\d+\s*(?:kilo|kg|gm|gram|liter|litre|l|packet|pkt|bori|dabba|piece|pc|darjan)|$))'
    matches = list(re.finditer(unit_pattern, lower))
    
    if matches:
        for m in matches:
            q_raw, unit, raw_name = m.groups()
            qty = None
            if q_raw.isdigit():
                qty = Decimal(q_raw)
            elif q_raw.lower() in HINDI_NUMBERS:
                qty = Decimal(str(HINDI_NUMBERS[q_raw.lower()]))

            cleaned_name = raw_name.strip()
            if not cleaned_name:
                continue

            # Check against kirana catalog
            cat_match = match_kirana_item(cleaned_name)
            display_name = cat_match[1]["display_name"] if cat_match else cleaned_name.title()
            typical_rate = cat_match[1]["typical_price_per_unit"] if cat_match else None

            # Check if individual price is mentioned near the item (e.g. "50 rupaye ki")
            price_near = re.search(r'([0-9]+)\s*(?:rupaye|rs|₹)', lower[m.end():m.end() + 25])
            item_total = to_decimal(price_near.group(1)) if price_near else None

            items.append(ItemDetail(
                name=display_name,
                quantity=qty or Decimal("1"),
                unit=unit.lower(),
                unit_price=typical_rate if not item_total and qty else None,
                total_price=item_total
            ))

        if items:
            return items

    # 3. If no quantities found with units, check standalone kirana item keywords
    for cat_key, cat_val in KIRANA_ITEMS_CATALOG.items():
        for alias in cat_val["aliases"]:
            if re.search(r'\b' + re.escape(alias) + r'\b', lower):
                # Check if there is a number before it (e.g. "2 sugar" or "2 shakkar")
                num_match = re.search(r'([0-9]+)\s*' + re.escape(alias), lower)
                qty = Decimal(num_match.group(1)) if num_match else Decimal("1")
                items.append(ItemDetail(
                    name=cat_val["display_name"],
                    quantity=qty,
                    unit=cat_val["default_unit"],
                    unit_price=cat_val["typical_price_per_unit"]
                ))
                break

    return items

def process_rule_based_fallback(
    text: str,
    conversation_context: Optional[Dict[str, Any]] = None,
    existing_transactions: Optional[List[TransactionRecord]] = None
) -> AssistantProcessResponse:
    """
    Intelligent Kirana rule-based parser handling:
    1. Multi-customer disambiguation (e.g. Ramesh -> Ramesh Kumar vs Ramesh Sahu)
    2. Digital bill/receipt calculation for grocery items
    3. Hindi/Hinglish/English Kirana item catalog mapping
    4. Udhaar, Jama, Sales, and Conversational follow-ups
    """
    raw_text = text.strip()
    lower = raw_text.lower()
    ctx = conversation_context or {}
    transactions_db = existing_transactions or []

    # -------------------------------------------------------------
    # CONVERSATIONAL CONTEXT: Follow-up customer selection
    # If previous question was "Which Ramesh?" or "Which Aarti?" and user specifies "Ramesh Sahu" or "Aarti Kumar"
    # -------------------------------------------------------------
    candidates = ctx.get("customer_candidates") or []
    for cand in candidates:
        if cand.lower() in lower:
            # If user was in the middle of creating a transaction or debt settlement
            if ctx.get("pending_draft"):
                draft = dict(ctx["pending_draft"])
                draft["customer_name"] = cand
                tx = TransactionBase(**draft)
                # Check if it was debt settlement
                if tx.transaction_type == TransactionType.JAMA and ("chuka" in str(tx.notes).lower() or "chukta" in str(tx.notes).lower()):
                    settlement_dict = settle_customer_debt(transactions_db, cand, tx.total_amount)
                    debt_settle = DebtSettlement(**settlement_dict)
                    return AssistantProcessResponse(
                        intent=AssistantIntent.RECORD_PAYMENT,
                        raw_text=raw_text,
                        transactions=[],
                        debt_settlement=debt_settle,
                        explanation_hi=f"{cand} ka {format_inr(tx.total_amount)} chukta kiya gaya. Usi row mein hisaab update ho gaya hai.",
                        should_speak=False,
                        requires_confirmation=True,
                        source="rule_engine"
                    )
                return AssistantProcessResponse(
                    intent=AssistantIntent.CREATE_TRANSACTION,
                    raw_text=raw_text,
                    transactions=[tx],
                    explanation_hi=f"{cand} ke account mein {format_inr(tx.total_amount)} add kiya jayega. Kripya confirm karein.",
                    should_speak=False,
                    requires_confirmation=True,
                    source="rule_engine"
                )

            # Otherwise, user was querying customer balance
            u, j, out = calculate_customer_balance(transactions_db, cand)
            latest_info = get_customer_latest_transaction_info(transactions_db, cand)
            
            status_text = f"₹{abs(out)} advance jama hai" if out < 0 else f"{format_inr(out)} udhaar baaki hai"
            if out == Decimal("0.00"):
                status_text = "koi udhaar baaki nahi hai (hisaab barabar hai)"

            date_text = f" (Aakhri hisaab {latest_info['date']} ko {latest_info['amount_formatted']} ka tha)" if latest_info else ""
            
            return AssistantProcessResponse(
                intent=AssistantIntent.QUERY_CUSTOMER_BALANCE,
                raw_text=raw_text,
                query_result=QueryResult(
                    query_type="customer_balance",
                    target_name=cand,
                    amount=out,
                    latest_transaction_date=latest_info["date"] if latest_info else None,
                    display_message=f"{cand} ka total udhaar: {status_text}{date_text}."
                ),
                explanation_hi=f"{cand} ka {status_text}{date_text}.",
                should_speak=False,
                requires_confirmation=False,
                source="rule_engine"
            )

    # Follow-up answering a pending draft missing amount (e.g. "100 rupaye")
    pending_draft = ctx.get("pending_draft")
    last_customer = ctx.get("last_customer")
    
    if pending_draft and ("rupaye" in lower or "rs" in lower or "₹" in lower or lower.isdigit()):
        amt_match = re.search(r'([0-9]+)', lower)
        if amt_match:
            amount = to_decimal(amt_match.group(1))
            pending_draft_copy = dict(pending_draft)
            pending_draft_copy["total_amount"] = amount
            if pending_draft_copy.get("items"):
                for itm in pending_draft_copy["items"]:
                    if not itm.get("total_price"):
                        itm["total_price"] = amount
            
            tx = TransactionBase(**pending_draft_copy)
            cust_display = tx.customer_name or "Walk-in"
            return AssistantProcessResponse(
                intent=AssistantIntent.CREATE_TRANSACTION,
                raw_text=raw_text,
                transactions=[tx],
                missing_information=[],
                clarification_question=None,
                explanation_hi=f"{cust_display} ke liye {format_inr(amount)} ka record banaya gaya hai. Kripya confirm karein.",
                requires_confirmation=True,
                source="rule_engine"
            )

    # Follow-up "Usne 200 de diye"
    if ("usne" in lower or "unhone" in lower) and last_customer:
        amt_match = re.search(r'([0-9]+)', lower)
        if amt_match:
            amt = to_decimal(amt_match.group(1))
            tx = TransactionBase(
                customer_name=last_customer,
                transaction_type=TransactionType.JAMA,
                total_amount=amt,
                payment_status=PaymentStatus.PAID,
                notes="Payment received via follow-up"
            )
            return AssistantProcessResponse(
                intent=AssistantIntent.RECORD_PAYMENT,
                raw_text=raw_text,
                transactions=[tx],
                missing_information=[],
                clarification_question=None,
                explanation_hi=f"{last_customer} se {format_inr(amt)} jama record kiya jayega. Kripya confirm karein.",
                requires_confirmation=True,
                source="rule_engine"
            )

    # -------------------------------------------------------------
    # BILL CALCULATION & DIGITAL RECEIPT
    # "Calculate the total bill for 2 kg sugar, 1 liter oil..."
    # "Calculate total bill for the items"
    # "Receipt banao..."
    # -------------------------------------------------------------
    if "calculate" in lower or "total bill" in lower or "receipt" in lower or "parchi" in lower or "bill banao" in lower:
        items = extract_quantities_and_items(raw_text)
        subtotal = Decimal("0.00")
        
        # Calculate subtotal using rate * qty or explicit price
        for itm in items:
            if itm.total_price:
                subtotal += to_decimal(itm.total_price)
            elif itm.quantity and itm.unit_price:
                itm.total_price = (itm.quantity * itm.unit_price).quantize(Decimal("0.01"))
                subtotal += itm.total_price
            elif itm.quantity:
                # default typical rate fallback
                cat_match = match_kirana_item(itm.name)
                rate = cat_match[1]["typical_price_per_unit"] if cat_match else Decimal("50.00")
                itm.unit_price = rate
                itm.total_price = (itm.quantity * rate).quantize(Decimal("0.01"))
                subtotal += itm.total_price

        # Check customer name if present in text (e.g. "Ramesh ka bill")
        cust_m = re.search(r'([a-zA-Z\u0900-\u097F]+)\s+(?:ka|ki|ke)\s+bill', lower)
        cust_name = normalize_customer_name(cust_m.group(1)) if cust_m else None

        receipt_no = f"RCP-{random.randint(1000, 9999)}"
        receipt = BillReceipt(
            receipt_no=receipt_no,
            customer_name=cust_name,
            items=items,
            subtotal=subtotal,
            total_amount=subtotal,
            created_at=datetime.now(timezone.utc).strftime("%d %b %Y, %I:%M %p")
        )

        item_names_str = ", ".join([f"{i.name} ({i.quantity or 1} {i.unit or ''})" for i in items]) if items else "Kirana Items"
        return AssistantProcessResponse(
            intent=AssistantIntent.CALCULATE_BILL,
            raw_text=raw_text,
            bill_receipt=receipt,
            explanation_hi=f"कुल बिल {format_inr(subtotal)} हुआ है। सामान: {item_names_str}। डिजिटल रसीद तैयार है।",
            requires_confirmation=False,
            source="rule_engine"
        )

    # -------------------------------------------------------------
    # CUSTOMER DEBT QUERY & DISAMBIGUATION:
    # "How much debt does Ramesh have?"
    # "Ramesh ka total udhaar kitna hai?"
    # -------------------------------------------------------------
    debt_query_match = re.search(r'(?:how\s+much\s+debt\s+does\s+([a-zA-Z\u0900-\u097F]+)\s+have|([a-zA-Z\u0900-\u097F]+)\s+(?:ka|ki|ke)\s+(?:total\s+)?(?:udhaar|debt|balance)\s+kitna\s+hai)', lower)
    if debt_query_match:
        q_cust = debt_query_match.group(1) or debt_query_match.group(2)
        matches = find_matching_customers(transactions_db, q_cust)

        # CASE: Multiple Customers with same name (e.g. Aarti vs Aarti Kumar or Ramesh Kumar vs Ramesh Sahu)
        if len(matches) > 1:
            details_list = find_matching_customer_details(transactions_db, q_cust)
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
            question = f"Aapke ledger me '{q_cust.title()}' naam ke {len(matches)} grahak hain: {', '.join(names_with_ids)}। Kiska hisaab dekhna chahte hain?"
            return AssistantProcessResponse(
                intent=AssistantIntent.QUERY_CUSTOMER_BALANCE,
                raw_text=raw_text,
                customer_candidates=matches,
                customer_candidates_details=candidate_infos,
                clarification_question=question,
                explanation_hi=f"'{q_cust.title()}' naam ke {len(matches)} grahak hain: {', '.join(names_with_ids)}। Kripya chunein.",
                should_speak=True,  # Speak ONLY when asking clarification question!
                requires_confirmation=False,
                source="rule_engine"
            )

        # CASE: Exactly 1 customer or new customer
        target_cust = matches[0] if matches else normalize_customer_name(q_cust)
        u, j, out = calculate_customer_balance(transactions_db, target_cust)
        latest_info = get_customer_latest_transaction_info(transactions_db, target_cust)
        
        status_text = f"₹{abs(out)} advance jama hai" if out < 0 else f"{format_inr(out)} udhaar baaki hai"
        if out == Decimal("0.00"):
            status_text = "koi udhaar baaki nahi hai (hisaab barabar hai)"

        date_text = f" (Aakhri hisaab {latest_info['date']} ko {latest_info['amount_formatted']} ka tha)" if latest_info else ""

        return AssistantProcessResponse(
            intent=AssistantIntent.QUERY_CUSTOMER_BALANCE,
            raw_text=raw_text,
            query_result=QueryResult(
                query_type="customer_balance",
                target_name=target_cust,
                amount=out,
                latest_transaction_date=latest_info["date"] if latest_info else None,
                display_message=f"{target_cust} ka total udhaar: {status_text}{date_text}."
            ),
            explanation_hi=f"{target_cust} ka {status_text}{date_text}.",
            requires_confirmation=False,
            source="rule_engine"
        )

    # Daily sales query
    if "kitni sale" in lower or "sale kitni" in lower or "aaj ki sale" in lower:
        sales = calculate_daily_sales(transactions_db)
        return AssistantProcessResponse(
            intent=AssistantIntent.QUERY_DAILY_SALES,
            raw_text=raw_text,
            query_result=QueryResult(
                query_type="daily_sales",
                amount=sales,
                display_message=f"Aaj ki total sale: {format_inr(sales)}"
            ),
            explanation_hi=f"Aaj abhi tak total {format_inr(sales)} ki sale hui hai.",
            requires_confirmation=False,
            source="rule_engine"
        )

    # Highest udhaar query
    if "sabse zyada udhaar" in lower or "highest udhaar" in lower:
        summaries = calculate_all_customer_summaries(transactions_db)
        if not summaries:
            return AssistantProcessResponse(
                intent=AssistantIntent.QUERY_CUSTOMER_BALANCE,
                raw_text=raw_text,
                explanation_hi="Abhi tak kisi bhi customer ka koi udhaar record nahi hai.",
                requires_confirmation=False,
                source="rule_engine"
            )
        highest = max(summaries.values(), key=lambda x: x.outstanding_balance)
        return AssistantProcessResponse(
            intent=AssistantIntent.QUERY_CUSTOMER_BALANCE,
            raw_text=raw_text,
            query_result=QueryResult(
                query_type="highest_udhaar",
                target_name=highest.customer_name,
                amount=highest.outstanding_balance,
                display_message=f"Sabse zyada udhaar {highest.customer_name} ka hai: {format_inr(highest.outstanding_balance)}"
            ),
            explanation_hi=f"Sabse zyada udhaar {highest.customer_name} ka hai: {format_inr(highest.outstanding_balance)}.",
            requires_confirmation=False,
            source="rule_engine"
        )

    # -------------------------------------------------------------
    # CORRECTION / UPDATE / DELETE
    # "Pichli entry mein 500 ki jagah 700 kar do"
    # -------------------------------------------------------------
    if "jagah" in lower or "badal do" in lower or ("kar do" in lower and ("entry" in lower or "pichli" in lower)):
        m = re.search(r'([0-9]+)\s+ki\s+jagah\s+([0-9]+)', lower)
        if m:
            old_amt = to_decimal(m.group(1))
            new_amt = to_decimal(m.group(2))
            matches = [tx for tx in transactions_db if to_decimal(tx.total_amount) == old_amt]
            if len(matches) == 1:
                target = matches[0]
                return AssistantProcessResponse(
                    intent=AssistantIntent.UPDATE_TRANSACTION,
                    raw_text=raw_text,
                    correction=CorrectionTarget(
                        action="update",
                        target_id=target.id,
                        target_customer=target.customer_name,
                        new_amount=new_amt,
                        is_ambiguous=False,
                        candidates=[target]
                    ),
                    explanation_hi=f"{target.customer_name or 'Entry'} ki {format_inr(old_amt)} wali entry ko {format_inr(new_amt)} kiya jayega. Kripya confirm karein.",
                    requires_confirmation=True,
                    source="rule_engine"
                )
            elif len(matches) > 1:
                return AssistantProcessResponse(
                    intent=AssistantIntent.UPDATE_TRANSACTION,
                    raw_text=raw_text,
                    correction=CorrectionTarget(
                        action="update",
                        new_amount=new_amt,
                        is_ambiguous=True,
                        candidates=matches
                    ),
                    clarification_question=f"{format_inr(old_amt)} ki {len(matches)} entries hain. Aap kiska amount badalna chahte hain?",
                    explanation_hi=f"Kripya batayein kis entry ko {format_inr(new_amt)} karna hai.",
                    requires_confirmation=True,
                    source="rule_engine"
                )

    # Delete entry
    if "delete" in lower or "hata do" in lower or "hatao" in lower:
        m = re.search(r'([a-zA-Z\u0900-\u097F]+)\s+ki\s+(?:last\s+)?entry', lower)
        target_cust = normalize_customer_name(m.group(1)) if m else None
        candidates = [tx for tx in transactions_db if (not target_cust or normalize_customer_name(tx.customer_name) == target_cust)]
        if candidates:
            last_tx = candidates[-1]
            return AssistantProcessResponse(
                intent=AssistantIntent.DELETE_TRANSACTION,
                raw_text=raw_text,
                correction=CorrectionTarget(
                    action="delete",
                    target_id=last_tx.id,
                    target_customer=last_tx.customer_name,
                    is_ambiguous=False,
                    candidates=[last_tx]
                ),
                explanation_hi=f"{last_tx.customer_name or 'Entry'} ki {format_inr(last_tx.total_amount)} wali entry delete ki jayegi. Kripya confirm karein.",
                requires_confirmation=True,
                source="rule_engine"
            )

    # -------------------------------------------------------------
    # AMBIGUITY: "Ramesh ko 500 diye"
    # -------------------------------------------------------------
    if re.search(r'([a-zA-Z\u0900-\u097F]+)\s+ko\s+([0-9]+)\s*(?:rupaye\s*)?(?:diye|de\s*diye)', lower) and "udhaar" not in lower and "samaan" not in lower:
        m = re.search(r'([a-zA-Z\u0900-\u097F]+)\s+ko\s+([0-9]+)', lower)
        if m:
            cust = normalize_customer_name(m.group(1))
            amt = to_decimal(m.group(2))
            return AssistantProcessResponse(
                intent=AssistantIntent.UNKNOWN_INTENT,
                raw_text=raw_text,
                missing_information=["transaction_nature"],
                clarification_question=f"Kya aapne {cust} ko {format_inr(amt)} udhaar diya ya {cust} se payment receive ki?",
                explanation_hi=f"Transaction clear nahi hai: Kya aapne {cust} ko udhaar diya ya payment receive ki?",
                requires_confirmation=True,
                confidence=0.5,
                source="rule_engine"
            )

    # -------------------------------------------------------------
    # MULTI-TRANSACTION IN ONE SENTENCE
    # -------------------------------------------------------------
    if " aur " in lower and ("udhaar" in lower or "jama" in lower or "cash" in lower):
        parts = lower.split(" aur ")
        tx_list = []
        for part in parts:
            part_clean = part.strip()
            cust_m = re.search(r'([a-zA-Z\u0900-\u097F]+)\s+ne', part_clean)
            amt_m = re.search(r'([0-9]+)', part_clean)
            if cust_m and amt_m:
                cust_name = normalize_customer_name(cust_m.group(1))
                amt = to_decimal(amt_m.group(1))
                stat = PaymentStatus.UNPAID if "udhaar" in part_clean else PaymentStatus.PAID
                tx_type = TransactionType.UDHAAR if "udhaar" in part_clean else TransactionType.JAMA
                tx_list.append(TransactionBase(
                    customer_name=cust_name,
                    transaction_type=tx_type,
                    total_amount=amt,
                    payment_status=stat,
                    notes=part_clean
                ))
        if len(tx_list) >= 2:
            expl_parts = [f"{t.customer_name}: {format_inr(t.total_amount)} ({t.transaction_type.value})" for t in tx_list]
            return AssistantProcessResponse(
                intent=AssistantIntent.CREATE_TRANSACTION,
                raw_text=raw_text,
                transactions=tx_list,
                explanation_hi=f"2 transactions detect hue: {', '.join(expl_parts)}. Kripya confirm karein.",
                requires_confirmation=True,
                source="rule_engine"
            )

    # -------------------------------------------------------------
    # PARTIAL PAYMENT WITH PURCHASE (SPLIT UDHAAR / PARTIAL CASH):
    # e.g. "Ramesh ne 500 rupped udhaar dediya hai jisme se 250 ruppe usne de diye hai ar 250 udharr hai"
    # "Ramesh ne 500 ka samaan liya aur 200 rupaye de diye"
    # "Ramesh ko 500 ka udhaar diya jisme se 250 usne de diye"
    # Single-row model: total_amount=500, paid_amount=250, status=partial, remaining=250
    # -------------------------------------------------------------
    partial_pattern = r'(?:user|customer|grahak)?\s*([a-zA-Z\u0900-\u097F]+)\s+(?:ne|ko|se)?.*?\b(\d+)\s*(?:rupaye|rupped|ruppe|rs|₹)?.*?(?:jisme\s*se|jisme|aur|par|lekin|,)\s*(\d+)\s*(?:rupaye|rupped|ruppe|rs|₹)?.*?(?:de\s*diye|jama|cash|diye)'
    m_split = re.search(partial_pattern, lower)
    if m_split:
        raw_c = m_split.group(1).strip()
        cust = normalize_customer_name(raw_c)
        purchase_amt = to_decimal(m_split.group(2))
        paid_amt = to_decimal(m_split.group(3))
        rem_amt = purchase_amt - paid_amt
        
        items = extract_quantities_and_items(raw_text)
        
        tx = TransactionBase(
            customer_name=cust,
            transaction_type=TransactionType.UDHAAR,
            items=items if items else [ItemDetail(name="Kirana Items", total_price=purchase_amt)],
            total_amount=purchase_amt,
            paid_amount=paid_amt,
            payment_status=PaymentStatus.PARTIAL,
            notes=f"₹{purchase_amt} कुल, ₹{paid_amt} नकद जमा, ₹{rem_amt} बाकी उधार"
        )
        
        # Check customer disambiguation
        matches = find_matching_customers(transactions_db, cust)
        if len(matches) > 1:
            details_list = find_matching_customer_details(transactions_db, cust)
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
            question = f"Aapke ledger mein '{cust}' naam ke {len(matches)} grahak hain: {', '.join(names_with_ids)}। Kiske khate mein jodna hai?"
            return AssistantProcessResponse(
                intent=AssistantIntent.CREATE_TRANSACTION,
                raw_text=raw_text,
                transactions=[tx],
                customer_candidates=matches,
                customer_candidates_details=candidate_infos,
                clarification_question=question,
                explanation_hi=f"'{cust}' naam ke {len(matches)} grahak hain: {', '.join(names_with_ids)}। Kripya chunein.",
                should_speak=True,
                requires_confirmation=True,
                source="rule_engine"
            )

        return AssistantProcessResponse(
            intent=AssistantIntent.CREATE_TRANSACTION,
            raw_text=raw_text,
            transactions=[tx],
            explanation_hi=f"{cust} ke ₹{purchase_amt} ke hisaab mein se ₹{paid_amt} जमा और ₹{rem_amt} बाकी उधार दर्ज किया जाएगा। Kripya confirm karein.",
            requires_confirmation=True,
            source="rule_engine"
        )

    # -------------------------------------------------------------
    # MISSING PRICE DETECTION:
    # "Ramesh ne 2 kilo shakkar li" or "Ramesh ne sabzi li"
    # -------------------------------------------------------------
    has_customer = re.search(r'([a-zA-Z\u0900-\u097F]+)\s+(?:ne|ko|se)', lower)
    items_detected = extract_quantities_and_items(raw_text)
    
    if has_customer and items_detected and not any(i.total_price for i in items_detected):
        # Check if amount is actually present in text
        all_nums = re.findall(r'\b[0-9]+\b', lower)
        qty_nums = [str(int(i.quantity)) for i in items_detected if i.quantity]
        # If numbers present are only quantities
        if len(all_nums) <= len(qty_nums):
            cust = normalize_customer_name(has_customer.group(1))
            itm_name = items_detected[0].name
            return AssistantProcessResponse(
                intent=AssistantIntent.CREATE_TRANSACTION,
                raw_text=raw_text,
                transactions=[],
                missing_information=["total_amount"],
                clarification_question=f"{itm_name} ka total price kitna hua?",
                explanation_hi=f"{cust} ne {itm_name} liya, par amount bataya nahi gaya.",
                requires_confirmation=True,
                source="rule_engine"
            )

    # -------------------------------------------------------------
    # RATE CALCULATION:
    # "Ramesh ne 2 kilo shakkar li, 50 rupaye kilo" -> 2 x 50 = 100
    # -------------------------------------------------------------
    m_rate = re.search(r'([0-9]+)\s*(?:kilo|kg)\s+([a-zA-Z\u0900-\u097F]+).*?([0-9]+)\s*rupaye\s*(?:kilo|kg|rate)', lower)
    if m_rate:
        qty = Decimal(m_rate.group(1))
        raw_itm = m_rate.group(2)
        cat_match = match_kirana_item(raw_itm)
        itm_name = cat_match[1]["display_name"] if cat_match else raw_itm.title()
        rate = to_decimal(m_rate.group(3))
        total = qty * rate
        cust_m = re.search(r'([a-zA-Z\u0900-\u097F]+)\s+ne', lower)
        cust = normalize_customer_name(cust_m.group(1)) if cust_m else None
        tx = TransactionBase(
            customer_name=cust,
            transaction_type=TransactionType.UDHAAR if cust else TransactionType.SALE,
            items=[ItemDetail(name=itm_name, quantity=qty, unit="kg", unit_price=rate, total_price=total)],
            total_amount=total,
            payment_status=PaymentStatus.UNPAID if cust else PaymentStatus.PAID
        )
        return AssistantProcessResponse(
            intent=AssistantIntent.CREATE_TRANSACTION,
            raw_text=raw_text,
            transactions=[tx],
            explanation_hi=f"{cust or 'Grahak'}: {qty} kg {itm_name} @ {format_inr(rate)}/kg = {format_inr(total)}. Kripya confirm karein.",
            requires_confirmation=True,
            source="rule_engine"
        )

    # -------------------------------------------------------------
    # UDHAAR (CREDIT GIVEN) / GROCERY PURCHASE:
    # "Ramesh ne 500 rupaye ka samaan udhaar liya"
    # "Aarti ne ₹5 ki chai li"
    # "user Ramesh ne ₹500 ki chai li, ₹500 ka shakkar liya, ₹200 ki dhaniya li, ₹400 ki sabzi li"
    # -------------------------------------------------------------
    if ("udhaar" in lower or ("ne" in lower and ("liya" in lower or "li" in lower or "hue" in lower or "samaan" in lower))) and not any(k in lower for k in ["chuka", "chukta", "bhar", "wapas"]):
        cust_m = re.search(r'(?:user|customer|grahak)?\s*([a-zA-Z\u0900-\u097F]+)\s+(?:ne|ko)', lower)
        if cust_m:
            raw_c = cust_m.group(1).strip()
            if raw_c.lower() in ["user", "customer", "grahak"]:
                m_after = re.search(r'(?:user|customer|grahak)\s+([a-zA-Z\u0900-\u097F]+(?:\s+[a-zA-Z\u0900-\u097F]+)?)\s+(?:ne|ko)', lower)
                if m_after:
                    raw_c = m_after.group(1).strip()
            # Check if any known customer full name appears in text
            known_matched = [t.customer_name for t in transactions_db if t.customer_name and t.customer_name.lower() in lower]
            if known_matched:
                known_matched.sort(key=len, reverse=True)
                cust = normalize_customer_name(known_matched[0])
            else:
                cust = normalize_customer_name(raw_c)
            items = extract_quantities_and_items(raw_text)
            
            # Check if items have individual prices (e.g. 500 ki chai, 500 ka shakkar, 200 ki dhaniya, 400 ki sabzi)
            items_total = sum([to_decimal(i.total_price) for i in items if i.total_price])
            if items_total > Decimal("0.00"):
                total_amt = items_total
            else:
                tot_m = re.search(r'total\s*([0-9]+)', lower)
                if tot_m:
                    total_amt = to_decimal(tot_m.group(1))
                else:
                    rup_m = re.search(r'([0-9]+)\s*(?:rupaye|rs|₹)', lower)
                    if rup_m:
                        total_amt = to_decimal(rup_m.group(1))
                    else:
                        all_nums = [int(n) for n in re.findall(r'\b[0-9]+\b', lower)]
                        total_amt = to_decimal(max(all_nums)) if all_nums else Decimal("0.00")

            tx = TransactionBase(
                customer_name=cust,
                transaction_type=TransactionType.UDHAAR,
                items=items if items else [ItemDetail(name="Kirana Items", total_price=total_amt)],
                total_amount=total_amt,
                payment_status=PaymentStatus.UNPAID,
                notes=raw_text
            )

            # Customer Disambiguation: If multiple customers match 'Aarti' or 'Ramesh'
            matches = find_matching_customers(transactions_db, cust)
            if len(matches) > 1:
                details_list = find_matching_customer_details(transactions_db, cust)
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
                question = f"Aapke ledger mein '{cust}' naam ke {len(matches)} grahak hain: {', '.join(names_with_ids)}। Kiske khate mein jodna hai?"
                return AssistantProcessResponse(
                    intent=AssistantIntent.CREATE_TRANSACTION,
                    raw_text=raw_text,
                    transactions=[tx],
                    customer_candidates=matches,
                    customer_candidates_details=candidate_infos,
                    clarification_question=question,
                    explanation_hi=f"'{cust}' naam ke {len(matches)} grahak hain: {', '.join(names_with_ids)}। Kripya chunein.",
                    should_speak=True,  # Speak because we need user to clarify customer!
                    requires_confirmation=True,
                    source="rule_engine"
                )

            return AssistantProcessResponse(
                intent=AssistantIntent.CREATE_TRANSACTION,
                raw_text=raw_text,
                transactions=[tx],
                explanation_hi=f"{cust} ke account mein {format_inr(total_amt)} udhaar add kiya jayega. Kripya confirm karein.",
                should_speak=False,
                requires_confirmation=True,
                source="rule_engine"
            )

    # -------------------------------------------------------------
    # DEBT SETTLEMENT (CHUKTA / PAID THE BILL):
    # e.g. "Aarti ne apne udhaar ke 500 chuka rahi hai"
    # "Aarti ne 500 chukaye" / "Ramesh ne udhaar chukta kiya"
    # -------------------------------------------------------------
    if "chuka" in lower or "chukta" in lower or "bhar" in lower or "udhaar jama" in lower or "hisaab barabar" in lower:
        cust_m = re.search(r'(?:user|customer|grahak)?\s*([a-zA-Z\u0900-\u097F]+)\s+(?:ne|se)', lower)
        amt_m = re.search(r'([0-9]+)', lower)
        if cust_m and amt_m:
            raw_c = cust_m.group(1).strip()
            if raw_c.lower() in ["user", "customer", "grahak"]:
                m_after = re.search(r'(?:user|customer|grahak)\s+([a-zA-Z\u0900-\u097F]+(?:\s+[a-zA-Z\u0900-\u097F]+)?)\s+(?:ne|se)', lower)
                if m_after:
                    raw_c = m_after.group(1).strip()
            # Check if any known customer full name appears in text
            known_matched = [t.customer_name for t in transactions_db if t.customer_name and t.customer_name.lower() in lower]
            if known_matched:
                known_matched.sort(key=len, reverse=True)
                cust = normalize_customer_name(known_matched[0])
            else:
                cust = normalize_customer_name(raw_c)
            # Check pattern: (paid_amt) ... (out_of_total_amt) e.g. "250 diye, chukta kiye, 500 udhaar mein se"
            partial_of_total_m = re.search(r'([0-9]+)\s*(?:rupaye|rs|₹)?\s*(?:diye|jama|chukta|chuka).*?([0-9]+)\s*(?:rupaye|rs|₹)?\s*(?:udhaar|mein\s*se|me\s*se)', lower)
            if partial_of_total_m:
                amt = to_decimal(partial_of_total_m.group(1))
                target_udhaar_amt = to_decimal(partial_of_total_m.group(2))
            else:
                amt = to_decimal(amt_m.group(1))
                target_udhaar_amt = None

            matches = find_matching_customers(transactions_db, cust)
            if len(matches) > 1:
                details_list = find_matching_customer_details(transactions_db, cust)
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
                question = f"Aapke ledger mein '{cust}' naam ke {len(matches)} grahak hain: {', '.join(names_with_ids)}। Kis grahak ne udhaar chukaya?"
                tx_draft = TransactionBase(
                    customer_name=cust,
                    transaction_type=TransactionType.JAMA,
                    total_amount=amt,
                    payment_status=PaymentStatus.PAID,
                    notes=f"Udhaar chukta payment ({format_inr(amt)})"
                )
                return AssistantProcessResponse(
                    intent=AssistantIntent.RECORD_PAYMENT,
                    raw_text=raw_text,
                    transactions=[tx_draft],
                    customer_candidates=matches,
                    customer_candidates_details=candidate_infos,
                    clarification_question=question,
                    explanation_hi=f"'{cust}' naam ke {len(matches)} grahak hain: {', '.join(names_with_ids)}। Kripya chunein.",
                    should_speak=True,  # Speak because we need user clarification!
                    requires_confirmation=True,
                    source="rule_engine"
                )

            settlement_dict = settle_customer_debt(transactions_db, cust, amt, target_udhaar_filter=target_udhaar_amt)
            debt_settle = DebtSettlement(**settlement_dict)
            
            if debt_settle.fully_settled:
                expl = f"{cust} ka {format_inr(amt)} pura udhaar chukta ho gaya. Row mein 'Paid' mark ho gaya hai."
            else:
                expl = f"{cust} ne {format_inr(amt)} diye. Usi row mein {format_inr(amt)} jama aur baaki {format_inr(debt_settle.remaining_balance)} update ho gaya hai."

            return AssistantProcessResponse(
                intent=AssistantIntent.RECORD_PAYMENT,
                raw_text=raw_text,
                transactions=[],  # DO NOT CREATE A NEW ROW! Update existing row in-place.
                debt_settlement=debt_settle,
                explanation_hi=expl,
                should_speak=False,
                requires_confirmation=True,
                source="rule_engine"
            )

    # -------------------------------------------------------------
    # JAMA (PAYMENT RECEIVED):
    # "Suresh se aaj 1000 rupaye jama mile"
    # -------------------------------------------------------------
    if "jama" in lower or "payment receive" in lower or "paise mile" in lower or "de diye" in lower:
        cust_m = re.search(r'([a-zA-Z\u0900-\u097F]+)\s+(?:se|ne)', lower)
        amt_m = re.search(r'([0-9]+)', lower)
        if amt_m:
            amt = to_decimal(amt_m.group(1))
            cust = normalize_customer_name(cust_m.group(1)) if cust_m else "Customer"
            tx = TransactionBase(
                customer_name=cust,
                transaction_type=TransactionType.JAMA,
                total_amount=amt,
                payment_status=PaymentStatus.PAID,
                notes=raw_text
            )
            return AssistantProcessResponse(
                intent=AssistantIntent.RECORD_PAYMENT,
                raw_text=raw_text,
                transactions=[tx],
                explanation_hi=f"{cust} se {format_inr(amt)} jama (payment) record kiya jayega. Kripya confirm karein.",
                requires_confirmation=True,
                source="rule_engine"
            )

    # -------------------------------------------------------------
    # GENERAL CASH SALE:
    # "Aaj 3500 rupaye ki sale hui"
    # -------------------------------------------------------------
    if "sale" in lower or "bikri" in lower or "cash sale" in lower:
        amt_m = re.search(r'([0-9]+)', lower)
        if amt_m:
            amt = to_decimal(amt_m.group(1))
            tx = TransactionBase(
                customer_name=None,
                transaction_type=TransactionType.SALE,
                items=[ItemDetail(name="Cash Sale", total_price=amt)],
                total_amount=amt,
                payment_status=PaymentStatus.PAID,
                notes="Daily Cash Sale"
            )
            return AssistantProcessResponse(
                intent=AssistantIntent.CREATE_TRANSACTION,
                raw_text=raw_text,
                transactions=[tx],
                explanation_hi=f"Aaj ki sale mein {format_inr(amt)} add kiya jayega. Kripya confirm karein.",
                requires_confirmation=True,
                source="rule_engine"
            )

    # Default / Unknown
    return AssistantProcessResponse(
        intent=AssistantIntent.UNKNOWN_INTENT,
        raw_text=raw_text,
        clarification_question="Kripya saaf bolein, jaise 'Ramesh ne 500 udhaar liya', 'Calculate bill for 2 kg sugar', ya 'Ramesh ka udhaar kitna hai?'.",
        explanation_hi="Command samajh nahi aayi. Kripya dobara bolein.",
        requires_confirmation=False,
        confidence=0.2,
        source="rule_engine"
    )
