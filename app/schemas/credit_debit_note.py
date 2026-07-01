from pydantic import BaseModel, field_validator
from datetime import datetime

NOTE_TYPES = ["Credit", "Debit"]


class CreditDebitNoteCreate(BaseModel):
    note_type: str
    reference_invoice_id: int
    reason: str

    @field_validator('note_type')
    @classmethod
    def valid_note_type(cls, v):
        if v not in NOTE_TYPES:
            raise ValueError(f"note_type must be one of {NOTE_TYPES}")
        return v


class CreditDebitNoteResponse(BaseModel):
    id: int
    note_number: str
    note_type: str
    reference_invoice_id: int
    reason: str
    base_amount: float
    cgst: float
    sgst: float
    igst: float
    cess: float
    total_tax: float
    grand_total: float
    created_at: datetime

    class Config:
        from_attributes = True
