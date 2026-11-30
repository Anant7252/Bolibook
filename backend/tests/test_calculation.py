from decimal import Decimal
import pytest
from app.schemas.transaction import TransactionRecord, TransactionType, ItemDetail
from app.services.calculation import (
    to_decimal,
    format_inr,
    normalize_customer_name,
    calculate_item_total,
    compute_transaction_items_total,
    calculate_daily_sales,
    calculate_customer_balance,
    calculate_all_customer_summaries,
    calculate_dashboard_metrics
)

def test_to_decimal():
    assert to_decimal(100) == Decimal("100.00")
    assert to_decimal("50.5") == Decimal("50.50")
    assert to_decimal(None) == Decimal("0.00")

def test_format_inr():
    assert format_inr(500) == "₹500"
    assert format_inr(1500) == "₹1,500"
    assert format_inr(100000) == "₹1,00,000"
    assert format_inr(-200) == "-₹200"

def test_normalize_customer_name():
    assert normalize_customer_name("ramesh") == "Ramesh"
    assert normalize_customer_name("  ramesh  kumar ") == "Ramesh Kumar"
    assert normalize_customer_name(None) is None

def test_quantity_calculation_case_d():
    """D. Quantity calculation: 2 kilo @ 50 rupaye kilo = ₹100"""
    total = calculate_item_total(Decimal("2"), Decimal("50"))
    assert total == Decimal("100.00")

def test_multiple_items_case_e():
    """E. Multiple items: 100 + 60 = ₹160"""
    items = [
        ItemDetail(name="Shakkar", quantity=Decimal("2"), total_price=Decimal("100.00")),
        ItemDetail(name="Chawal", quantity=Decimal("1"), total_price=Decimal("60.00"))
    ]
    total = compute_transaction_items_total(items)
    assert total == Decimal("160.00")

def test_partial_payment_case_g():
    """G. Partial payment: Existing balance ₹500, payment ₹200. Expected balance: ₹300."""
    txs = [
        TransactionRecord(id="1", customer_name="Ramesh", transaction_type=TransactionType.UDHAAR, total_amount=Decimal("500.00")),
        TransactionRecord(id="2", customer_name="Ramesh", transaction_type=TransactionType.JAMA, total_amount=Decimal("200.00")),
    ]
    u, j, out = calculate_customer_balance(txs, "Ramesh")
    assert u == Decimal("500.00")
    assert j == Decimal("200.00")
    assert out == Decimal("300.00")

def test_overpayment_case_h():
    """H. Overpayment: Existing balance ₹300, payment ₹500. Expected advance: ₹200 (-200)."""
    txs = [
        TransactionRecord(id="1", customer_name="Ramesh", transaction_type=TransactionType.UDHAAR, total_amount=Decimal("300.00")),
        TransactionRecord(id="2", customer_name="Ramesh", transaction_type=TransactionType.JAMA, total_amount=Decimal("500.00")),
    ]
    u, j, out = calculate_customer_balance(txs, "Ramesh")
    assert u == Decimal("300.00")
    assert j == Decimal("500.00")
    assert out == Decimal("-200.00")  # ₹200 advance

def test_daily_sales_isolation():
    """Ensures sales calculation isolates only SALE transactions and ignores UDHAAR & JAMA."""
    txs = [
        TransactionRecord(id="1", customer_name=None, transaction_type=TransactionType.SALE, total_amount=Decimal("1000.00")),
        TransactionRecord(id="2", customer_name="Ramesh", transaction_type=TransactionType.UDHAAR, total_amount=Decimal("500.00")),
        TransactionRecord(id="3", customer_name="Suresh", transaction_type=TransactionType.JAMA, total_amount=Decimal("200.00")),
    ]
    sales = calculate_daily_sales(txs)
    assert sales == Decimal("1000.00")

    metrics = calculate_dashboard_metrics(txs)
    assert metrics["today_sales"] == Decimal("1000.00")
    assert metrics["today_udhaar"] == Decimal("500.00")
    assert metrics["today_jama"] == Decimal("200.00")
    assert metrics["total_outstanding"] == Decimal("300.00")
