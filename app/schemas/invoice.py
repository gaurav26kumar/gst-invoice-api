import re
from pydantic import BaseModel, field_validator
from typing import Optional, List
from datetime import datetime, date


def validate_gstin_format(gstin: str) -> bool:
    pattern = r'^[0-9]{2}[A-Z]{5}[0-9]{4}[A-Z]{1}[1-9A-Z]{1}Z[0-9A-Z]{1}$'
    return bool(re.match(pattern, gstin))


GST_SLABS = [0, 5, 12, 18, 28]
SUPPLY_TYPES = ["With Payment", "Without Payment"]


# ---------- Line item ----------

class InvoiceItemCreate(BaseModel):
    item_name: str
    hsn_code: str
    quantity: int
    unit_price: float
    tax_slab: int
    cess_rate: float = 0.0

    @field_validator('tax_slab')
    @classmethod
    def valid_tax_slab(cls, v):
        if v not in GST_SLABS:
            raise ValueError(f"Invalid tax slab. Must be one of {GST_SLABS}")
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

    @field_validator('cess_rate')
    @classmethod
    def cess_non_negative(cls, v):
        if v < 0:
            raise ValueError("Cess rate cannot be negative")
        return v


class InvoiceItemResponse(BaseModel):
    id: int
    item_name: str
    hsn_code: str
    quantity: int
    unit_price: float
    tax_slab: int
    cess_rate: float
    base_amount: float
    cgst: float
    sgst: float
    igst: float
    cess_amount: float
    total_tax: float
    line_total: float

    class Config:
        from_attributes = True


# ---------- Invoice ----------

class InvoiceCreate(BaseModel):
    seller_gstin: str
    buyer_gstin: str
    buyer_name: str
    buyer_pin_code: Optional[str] = None   # used to auto-suggest place_of_supply if provided
    place_of_supply: Optional[str] = None  # explicit override; auto-derived if omitted

    is_reverse_charge: bool = False
    is_export: bool = False
    is_sez: bool = False
    supply_type: Optional[str] = "With Payment"
    lut_number: Optional[str] = None
    shipping_bill_no: Optional[str] = None
    port_code: Optional[str] = None

    items: List[InvoiceItemCreate]

    @field_validator('seller_gstin', 'buyer_gstin')
    @classmethod
    def validate_gstin_field(cls, v):
        if not validate_gstin_format(v):
            raise ValueError(f"Invalid GSTIN format: {v}")
        return v

    @field_validator('supply_type')
    @classmethod
    def validate_supply_type(cls, v):
        if v is not None and v not in SUPPLY_TYPES:
            raise ValueError(f"supply_type must be one of {SUPPLY_TYPES}")
        return v

    @field_validator('items')
    @classmethod
    def at_least_one_item(cls, v):
        if not v or len(v) == 0:
            raise ValueError("Invoice must have at least one line item")
        return v


class InvoiceResponse(BaseModel):
    id: int
    invoice_number: str
    seller_gstin: str
    buyer_gstin: str
    buyer_name: str
    is_interstate: bool
    place_of_supply: Optional[str]
    is_reverse_charge: bool
    tax_label: str
    is_export: bool
    is_sez: bool
    supply_type: Optional[str]
    lut_number: Optional[str]
    shipping_bill_no: Optional[str]
    port_code: Optional[str]
    base_amount: float
    cgst: float
    sgst: float
    igst: float
    cess: float
    total_tax: float
    tax_collected: bool
    grand_total: float
    created_at: datetime
    items: List[InvoiceItemResponse]

    class Config:
        from_attributes = True


class InvoiceSummary(BaseModel):
    total_invoices: int
    total_base_amount: float
    total_cgst: float
    total_sgst: float
    total_igst: float
    total_cess: float
    total_tax_collected: float
    total_revenue: float
