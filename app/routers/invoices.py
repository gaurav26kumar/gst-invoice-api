from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import Response
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import func
from typing import List, Optional
from datetime import date
import uuid

from app.database import get_db
from app.models.invoice import Invoice, InvoiceItem
from app.models.transport import Transport
from app.schemas.invoice import InvoiceCreate, InvoiceResponse, InvoiceSummary
from app.utils.gst import calculate_line_item_tax, apply_invoice_level_rules, GST_SLABS
from app.utils.states import is_interstate_transaction, get_state_from_gstin, get_state_from_pin
from app.utils.pdf import generate_invoice_pdf

router = APIRouter(prefix="/invoices", tags=["Invoices"])


def generate_invoice_number():
    return f"INV-{uuid.uuid4().hex[:8].upper()}"


@router.post("/", response_model=InvoiceResponse, status_code=201)
def create_invoice(payload: InvoiceCreate, db: Session = Depends(get_db)):
    # Determine interstate status from GSTIN state codes (more reliable than a manual flag)
    is_interstate = is_interstate_transaction(payload.seller_gstin, payload.buyer_gstin)

    # Determine place of supply: explicit value > PIN code lookup > buyer's GSTIN state
    if payload.place_of_supply:
        place_of_supply = payload.place_of_supply
    elif payload.buyer_pin_code:
        place_of_supply = get_state_from_pin(payload.buyer_pin_code)
    else:
        place_of_supply = get_state_from_gstin(payload.buyer_gstin)

    # Calculate tax per line item
    item_calcs = []
    for item in payload.items:
        calc = calculate_line_item_tax(
            price=item.unit_price,
            quantity=item.quantity,
            tax_slab=item.tax_slab,
            is_interstate=is_interstate,
            cess_rate=item.cess_rate,
        )
        item_calcs.append((item, calc))

    # Aggregate + apply invoice-level rules (RCM / export / SEZ)
    totals = apply_invoice_level_rules(
        [calc for _, calc in item_calcs],
        is_reverse_charge=payload.is_reverse_charge,
        is_export=payload.is_export,
        is_sez=payload.is_sez,
        supply_type=payload.supply_type or "With Payment",
    )

    invoice = Invoice(
        invoice_number=generate_invoice_number(),
        seller_gstin=payload.seller_gstin,
        buyer_gstin=payload.buyer_gstin,
        buyer_name=payload.buyer_name,
        is_interstate=is_interstate,
        place_of_supply=place_of_supply,
        is_reverse_charge=payload.is_reverse_charge,
        is_export=payload.is_export,
        is_sez=payload.is_sez,
        supply_type=payload.supply_type,
        lut_number=payload.lut_number,
        shipping_bill_no=payload.shipping_bill_no,
        port_code=payload.port_code,
        **totals,
    )
    db.add(invoice)
    db.commit()
    db.refresh(invoice)

    for item, calc in item_calcs:
        calc = {k: v for k, v in calc.items() if k != "cess_rate"}  # cess_rate set explicitly below
        db_item = InvoiceItem(
            invoice_id=invoice.id,
            item_name=item.item_name,
            hsn_code=item.hsn_code,
            quantity=item.quantity,
            unit_price=item.unit_price,
            tax_slab=item.tax_slab,
            cess_rate=item.cess_rate,
            **calc,
        )
        db.add(db_item)
    db.commit()
    db.refresh(invoice)

    return invoice


@router.get("/", response_model=List[InvoiceResponse])
def list_invoices(
    tax_slab: Optional[int] = Query(None, description="Filter by any item's tax slab: 0, 5, 12, 18, 28"),
    start_date: Optional[date] = Query(None, description="Filter from date (YYYY-MM-DD)"),
    end_date: Optional[date] = Query(None, description="Filter to date (YYYY-MM-DD)"),
    is_export: Optional[bool] = Query(None, description="Filter export invoices"),
    is_reverse_charge: Optional[bool] = Query(None, description="Filter RCM invoices"),
    db: Session = Depends(get_db),
):
    query = db.query(Invoice).options(joinedload(Invoice.items))

    if tax_slab is not None:
        if tax_slab not in GST_SLABS:
            raise HTTPException(400, f"Invalid tax slab. Valid: {GST_SLABS}")
        query = query.join(InvoiceItem).filter(InvoiceItem.tax_slab == tax_slab)
    if start_date:
        query = query.filter(Invoice.created_at >= start_date)
    if end_date:
        query = query.filter(Invoice.created_at <= end_date)
    if is_export is not None:
        query = query.filter(Invoice.is_export == is_export)
    if is_reverse_charge is not None:
        query = query.filter(Invoice.is_reverse_charge == is_reverse_charge)

    return query.order_by(Invoice.created_at.desc()).distinct().all()


@router.get("/summary", response_model=InvoiceSummary)
def get_summary(db: Session = Depends(get_db)):
    result = db.query(
        func.count(Invoice.id),
        func.sum(Invoice.base_amount),
        func.sum(Invoice.cgst),
        func.sum(Invoice.sgst),
        func.sum(Invoice.igst),
        func.sum(Invoice.cess),
        func.sum(Invoice.total_tax),
        func.sum(Invoice.grand_total),
    ).first()
    return {
        "total_invoices": result[0] or 0,
        "total_base_amount": round(result[1] or 0, 2),
        "total_cgst": round(result[2] or 0, 2),
        "total_sgst": round(result[3] or 0, 2),
        "total_igst": round(result[4] or 0, 2),
        "total_cess": round(result[5] or 0, 2),
        "total_tax_collected": round(result[6] or 0, 2),
        "total_revenue": round(result[7] or 0, 2),
    }


@router.get("/{invoice_id}", response_model=InvoiceResponse)
def get_invoice(invoice_id: int, db: Session = Depends(get_db)):
    invoice = db.query(Invoice).options(joinedload(Invoice.items)).filter(Invoice.id == invoice_id).first()
    if not invoice:
        raise HTTPException(status_code=404, detail="Invoice not found")
    return invoice


@router.get("/{invoice_id}/pdf")
def download_invoice_pdf(invoice_id: int, db: Session = Depends(get_db)):
    invoice = db.query(Invoice).options(joinedload(Invoice.items)).filter(Invoice.id == invoice_id).first()
    if not invoice:
        raise HTTPException(status_code=404, detail="Invoice not found")

    transport = db.query(Transport).filter(Transport.invoice_id == invoice_id).first()
    pdf_bytes = generate_invoice_pdf(invoice, transport)

    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="{invoice.invoice_number}.pdf"'},
    )


@router.delete("/{invoice_id}", status_code=204)
def delete_invoice(invoice_id: int, db: Session = Depends(get_db)):
    invoice = db.query(Invoice).filter(Invoice.id == invoice_id).first()
    if not invoice:
        raise HTTPException(status_code=404, detail="Invoice not found")
    db.delete(invoice)
    db.commit()
