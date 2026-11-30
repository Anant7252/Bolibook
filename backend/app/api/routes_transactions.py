from typing import List, Dict, Any, Optional
from decimal import Decimal
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from ..schemas.transaction import TransactionRecord, TransactionCreate, CustomerSummary
from ..services.calculation import (
    calculate_dashboard_metrics,
    calculate_all_customer_summaries,
    calculate_customer_balance,
    calculate_daily_sales,
    compute_transaction_items_total,
    normalize_customer_name,
    to_decimal,
    format_inr
)

router = APIRouter(prefix="/transactions", tags=["Transactions & Ledger Calculations"])

class CalculationBatchRequest(BaseModel):
    transactions: List[TransactionRecord] = Field(default_factory=list)
    customer_query: Optional[str] = None

class CalculationBatchResponse(BaseModel):
    metrics: Dict[str, Any]
    customer_summaries: Dict[str, CustomerSummary]
    today_sales: Decimal
    total_outstanding_udhaar: Decimal
    queried_customer: Optional[CustomerSummary] = None

class ValidationRequest(BaseModel):
    transaction: TransactionCreate

class ValidationResponse(BaseModel):
    is_valid: bool
    calculated_total: Decimal
    formatted_total: str
    errors: List[str]
    warnings: List[str]

@router.post("/calculate", response_model=CalculationBatchResponse)
async def calculate_ledger_totals(req: CalculationBatchRequest):
    """
    Deterministic calculation engine endpoint for the dashboard and customer ledger.
    Recalculates all balances, today's sales, payments received, and customer status.
    """
    metrics = calculate_dashboard_metrics(req.transactions)
    summaries = calculate_all_customer_summaries(req.transactions)
    
    queried = None
    if req.customer_query:
        norm = normalize_customer_name(req.customer_query)
        if norm and norm in summaries:
            queried = summaries[norm]
        elif norm:
            u, j, out = calculate_customer_balance(req.transactions, norm)
            queried = CustomerSummary(
                customer_name=norm,
                total_udhaar=u,
                total_jama=j,
                outstanding_balance=out,
                transaction_count=0,
                status="settled" if out == 0 else ("dues_pending" if out > 0 else "advance_credit")
            )

    return CalculationBatchResponse(
        metrics=metrics,
        customer_summaries=summaries,
        today_sales=metrics["today_sales"],
        total_outstanding_udhaar=metrics["total_outstanding"],
        queried_customer=queried
    )

@router.post("/validate", response_model=ValidationResponse)
async def validate_transaction(req: ValidationRequest):
    """
    Validates a transaction draft before confirmation:
    - Checks for positive non-zero amount.
    - Validates quantity * unit price if items are present.
    - Warns if customer is missing for udhaar or jama transactions.
    """
    tx = req.transaction
    errors: List[str] = []
    warnings: List[str] = []

    if tx.total_amount <= Decimal("0.00"):
        errors.append("Transaction amount must be greater than zero.")

    if tx.transaction_type in ["udhaar", "jama"] and not tx.customer_name:
        errors.append("Udhaar ya Jama transaction ke liye customer ka naam zaroori hai.")

    computed_items_total = compute_transaction_items_total(tx.items, explicit_total=tx.total_amount)
    
    # If items exist with prices, check matching
    if tx.items and any(i.unit_price or i.total_price for i in tx.items):
        if computed_items_total > 0 and abs(computed_items_total - tx.total_amount) > Decimal("0.05"):
            warnings.append(
                f"Items ka sum ({format_inr(computed_items_total)}) total amount ({format_inr(tx.total_amount)}) se alag hai."
            )

    return ValidationResponse(
        is_valid=len(errors) == 0,
        calculated_total=tx.total_amount,
        formatted_total=format_inr(tx.total_amount),
        errors=errors,
        warnings=warnings
    )
