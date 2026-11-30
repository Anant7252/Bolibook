from decimal import Decimal
import pytest
from app.services.demo_fallback import process_rule_based_fallback
from app.schemas.assistant import AssistantIntent
from app.schemas.transaction import TransactionRecord, TransactionType, PaymentStatus

def test_multiple_customer_disambiguation():
    """
    If multiple customers with first name 'Ramesh' exist (e.g. Ramesh Kumar, Ramesh Sahu, Ramesh Gupta)
    Asking 'Ramesh ka udhaar kitna hai?' must ask which Ramesh and return candidates!
    """
    existing = [
        TransactionRecord(id="1", customer_name="Ramesh Kumar", transaction_type=TransactionType.UDHAAR, total_amount=Decimal("500.00"), date="2026-11-20"),
        TransactionRecord(id="2", customer_name="Ramesh Sahu", transaction_type=TransactionType.UDHAAR, total_amount=Decimal("350.00"), date="2026-11-22"),
        TransactionRecord(id="3", customer_name="Ramesh Gupta", transaction_type=TransactionType.UDHAAR, total_amount=Decimal("700.00"), date="2026-11-25"),
    ]

    res = process_rule_based_fallback("Ramesh ka total udhaar kitna hai?", existing_transactions=existing)
    assert res.intent == AssistantIntent.QUERY_CUSTOMER_BALANCE
    assert len(res.customer_candidates) == 3
    assert "Ramesh Kumar" in res.customer_candidates
    assert "Ramesh Sahu" in res.customer_candidates
    assert "Ramesh Gupta" in res.customer_candidates
    assert "Ramesh Sahu" in res.clarification_question

def test_customer_selection_followup():
    """
    When user responds with selected customer name 'Ramesh Sahu',
    it fetches Ramesh Sahu's balance and latest transaction date!
    """
    existing = [
        TransactionRecord(id="1", customer_name="Ramesh Kumar", transaction_type=TransactionType.UDHAAR, total_amount=Decimal("500.00"), date="2026-11-20"),
        TransactionRecord(id="2", customer_name="Ramesh Sahu", transaction_type=TransactionType.UDHAAR, total_amount=Decimal("350.00"), date="2026-11-22"),
    ]
    ctx = {"customer_candidates": ["Ramesh Kumar", "Ramesh Sahu"]}

    res = process_rule_based_fallback("Ramesh Sahu", conversation_context=ctx, existing_transactions=existing)
    assert res.intent == AssistantIntent.QUERY_CUSTOMER_BALANCE
    assert res.query_result is not None
    assert res.query_result.target_name == "Ramesh Sahu"
    assert res.query_result.amount == Decimal("350.00")
    assert res.query_result.latest_transaction_date == "2026-11-22"

def test_sugar_grocery_item_fetch():
    """
    Tests fetching grocery items like 'sugar' (chini/cheeni) and calculating item rate.
    """
    res = process_rule_based_fallback("Ramesh ne 2 kilo sugar li, 45 rupaye kilo.")
    assert res.intent == AssistantIntent.CREATE_TRANSACTION
    assert len(res.transactions) == 1
    assert "Sugar" in res.transactions[0].items[0].name or "चीनी" in res.transactions[0].items[0].name
    assert res.transactions[0].total_amount == Decimal("90.00")

def test_calculate_total_bill_and_receipt():
    """
    Tests calculating total bill for items and generating digital receipt.
    """
    res = process_rule_based_fallback("Calculate total bill for 2 kg sugar and 1 liter oil.")
    assert res.intent == AssistantIntent.CALCULATE_BILL
    assert res.bill_receipt is not None
    assert len(res.bill_receipt.items) == 2
    assert res.bill_receipt.total_amount > Decimal("0.00")
    assert "RCP-" in res.bill_receipt.receipt_no

def test_aarti_chai_customer_disambiguation():
    """
    Tests: 'Aarti ne ₹5 ki chai li' when Aarti Sharma and Aarti Kumar exist.
    Should trigger customer disambiguation and return candidates.
    """
    existing = [
        TransactionRecord(id="tx-a1", customer_name="Aarti Sharma", transaction_type=TransactionType.UDHAAR, total_amount=Decimal("500.00")),
        TransactionRecord(id="tx-a2", customer_name="Aarti Kumar", transaction_type=TransactionType.UDHAAR, total_amount=Decimal("250.00")),
    ]
    res = process_rule_based_fallback("Aarti ne ₹5 ki chai li", existing_transactions=existing)
    assert res.intent == AssistantIntent.CREATE_TRANSACTION
    assert len(res.customer_candidates) == 2
    assert "Aarti Sharma" in res.customer_candidates
    assert "Aarti Kumar" in res.customer_candidates
    assert res.should_speak is True
    assert len(res.transactions) == 1
    assert res.transactions[0].total_amount == Decimal("5.00")

