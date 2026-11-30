from decimal import Decimal, ROUND_HALF_UP
from typing import List, Dict, Optional, Tuple
from datetime import datetime, date
from ..schemas.transaction import TransactionRecord, TransactionType, CustomerSummary, ItemDetail, PaymentStatus

def to_decimal(val: Optional[float | int | str | Decimal]) -> Decimal:
    """Converts a value safely to Decimal with 2 decimal places."""
    if val is None:
        return Decimal("0.00")
    if isinstance(val, Decimal):
        return val.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    try:
        return Decimal(str(val).strip()).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    except Exception:
        return Decimal("0.00")

def format_inr(amount: Decimal | float | int | str) -> str:
    """
    Formats a number into Indian Rupee style formatting:
    e.g. 1500 -> ₹1,500
         100000 -> ₹1,00,000
         -200 -> -₹200 (Advance)
    """
    dec = to_decimal(amount)
    is_negative = dec < 0
    abs_dec = abs(dec)
    
    # Split into integer and fractional parts
    parts = f"{abs_dec:.2f}".split(".")
    int_part = parts[0]
    frac_part = parts[1]
    
    if len(int_part) <= 3:
        formatted_int = int_part
    else:
        # Last 3 digits
        last_three = int_part[-3:]
        remaining = int_part[:-3]
        # Groups of 2 digits
        groups = []
        while len(remaining) > 2:
            groups.append(remaining[-2:])
            remaining = remaining[:-2]
        if remaining:
            groups.append(remaining)
        groups.reverse()
        formatted_int = ",".join(groups) + "," + last_three

    # If frac is .00, we can omit or keep it clean
    result = f"₹{formatted_int}" if frac_part == "00" else f"₹{formatted_int}.{frac_part}"
    return f"-{result}" if is_negative else result

def normalize_customer_name(name: Optional[str]) -> Optional[str]:
    """Cleans and standardizes customer name while preserving casing and preventing duplicates."""
    if not name:
        return None
    cleaned = " ".join(name.strip().split())
    if not cleaned:
        return None
    # Capitalize each word, e.g. "ramesh kumar" -> "Ramesh Kumar"
    return cleaned.title()

