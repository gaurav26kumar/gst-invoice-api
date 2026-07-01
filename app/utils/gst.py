"""
Core GST calculation engine.

Handles:
- Standard CGST+SGST (intrastate) vs IGST (interstate)
- Cess (additional levy on top of GST, e.g. on tobacco, luxury cars)
- Reverse Charge Mechanism (RCM) — tax is computed and shown for record-keeping,
  but NOT collected by seller; buyer self-assesses and pays it directly to govt
- Export / SEZ supply — zero-rated; tax computed as 0 if "Without Payment of LUT/Bond",
  or computed normally if "With Payment of IGST" (still refundable to exporter)
"""

GST_SLABS = [0, 5, 12, 18, 28]


def calculate_line_item_tax(
    price: float,
    quantity: int,
    tax_slab: int,
    is_interstate: bool,
    cess_rate: float = 0.0,
) -> dict:
    """Calculates tax for a single invoice line item."""
    if tax_slab not in GST_SLABS:
        raise ValueError(f"Invalid tax slab. Must be one of {GST_SLABS}")

    base_amount = round(price * quantity, 2)
    total_gst = round(base_amount * tax_slab / 100, 2)
    cess_amount = round(base_amount * cess_rate / 100, 2)

    if is_interstate:
        cgst, sgst, igst = 0.0, 0.0, total_gst
    else:
        half = round(total_gst / 2, 2)
        cgst, sgst, igst = half, half, 0.0

    return {
        "base_amount": base_amount,
        "cgst": cgst,
        "sgst": sgst,
        "igst": igst,
        "cess_rate": cess_rate,
        "cess_amount": cess_amount,
        "total_tax": round(total_gst + cess_amount, 2),
        "line_total": round(base_amount + total_gst + cess_amount, 2),
    }


def apply_invoice_level_rules(
    line_items_totals: list[dict],
    is_reverse_charge: bool = False,
    is_export: bool = False,
    is_sez: bool = False,
    supply_type: str = "With Payment",  # "With Payment" | "Without Payment"
) -> dict:
    """
    Aggregates line items into invoice totals and applies invoice-level
    GST rules (RCM, export/SEZ zero-rating).
    """
    base_amount = round(sum(i["base_amount"] for i in line_items_totals), 2)
    cgst = round(sum(i["cgst"] for i in line_items_totals), 2)
    sgst = round(sum(i["sgst"] for i in line_items_totals), 2)
    igst = round(sum(i["igst"] for i in line_items_totals), 2)
    cess = round(sum(i["cess_amount"] for i in line_items_totals), 2)

    tax_label = "Forward Charge"
    tax_collected = True

    # Export / SEZ supplies are zero-rated under GST
    if is_export or is_sez:
        if supply_type == "Without Payment":
            # LUT/Bond route: no tax charged at all, claimed as ITC refund instead
            cgst = sgst = igst = cess = 0.0
            tax_label = "Export/SEZ - Without Payment (LUT)"
            tax_collected = False
        else:
            # IGST paid upfront, exporter claims refund later
            tax_label = "Export/SEZ - With Payment of IGST"
            tax_collected = True

    # Reverse Charge Mechanism: tax is shown on the invoice for compliance
    # records, but the SELLER does not collect it — buyer pays it directly.
    elif is_reverse_charge:
        tax_label = "RCM - Tax payable by recipient"
        tax_collected = False

    total_tax = round(cgst + sgst + igst + cess, 2)
    grand_total = round(base_amount + (total_tax if tax_collected else 0), 2)

    return {
        "base_amount": base_amount,
        "cgst": cgst,
        "sgst": sgst,
        "igst": igst,
        "cess": cess,
        "total_tax": total_tax,
        "tax_collected": tax_collected,
        "tax_label": tax_label,
        "grand_total": grand_total,
    }
