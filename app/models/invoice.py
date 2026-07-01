from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base


class Invoice(Base):
    """
    Header-level invoice. Holds parties, GST classification flags, and
    aggregated totals (computed from its line items at creation time).
    """
    __tablename__ = "invoices"

    id = Column(Integer, primary_key=True, index=True)
    invoice_number = Column(String, unique=True, index=True)

    # Parties
    seller_gstin = Column(String(15))
    buyer_gstin = Column(String(15))
    buyer_name = Column(String)

    # GST classification
    is_interstate = Column(Boolean, default=False)
    place_of_supply = Column(String, nullable=True)  # state name, auto-populated from buyer PIN/GSTIN
    is_reverse_charge = Column(Boolean, default=False)
    tax_label = Column(String, default="Forward Charge")  # set by calculation engine

    # Export / SEZ
    is_export = Column(Boolean, default=False)
    is_sez = Column(Boolean, default=False)
    supply_type = Column(String, nullable=True)        # "With Payment" | "Without Payment"
    lut_number = Column(String, nullable=True)
    shipping_bill_no = Column(String, nullable=True)
    port_code = Column(String, nullable=True)

    # Aggregated totals (sum of all line items + invoice-level rules applied)
    base_amount = Column(Float, default=0.0)
    cgst = Column(Float, default=0.0)
    sgst = Column(Float, default=0.0)
    igst = Column(Float, default=0.0)
    cess = Column(Float, default=0.0)
    total_tax = Column(Float, default=0.0)
    tax_collected = Column(Boolean, default=True)
    grand_total = Column(Float, default=0.0)

    created_at = Column(DateTime(timezone=True), server_default=func.now())

    items = relationship("InvoiceItem", back_populates="invoice", cascade="all, delete-orphan")
    transport = relationship("Transport", back_populates="invoice", uselist=False, cascade="all, delete-orphan")
    notes = relationship("CreditDebitNote", back_populates="reference_invoice", cascade="all, delete-orphan")


class InvoiceItem(Base):
    """A single line item within an invoice (item, HSN, qty, tax slab, cess)."""
    __tablename__ = "invoice_items"

    id = Column(Integer, primary_key=True, index=True)
    invoice_id = Column(Integer, ForeignKey("invoices.id"), nullable=False)

    item_name = Column(String)
    hsn_code = Column(String)
    quantity = Column(Integer)
    unit_price = Column(Float)
    tax_slab = Column(Integer)
    cess_rate = Column(Float, default=0.0)

    # Computed at creation time, stored for audit/history
    base_amount = Column(Float)
    cgst = Column(Float)
    sgst = Column(Float)
    igst = Column(Float)
    cess_amount = Column(Float)
    total_tax = Column(Float)
    line_total = Column(Float)

    invoice = relationship("Invoice", back_populates="items")
