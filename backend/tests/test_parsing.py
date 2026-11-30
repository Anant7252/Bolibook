from decimal import Decimal
import pytest
from app.services.demo_fallback import process_rule_based_fallback
from app.schemas.assistant import AssistantIntent
from app.schemas.transaction import TransactionType, TransactionRecord

def test_case_a_simple_sale():
    """A. Simple sale: 'Aaj 1000 rupaye ki sale hui.'"""
    res = process_rule_based_fallback("Aaj 1000 rupaye ki sale hui.")
    assert res.intent == AssistantIntent.CREATE_TRANSACTION
    assert len(res.transactions) == 1
    assert res.transactions[0].transaction_type == TransactionType.SALE
    assert res.transactions[0].total_amount == Decimal("1000.00")

def test_case_b_udhaar():
    """B. Udhaar: 'Ramesh ko 500 rupaye udhaar diye.'"""
    res = process_rule_based_fallback("Ramesh ko 500 rupaye udhaar diye.")
    assert res.intent == AssistantIntent.CREATE_TRANSACTION
    assert len(res.transactions) == 1
    assert res.transactions[0].customer_name == "Ramesh"
    assert res.transactions[0].transaction_type == TransactionType.UDHAAR
    assert res.transactions[0].total_amount == Decimal("500.00")

def test_case_c_payment():
    """C. Payment: 'Suresh se 200 rupaye jama mile.'"""
    res = process_rule_based_fallback("Suresh se 200 rupaye jama mile.")
    assert res.intent == AssistantIntent.RECORD_PAYMENT
    assert len(res.transactions) == 1
    assert res.transactions[0].customer_name == "Suresh"
    assert res.transactions[0].transaction_type == TransactionType.JAMA
    assert res.transactions[0].total_amount == Decimal("200.00")

def test_case_d_rate_calculation():
    """D. Quantity calculation: 'Ramesh ne 2 kilo shakkar li, 50 rupaye kilo.'"""
    res = process_rule_based_fallback("Ramesh ne 2 kilo shakkar li, 50 rupaye kilo.")
    assert res.intent == AssistantIntent.CREATE_TRANSACTION
    assert len(res.transactions) == 1
    assert res.transactions[0].customer_name == "Ramesh"
    assert res.transactions[0].total_amount == Decimal("100.00")

def test_case_f_missing_price():
    """F. Missing price: 'Ramesh ne 2 kilo shakkar li.' -> Ask for amount; do not save."""
    res = process_rule_based_fallback("Ramesh ne 2 kilo shakkar li.")
    assert "total_amount" in res.missing_information
    assert res.clarification_question is not None
    assert "total price kitna hua" in res.clarification_question.lower()
    assert len(res.transactions) == 0

def test_case_i_ambiguous():
    """I. Ambiguous transaction: 'Ramesh ko 500 diye.' -> Clarification question."""
    res = process_rule_based_fallback("Ramesh ko 500 diye.")
    assert res.intent == AssistantIntent.UNKNOWN_INTENT
    assert res.clarification_question is not None
    assert "udhaar diya ya" in res.clarification_question

def test_case_j_multiple_customers():
    """J. Multiple customers: 'Ramesh ne 100 rupaye ka udhaar liya aur Suresh ne 200 rupaye jama kiye.'"""
    res = process_rule_based_fallback("Ramesh ne 100 rupaye ka udhaar liya aur Suresh ne 200 rupaye jama kiye.")
    assert res.intent == AssistantIntent.CREATE_TRANSACTION
    assert len(res.transactions) == 2
    assert res.transactions[0].customer_name == "Ramesh"
    assert res.transactions[0].total_amount == Decimal("100.00")
    assert res.transactions[1].customer_name == "Suresh"
    assert res.transactions[1].total_amount == Decimal("200.00")

def test_case_k_query_balance():
    """K. Query: 'Ramesh ka total udhaar kitna hai?' -> Return balance; no transaction created."""
    existing = [
        TransactionRecord(id="1", customer_name="Ramesh", transaction_type=TransactionType.UDHAAR, total_amount=Decimal("500.00")),
        TransactionRecord(id="2", customer_name="Ramesh", transaction_type=TransactionType.JAMA, total_amount=Decimal("200.00")),
    ]
    res = process_rule_based_fallback("Ramesh ka total udhaar kitna hai?", existing_transactions=existing)
    assert res.intent == AssistantIntent.QUERY_CUSTOMER_BALANCE
    assert res.query_result is not None
    assert res.query_result.amount == Decimal("300.00")
    assert len(res.transactions) == 0

def test_case_l_correction():
    """L. Correction: 'Pichli entry mein 500 ki jagah 700 kar do.'"""
    existing = [
        TransactionRecord(id="1", customer_name="Ramesh", transaction_type=TransactionType.UDHAAR, total_amount=Decimal("500.00")),
    ]
    res = process_rule_based_fallback("Pichli entry mein 500 ki jagah 700 kar do.", existing_transactions=existing)
    assert res.intent == AssistantIntent.UPDATE_TRANSACTION
    assert res.correction is not None
    assert res.correction.new_amount == Decimal("700.00")
    assert res.correction.target_id == "1"
