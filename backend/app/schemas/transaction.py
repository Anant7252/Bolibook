from enum import Enum
from typing import Optional, List
from decimal import Decimal
from pydantic import BaseModel, Field
from datetime import datetime, timezone

class TransactionType(str, Enum):
    SALE = "sale"
    UDHAAR = "udhaar"  # Credit given to customer
    JAMA = "jama"      # Payment received from customer

class PaymentStatus(str, Enum):
    PAID = "paid"
    UNPAID = "unpaid"
    PARTIAL = "partial"

class ItemDetail(BaseModel):
    name: str = Field(..., description="Name of item/product e.g. Shakkar, Chawal")
    quantity: Optional[Decimal] = Field(None, description="Quantity")
    unit: Optional[str] = Field(None, description="Unit e.g. kg, liter, packet, piece")
    unit_price: Optional[Decimal] = Field(None, description="Price per unit in INR")
    total_price: Optional[Decimal] = Field(None, description="Calculated or spoken total for this item")

class TransactionBase(BaseModel):
    customer_name: Optional[str] = Field(None, description="Normalized customer name, null for anonymous walk-in sale")
    customer_id: Optional[str] = Field(None, description="Short unique customer ID e.g. KHATA-101")
    transaction_type: TransactionType = Field(..., description="sale, udhaar, or jama")
    items: List[ItemDetail] = Field(default_factory=list, description="List of items involved")
    total_amount: Decimal = Field(..., description="Exact total amount in INR")
    payment_status: PaymentStatus = Field(PaymentStatus.UNPAID, description="paid, unpaid, or partial")
    paid_amount: Optional[Decimal] = Field(Decimal("0.00"), description="Amount already paid on this udhaar transaction")
    notes: Optional[str] = Field(None, description="Additional context or spoken notes")
    date: Optional[str] = Field(None, description="ISO format date string or 'Today'")

class TransactionCreate(TransactionBase):
    pass

class TransactionRecord(TransactionBase):
    id: str = Field(..., description="Unique transaction ID")
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class CustomerSummary(BaseModel):
    customer_name: str
    customer_id: Optional[str] = None
    phone: Optional[str] = None
    total_udhaar: Decimal = Field(default=Decimal("0.00"), description="Total credit given")
    total_jama: Decimal = Field(default=Decimal("0.00"), description="Total payment received")
    outstanding_balance: Decimal = Field(default=Decimal("0.00"), description="Positive means customer owes money, negative means advance credit")
    transaction_count: int = 0
    status: str = "settled"  # settled, dues_pending, advance_credit