def test_multi_item_breakdown_1600():
    """
    Tests: 'user Ramesh ne ₹500 ki chai li, ₹500 ka shakkar liya, ₹200 ki dhaniya li, ₹400 ki sabzi li'
    Total should be 500 + 500 + 200 + 400 = 1600.
    """
    res = process_rule_based_fallback("user Ramesh ne ₹500 ki chai li, ₹500 ka shakkar liya, ₹200 ki dhaniya li, ₹400 ki sabzi li")
    assert res.intent == AssistantIntent.CREATE_TRANSACTION
    assert len(res.transactions) == 1
    tx = res.transactions[0]
    assert tx.total_amount == Decimal("1600.00")
    assert len(tx.items) == 4
    # Check individual item prices
    prices = [itm.total_price for itm in tx.items]
    assert Decimal("500.00") in prices
    assert Decimal("200.00") in prices
    assert Decimal("400.00") in prices

def test_debt_settlement_aarti():
    """
    Tests: 'Aarti ne apne udhaar ke ₹500 chuka rahi hai'
    Should recognize debt settlement, link to existing unpaid udhaar, and return DebtSettlement.
    Does NOT create a new row in transactions (transactions=[]).
    """
    existing = [
        TransactionRecord(id="tx-a1", customer_name="Aarti Sharma", transaction_type=TransactionType.UDHAAR, total_amount=Decimal("500.00")),
    ]
    res = process_rule_based_fallback("Aarti Sharma ne apne udhaar ke ₹500 chuka rahi hai", existing_transactions=existing)
    assert res.intent == AssistantIntent.RECORD_PAYMENT
    assert len(res.transactions) == 0  # CRITICAL: No new row created!
    assert res.debt_settlement is not None
    assert res.debt_settlement.payment_amount == Decimal("500.00")
    assert "tx-a1" in res.debt_settlement.settled_transaction_ids
    assert res.debt_settlement.fully_settled is True
    assert res.should_speak is False  # Normal payment confirmation does not speak out loud!

def test_debt_settlement_partial_250_of_500():
    """
    Tests: 'Ramesh ne ₹250 diye, chukta kiye, ₹500 udhaar mein se'
    Direct in-place update:
    - No new row created (transactions=[])
    - Existing row updated to partial
    - paid_amount = 250, remaining_amount = 250
    """
    existing = [
        TransactionRecord(id="tx-r1", customer_name="Ramesh", transaction_type=TransactionType.UDHAAR, total_amount=Decimal("500.00")),
    ]
    res = process_rule_based_fallback("Ramesh ne ₹250 diye, chukta kiye, ₹500 udhaar mein se", existing_transactions=existing)
    assert res.intent == AssistantIntent.RECORD_PAYMENT
    assert len(res.transactions) == 0  # No new row created!
    assert res.debt_settlement is not None
    assert res.debt_settlement.payment_amount == Decimal("250.00")
    assert res.debt_settlement.fully_settled is False
    assert res.debt_settlement.remaining_balance == Decimal("250.00")
    assert len(res.debt_settlement.settled_updates) == 1
    upd = res.debt_settlement.settled_updates[0]
    assert upd.id == "tx-r1"
    assert upd.payment_status == "partial"
    assert upd.paid_amount == Decimal("250.00")
    assert upd.remaining_amount == Decimal("250.00")

def test_debt_settlement_full_500_kar_diya():
    """
    Tests: 'Ramesh ne apna ₹500 ka udhaar chukta kar diya'
    Direct in-place update:
    - No new row created
    - Existing row updated to paid
    - paid_amount = 500, remaining_amount = 0
    """
    existing = [
        TransactionRecord(id="tx-r1", customer_name="Ramesh", transaction_type=TransactionType.UDHAAR, total_amount=Decimal("500.00")),
    ]
    res = process_rule_based_fallback("Ramesh ne apna ₹500 ka udhaar chukta kar diya", existing_transactions=existing)
    assert res.intent == AssistantIntent.RECORD_PAYMENT
    assert len(res.transactions) == 0  # No new row created!
    assert res.debt_settlement is not None
    assert res.debt_settlement.payment_amount == Decimal("500.00")
    assert res.debt_settlement.fully_settled is True
    assert res.debt_settlement.remaining_balance == Decimal("0.00")
    assert len(res.debt_settlement.settled_updates) == 1
    upd = res.debt_settlement.settled_updates[0]
    assert upd.id == "tx-r1"
    assert upd.payment_status == "paid"
    assert upd.paid_amount == Decimal("500.00")
    assert upd.remaining_amount == Decimal("0.00")

