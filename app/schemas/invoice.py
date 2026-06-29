from pydantic import BaseModel, field_validator
from typing import Optional
from datetime import datetime

GST_SLABS = [5, 12, 18, 28]

def validate_gstin(gstin: str) -> bool:
    import re
    pattern = r'^[0-9]{2}[A-Z]{5}[0-9]{4}[A-Z]{1}[1-9A-Z]{1}Z[0-9A-Z]{1}$'
    return bool(re.match(pattern, gstin))

class InvoiceCreate(BaseModel):
    seller_gstin: str
    buyer_gstin: str
    buyer_name: str
    item_name: str
    hsn_code: str
    quantity: int
    unit_price: float
    tax_slab: int
    is_interstate: bool = False

    @field_validator('seller_gstin', 'buyer_gstin')
    @classmethod
    def validate_gstin_format(cls, v):
        if not validate_gstin(v):
            raise ValueError(f"Invalid GSTIN format: {v}")
        return v

    @field_validator('quantity')
    @classmethod
    def quantity_positive(cls, v):
        if v <= 0:
            raise ValueError("Quantity must be positive")
        return v

    @field_validator('unit_price')
    @classmethod
    def price_positive(cls, v):
        if v <= 0:
            raise ValueError("Unit price must be positive")
        return v

class InvoiceResponse(BaseModel):
    id: int
    invoice_number: str
    seller_gstin: str
    buyer_gstin: str
    buyer_name: str
    item_name: str
    hsn_code: str
    quantity: int
    unit_price: float
    tax_slab: int
    is_interstate: bool
    base_amount: float
    cgst: float
    sgst: float
    igst: float
    total_tax: float
    total_amount: float
    created_at: datetime

    class Config:
        from_attributes = True

class InvoiceSummary(BaseModel):
    total_invoices: int
    total_base_amount: float
    total_cgst: float
    total_sgst: float
    total_igst: float
    total_tax_collected: float
    total_revenue: float