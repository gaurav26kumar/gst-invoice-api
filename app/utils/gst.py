import re

GST_SLABS = [5, 12, 18, 28]

def validate_gstin(gstin: str) -> bool:
    pattern = r'^[0-9]{2}[A-Z]{5}[0-9]{4}[A-Z]{1}[1-9A-Z]{1}Z[0-9A-Z]{1}$'
    return bool(re.match(pattern, gstin))

def calculate_gst(price: float, quantity: int, tax_slab: int, is_interstate: bool) -> dict:
    if tax_slab not in GST_SLABS:
        raise ValueError(f"Invalid tax slab. Must be one of {GST_SLABS}")
    
    base_amount = round(price * quantity, 2)
    total_tax = round(base_amount * tax_slab / 100, 2)
    
    if is_interstate:
        return {
            "base_amount": base_amount,
            "igst": total_tax,
            "cgst": 0.0,
            "sgst": 0.0,
            "total_tax": total_tax,
            "total_amount": round(base_amount + total_tax, 2)
        }
    else:
        half_tax = round(total_tax / 2, 2)
        return {
            "base_amount": base_amount,
            "igst": 0.0,
            "cgst": half_tax,
            "sgst": half_tax,
            "total_tax": total_tax,
            "total_amount": round(base_amount + total_tax, 2)
        }