def test_unlimited_items_quantity_extraction():
    """
    Tests extracting 6 grocery items with quantities in a single sentence:
    'Ramesh ne 2 kilo shakkar, 1 kilo chawal, 2 kilo aata, 1 liter tel, 500 gram daal aur 2 packet namak liya, total 450 rupaye hue'
    Verifies that all 6 items are extracted without any artificial 3-item limit.
    """
    res = process_rule_based_fallback("Ramesh ne 2 kilo shakkar, 1 kilo chawal, 2 kilo aata, 1 liter tel, 500 gram daal aur 2 packet namak liya, total 450 rupaye hue")
    assert res.intent == AssistantIntent.CREATE_TRANSACTION
    assert len(res.transactions) == 1
    items = res.transactions[0].items
    assert len(items) == 6
    names = [i.name for i in items]
    assert any("Shakkar" in n or "Sugar" in n for n in names)
    assert any("Chawal" in n or "Rice" in n for n in names)
    assert any("Aata" in n or "Flour" in n for n in names)
    assert any("Tel" in n or "Oil" in n for n in names)
    assert any("Dal" in n or "Pulses" in n for n in names)
    assert any("Namak" in n or "Salt" in n for n in names)

def test_unlimited_items_price_extraction():
    """
    Tests extracting 7 grocery items with individual prices:
    'Ramesh ne 500 ki chai, 500 ka shakkar, 200 ki dhaniya, 400 ki sabzi, 100 ka tel, 50 ka namak, 80 ka doodh liya'
    Total = 500+500+200+400+100+50+80 = 1830.
    """
    res = process_rule_based_fallback("Ramesh ne 500 ki chai, 500 ka shakkar, 200 ki dhaniya, 400 ki sabzi, 100 ka tel, 50 ka namak, 80 ka doodh liya")
    assert res.intent == AssistantIntent.CREATE_TRANSACTION
    assert len(res.transactions) == 1
    tx = res.transactions[0]
    assert len(tx.items) == 7
    assert tx.total_amount == Decimal("1830.00")

def test_partial_upfront_payment_ramesh_500_paid_250():
    """
    Tests: 'ramesh ne 500 rupped udhaar dediya hai jisme se 250 ruppe usne de diye hai ar 250 udharr hai'
    Must create a single transaction with:
    - total_amount = 500
    - paid_amount = 250
    - payment_status = partial
    - remaining balance = 250
    """
    res = process_rule_based_fallback("ramesh ne 500 rupped udhaar dediya hai jisme se 250 ruppe usne de diye hai ar 250 udharr hai")
    assert res.intent == AssistantIntent.CREATE_TRANSACTION
    assert len(res.transactions) == 1
    tx = res.transactions[0]
    assert tx.customer_name == "Ramesh"
    assert tx.total_amount == Decimal("500.00")
    assert tx.paid_amount == Decimal("250.00")
    assert tx.payment_status.value == "partial"
    assert "250" in tx.notes

def test_partial_upfront_payment_customer_balance_calculation():
    """
    Verifies that when a partial udhaar transaction (₹500 total, ₹250 paid) is added to the ledger,
    the customer's calculated balance correctly reflects:
    - total_udhaar = ₹500
    - total_jama = ₹250
    - outstanding_balance = ₹250
    """
    from app.services.calculation import calculate_customer_balance
    tx = TransactionRecord(
        id="tx-part-1",
        customer_name="Ramesh",
        transaction_type=TransactionType.UDHAAR,
        total_amount=Decimal("500.00"),
        paid_amount=Decimal("250.00"),
        payment_status=PaymentStatus.PARTIAL
    )
    u, j, out = calculate_customer_balance([tx], "Ramesh")
    assert u == Decimal("500.00")
    assert j == Decimal("250.00")
    assert out == Decimal("250.00")



