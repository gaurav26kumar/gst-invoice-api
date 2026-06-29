from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime
from sqlalchemy.sql import func
from app.database import Base

class Invoice(Base):
    __tablename__ = "invoices"

    id = Column(Integer, primary_key=True, index=True)
    invoice_number = Column(String, unique=True, index=True)
    seller_gstin = Column(String(15))
    buyer_gstin = Column(String(15))
    buyer_name = Column(String)
    item_name = Column(String)
    hsn_code = Column(String)
    quantity = Column(Integer)
    unit_price = Column(Float)
    tax_slab = Column(Integer)
    is_interstate = Column(Boolean, default=False)
    base_amount = Column(Float)
    cgst = Column(Float)
    sgst = Column(Float)
    igst = Column(Float)
    total_tax = Column(Float)
    total_amount = Column(Float)
    created_at = Column(DateTime(timezone=True), server_default=func.now())