def calculate_item_total(quantity: Optional[Decimal], unit_price: Optional[Decimal]) -> Optional[Decimal]:
    """Computes quantity * unit_price deterministically."""
    if quantity is not None and unit_price is not None:
        return (to_decimal(quantity) * to_decimal(unit_price)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    return None

def compute_transaction_items_total(items: List[ItemDetail], explicit_total: Optional[Decimal] = None) -> Decimal:
    """
    Calculates total amount for a list of items:
    - If each item has calculated/total_price, sum them up.
    - If explicit_total is provided and items don't have individual prices, use explicit_total.
    """
    if explicit_total is not None and explicit_total > 0:
        return to_decimal(explicit_total)

    sum_total = Decimal("0.00")
    has_valid_items = False
    for item in items:
        item_total = item.total_price
        if item_total is None and item.quantity is not None and item.unit_price is not None:
            item_total = calculate_item_total(item.quantity, item.unit_price)
        if item_total is not None:
            sum_total += to_decimal(item_total)
            has_valid_items = True

    return sum_total if has_valid_items else Decimal("0.00")

def calculate_daily_sales(transactions: List[TransactionRecord], target_date: Optional[str] = None) -> Decimal:
    """
    Calculates daily sales: Sum of transactions strictly classified as SALE.
    IMPORTANT: Udhaar and Jama are not added to sales to prevent double counting.
    """
    total_sales = Decimal("0.00")
    today_str = date.today().isoformat()
    check_date = target_date if target_date else today_str

    for tx in transactions:
        if tx.transaction_type == TransactionType.SALE:
            # Check date match if provided
            tx_date_str = str(tx.date or "")
            if not target_date or check_date in tx_date_str or "today" in tx_date_str.lower():
                total_sales += to_decimal(tx.total_amount)
    return total_sales

def calculate_customer_balance(
    transactions: List[TransactionRecord], 
    customer_name: str
) -> Tuple[Decimal, Decimal, Decimal]:
    """
    Calculates for a specific customer:
    Returns (total_udhaar, total_jama, outstanding_balance)
    outstanding_balance = total_udhaar - total_jama.
    Positive: customer owes money (dues pending)
    Negative: customer has advance credit (overpayment)
    Zero: settled
    """
    norm_name = normalize_customer_name(customer_name)
    if not norm_name:
        return Decimal("0.00"), Decimal("0.00"), Decimal("0.00")

    total_udhaar = Decimal("0.00")
    total_jama = Decimal("0.00")

    for tx in transactions:
        tx_customer = normalize_customer_name(tx.customer_name)
        if tx_customer == norm_name:
            if tx.transaction_type == TransactionType.UDHAAR:
                tx_amt = to_decimal(tx.total_amount)
                paid_amt = to_decimal(tx.paid_amount) if (tx.paid_amount is not None and tx.paid_amount > Decimal("0.00")) else (tx_amt if tx.payment_status == PaymentStatus.PAID else Decimal("0.00"))
                total_udhaar += tx_amt
                total_jama += paid_amt
            elif tx.transaction_type == TransactionType.JAMA:
                total_jama += to_decimal(tx.total_amount)

    outstanding = total_udhaar - total_jama
    return total_udhaar, total_jama, outstanding

def calculate_all_customer_summaries(transactions: List[TransactionRecord]) -> Dict[str, CustomerSummary]:
    """Aggregates all unique customers and their financial balances."""
    customers: Dict[str, Dict[str, Any]] = {}

    for tx in transactions:
        norm_name = normalize_customer_name(tx.customer_name)
        if not norm_name:
            continue
        if norm_name not in customers:
            customers[norm_name] = {
                "udhaar": Decimal("0.00"),
                "jama": Decimal("0.00"),
                "count": 0
            }
        customers[norm_name]["count"] += 1
        if tx.transaction_type == TransactionType.UDHAAR:
            tx_amt = to_decimal(tx.total_amount)
            paid_amt = to_decimal(tx.paid_amount) if (tx.paid_amount is not None and tx.paid_amount > Decimal("0.00")) else (tx_amt if tx.payment_status == PaymentStatus.PAID else Decimal("0.00"))
            customers[norm_name]["udhaar"] += tx_amt
            customers[norm_name]["jama"] += paid_amt
        elif tx.transaction_type == TransactionType.JAMA:
            customers[norm_name]["jama"] += to_decimal(tx.total_amount)

    summaries: Dict[str, CustomerSummary] = {}
    for name, data in customers.items():
        udhaar = data["udhaar"]
        jama = data["jama"]
        outstanding = udhaar - jama
        if outstanding > Decimal("0.00"):
            status = "dues_pending"
        elif outstanding < Decimal("0.00"):
            status = "advance_credit"
        else:
            status = "settled"

        summaries[name] = CustomerSummary(
            customer_name=name,
            total_udhaar=udhaar,
            total_jama=jama,
            outstanding_balance=outstanding,
            transaction_count=data["count"],
            status=status
        )
    return summaries

def calculate_dashboard_metrics(transactions: List[TransactionRecord]) -> Dict[str, Any]:
    """
    Computes all 4 key metric cards:
    1. Today's Sales
    2. Udhaar Given Today
    3. Payments Received Today (Jama)
    4. Total Outstanding Udhaar (across all customers)
    """
    today_sales = Decimal("0.00")
    today_udhaar = Decimal("0.00")
    today_jama = Decimal("0.00")

    # Overall totals
    total_all_udhaar = Decimal("0.00")
    total_all_jama = Decimal("0.00")

    for tx in transactions:
        amt = to_decimal(tx.total_amount)
        if tx.transaction_type == TransactionType.SALE:
            today_sales += amt
        elif tx.transaction_type == TransactionType.UDHAAR:
            today_udhaar += amt
            total_all_udhaar += amt
            paid_on_tx = to_decimal(tx.paid_amount) if (tx.paid_amount is not None and tx.paid_amount > Decimal("0.00")) else (amt if tx.payment_status == PaymentStatus.PAID else Decimal("0.00"))
            today_jama += paid_on_tx
            total_all_jama += paid_on_tx
        elif tx.transaction_type == TransactionType.JAMA:
            today_jama += amt
            total_all_jama += amt

    total_outstanding = total_all_udhaar - total_all_jama

    return {
        "today_sales": today_sales,
        "today_sales_formatted": format_inr(today_sales),
        "today_udhaar": today_udhaar,
        "today_udhaar_formatted": format_inr(today_udhaar),
        "today_jama": today_jama,
        "today_jama_formatted": format_inr(today_jama),
        "total_outstanding": total_outstanding,
        "total_outstanding_formatted": format_inr(total_outstanding),
        "total_transactions_count": len(transactions)
    }

def find_matching_customers(transactions: List[TransactionRecord], query_name: str) -> List[str]:
    """
    Finds unique customer names in transactions that match query_name.
    Handles exact, prefix, and partial matching:
    e.g. query 'Ramesh' matches 'Ramesh', 'Ramesh Kumar', 'Ramesh Sahu', 'Ramesh Gupta'.
    """
    clean_q = query_name.strip().lower()
    if not clean_q:
        return []

    unique_names = set()
    for tx in transactions:
        if tx.customer_name and tx.customer_name.strip():
            unique_names.add(normalize_customer_name(tx.customer_name))

    matches = []
    for name in sorted(unique_names):
        lower_name = name.lower()
        # Exact match
        if lower_name == clean_q:
            matches.append(name)
        # Prefix match (e.g. "Ramesh" in "Ramesh Kumar")
        elif lower_name.startswith(clean_q + " "):
            matches.append(name)
        # Word match
        elif clean_q in lower_name.split():
            matches.append(name)

    return matches

def get_customer_latest_transaction_info(
    transactions: List[TransactionRecord], 
    customer_name: str
) -> Optional[Dict[str, Any]]:
    """
    Returns the most recent transaction details (date, amount, type, items) for a customer.
    """
    norm_target = normalize_customer_name(customer_name)
    if not norm_target:
        return None

    # Filter matching customer transactions in reverse order
    for tx in reversed(transactions):
        if normalize_customer_name(tx.customer_name) == norm_target:
            return {
                "id": tx.id,
                "date": tx.date or "Today",
                "amount": tx.total_amount,
                "amount_formatted": format_inr(tx.total_amount),
                "type": tx.transaction_type.value,
                "notes": tx.notes,
                "items": [itm.model_dump() for itm in tx.items] if tx.items else []
            }
    return None

def find_matching_customer_details(
    transactions: List[TransactionRecord], 
    query_name: str
) -> List[Dict[str, Any]]:
    """
    Finds unique customer names with generated IDs (#KHATA-01, etc.),
    current balance, and phone number representation.
    """
    matches = find_matching_customers(transactions, query_name)
    details = []
    all_summaries = calculate_all_customer_summaries(transactions)

    # Deterministic index for ID generation
    all_names_sorted = sorted(all_summaries.keys())

    for name in matches:
        summary = all_summaries.get(name)
        idx = (all_names_sorted.index(name) + 1) if name in all_names_sorted else 1
        khata_id = f"KHATA-{idx:02d}"
        
        balance = summary.outstanding_balance if summary else Decimal("0.00")
        stat = summary.status if summary else "settled"

        details.append({
            "name": name,
            "customer_id": khata_id,
            "phone": f"98765-XXXX{idx % 10}",
            "balance": balance,
            "status": stat
        })
    return details

def settle_customer_debt(
    transactions: List[TransactionRecord], 
    customer_name: str, 
    payment_amount: Decimal,
    target_udhaar_filter: Optional[Decimal] = None
) -> Dict[str, Any]:
    """
    Searches for unpaid or partial udhaar transactions for customer_name.
    Allocates payment_amount to mark matching debts as PAID or PARTIAL.
    Updates the existing row directly without adding a new row.
    """
    norm_name = normalize_customer_name(customer_name)
    total_u, total_j, current_balance = calculate_customer_balance(transactions, norm_name)

    remaining_payment = to_decimal(payment_amount)
    settled_ids = []
    settled_updates = []

    # Filter matching customer udhaar transactions
    cust_udhaars = [
        tx for tx in transactions 
        if normalize_customer_name(tx.customer_name) == norm_name and tx.transaction_type == TransactionType.UDHAAR and tx.payment_status != PaymentStatus.PAID
    ]

    # If target_udhaar_filter is given (e.g. 250 chukta kiye 500 udhaar mein se), prioritize that entry
    if target_udhaar_filter is not None and target_udhaar_filter > Decimal("0.00"):
        matching_targets = [t for t in cust_udhaars if to_decimal(t.total_amount) == to_decimal(target_udhaar_filter)]
        other_targets = [t for t in cust_udhaars if to_decimal(t.total_amount) != to_decimal(target_udhaar_filter)]
        cust_udhaars = matching_targets + other_targets

    # Allocate payment to target udhaar entries (in-place row update)
    for tx in cust_udhaars:
        if remaining_payment <= Decimal("0.00"):
            break
        tx_amt = to_decimal(tx.total_amount)
        already_paid = to_decimal(tx.paid_amount) if (tx.paid_amount is not None and tx.paid_amount > Decimal("0.00")) else Decimal("0.00")
        due_on_tx = tx_amt - already_paid
        if due_on_tx <= Decimal("0.00"):
            continue

        if remaining_payment >= due_on_tx:
            new_paid = tx_amt
            new_status = PaymentStatus.PAID
            remaining_payment -= due_on_tx
            rem_on_tx = Decimal("0.00")
            note_msg = f"{tx.notes or ''} [पूरा चुकता / Paid: ₹{new_paid}]".strip()
        else:
            new_paid = already_paid + remaining_payment
            new_status = PaymentStatus.PARTIAL
            rem_on_tx = tx_amt - new_paid
            note_msg = f"{tx.notes or ''} [आंशिक जमा: ₹{new_paid}, बाकी: ₹{rem_on_tx}]".strip()
            remaining_payment = Decimal("0.00")

        settled_ids.append(tx.id)
        settled_updates.append({
            "id": tx.id,
            "payment_status": new_status.value,
            "paid_amount": new_paid,
            "remaining_amount": rem_on_tx,
            "total_amount": tx_amt,
            "notes": note_msg
        })

    new_balance = current_balance - to_decimal(payment_amount)
    if new_balance < Decimal("0.00"):
        new_balance = Decimal("0.00")
    is_fully_settled = new_balance <= Decimal("0.00")

    return {
        "customer_name": norm_name,
        "payment_amount": payment_amount,
        "settled_transaction_ids": settled_ids,
        "settled_updates": settled_updates,
        "remaining_balance": new_balance,
        "fully_settled": is_fully_settled,
        "message": f"{norm_name} का ₹{format_inr(payment_amount)} जमा दर्ज किया गया। मौजूदा पंक्ति (row) में ही स्टेटस अपडेट हुआ।"
    }


