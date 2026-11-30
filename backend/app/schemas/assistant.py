from enum import Enum
from typing import Optional, List, Dict, Any
from decimal import Decimal
from pydantic import BaseModel, Field
from .transaction import TransactionBase, TransactionRecord, CustomerSummary, ItemDetail

class AssistantIntent(str, Enum):
    CREATE_TRANSACTION = "create_transaction"
    RECORD_PAYMENT = "record_payment"
    QUERY_CUSTOMER_BALANCE = "query_customer_balance"
    QUERY_DAILY_SALES = "query_daily_sales"
    QUERY_TRANSACTION_HISTORY = "query_transaction_history"
    UPDATE_TRANSACTION = "update_transaction"
    DELETE_TRANSACTION = "delete_transaction"
    CALCULATE_BILL = "calculate_bill"
    UNKNOWN_INTENT = "unknown_intent"

class AssistantProcessRequest(BaseModel):
    text: str = Field(..., description="Spoken transcript or text command")
    conversation_context: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Session conversation history e.g. last customer or pending draft")
    existing_transactions: Optional[List[TransactionRecord]] = Field(default_factory=list, description="Current confirmed transactions for context and queries")
    demo_mode: bool = Field(False, description="Whether demo mode is active")

class CustomerCandidateInfo(BaseModel):
    name: str
    customer_id: str
    phone: Optional[str] = None
    balance: Decimal = Decimal("0.00")
    status: str = "settled"

class SettledRowUpdate(BaseModel):
    id: str
    payment_status: str
    paid_amount: Decimal
    remaining_amount: Decimal
    total_amount: Decimal
    notes: Optional[str] = None

class DebtSettlement(BaseModel):
    customer_name: str
    payment_amount: Decimal
    settled_transaction_ids: List[str] = Field(default_factory=list)
    settled_updates: List[SettledRowUpdate] = Field(default_factory=list)
    remaining_balance: Decimal = Decimal("0.00")
    fully_settled: bool = False
    message: str

class QueryResult(BaseModel):
    query_type: str
    target_name: Optional[str] = None
    amount: Optional[Decimal] = None
    details: Optional[Dict[str, Any]] = None
    display_message: str
    latest_transaction_date: Optional[str] = None
    customer_candidates: List[str] = Field(default_factory=list)
    customer_candidates_details: List[CustomerCandidateInfo] = Field(default_factory=list)

class BillReceipt(BaseModel):
    receipt_no: str
    customer_name: Optional[str] = None
    items: List[ItemDetail] = Field(default_factory=list)
    subtotal: Decimal
    tax: Decimal = Decimal("0.00")
    discount: Decimal = Decimal("0.00")
    total_amount: Decimal
    payment_type: str = "cash"
    created_at: str
    notes: Optional[str] = None

class CorrectionTarget(BaseModel):
    action: str = Field(..., description="update or delete")
    target_id: Optional[str] = None
    target_customer: Optional[str] = None
    new_amount: Optional[Decimal] = None
    new_type: Optional[str] = None
    is_ambiguous: bool = False
    candidates: List[TransactionRecord] = Field(default_factory=list)

class AssistantProcessResponse(BaseModel):
    intent: AssistantIntent
    language: str = "hi-en"
    raw_text: str
    transactions: List[TransactionBase] = Field(default_factory=list, description="Extracted transaction drafts to confirm")
    query_result: Optional[QueryResult] = None
    correction: Optional[CorrectionTarget] = None
    customer_candidates: List[str] = Field(default_factory=list, description="Candidate names when multiple customers share first name")
    customer_candidates_details: List[CustomerCandidateInfo] = Field(default_factory=list, description="Details with ID and phone for disambiguation")
    debt_settlement: Optional[DebtSettlement] = Field(None, description="Settlement details when udhaar is paid off")
    bill_receipt: Optional[BillReceipt] = Field(None, description="Generated digital grocery receipt / bill")
    missing_information: List[str] = Field(default_factory=list, description="e.g. ['amount', 'customer_name']")
    clarification_question: Optional[str] = Field(None, description="Polite question in Hindi/Hinglish if details are missing")
    explanation_hi: str = Field(..., description="Simple conversational response in Hindi/Hinglish for kirana shopkeeper")
    should_speak: bool = Field(False, description="Only true when asking a question or clarification")
    requires_confirmation: bool = Field(True, description="Whether user confirmation is required before committing")
    confidence: float = Field(1.0, ge=0.0, le=1.0)
    source: str = Field("gemini", description="'gemini', 'rule_engine', or 'demo'")
