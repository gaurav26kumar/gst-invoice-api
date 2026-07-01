from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base


class CreditDebitNote(Base):
    """
    Credit/Debit note against an existing invoice.
    Credit note = reduces buyer's liability (e.g. sales return, discount) -> negative amounts
    Debit note  = increases buyer's liability (e.g. short billing correction) -> positive amounts
    Uses the same tax calculation as the original invoice, just signed differently.
    """
    __tablename__ = "credit_debit_notes"

    id = Column(Integer, primary_key=True, index=True)
    note_number = Column(String, unique=True, index=True)
    note_type = Column(String)  # "Credit" | "Debit"

    reference_invoice_id = Column(Integer, ForeignKey("invoices.id"), nullable=False)
    reason = Column(String)

    base_amount = Column(Float)
    cgst = Column(Float)
    sgst = Column(Float)
    igst = Column(Float)
    cess = Column(Float)
    total_tax = Column(Float)
    grand_total = Column(Float)  # negative for Credit, positive for Debit

    created_at = Column(DateTime(timezone=True), server_default=func.now())

    reference_invoice = relationship("Invoice", back_populates="notes")
