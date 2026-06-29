from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List, Optional
from datetime import date
import uuid

from app.database import get_db
from app.models.invoice import Invoice
from app.schemas.invoice import InvoiceCreate, InvoiceResponse, InvoiceSummary
from app.utils.gst import calculate_gst, GST_SLABS

router = APIRouter(prefix="/invoices", tags=["Invoices"])

def generate_invoice_number():
    return f"INV-{uuid.uuid4().hex[:8].upper()}"

@router.post("/", response_model=InvoiceResponse, status_code=201)
def create_invoice(payload: InvoiceCreate, db: Session = Depends(get_db)):
    tax_breakdown = calculate_gst(
        payload.unit_price, payload.quantity,
        payload.tax_slab, payload.is_interstate
    )
    invoice = Invoice(
        invoice_number=generate_invoice_number(),
        **payload.dict(),
        **tax_breakdown
    )
    db.add(invoice)
    db.commit()
    db.refresh(invoice)
    return invoice

@router.get("/", response_model=List[InvoiceResponse])
def list_invoices(
    tax_slab: Optional[int] = Query(None, description="Filter by tax slab: 5, 12, 18, 28"),
    start_date: Optional[date] = Query(None, description="Filter from date (YYYY-MM-DD)"),
    end_date: Optional[date] = Query(None, description="Filter to date (YYYY-MM-DD)"),
    db: Session = Depends(get_db)
):
    query = db.query(Invoice)
    if tax_slab:
        if tax_slab not in GST_SLABS:
            raise HTTPException(400, f"Invalid tax slab. Valid: {GST_SLABS}")
        query = query.filter(Invoice.tax_slab == tax_slab)
    if start_date:
        query = query.filter(Invoice.created_at >= start_date)
    if end_date:
        query = query.filter(Invoice.created_at <= end_date)
    return query.order_by(Invoice.created_at.desc()).all()

@router.get("/summary", response_model=InvoiceSummary)
def get_summary(db: Session = Depends(get_db)):
    result = db.query(
        func.count(Invoice.id),
        func.sum(Invoice.base_amount),
        func.sum(Invoice.cgst),
        func.sum(Invoice.sgst),
        func.sum(Invoice.igst),
        func.sum(Invoice.total_tax),
        func.sum(Invoice.total_amount)
    ).first()
    return {
        "total_invoices": result[0] or 0,
        "total_base_amount": round(result[1] or 0, 2),
        "total_cgst": round(result[2] or 0, 2),
        "total_sgst": round(result[3] or 0, 2),
        "total_igst": round(result[4] or 0, 2),
        "total_tax_collected": round(result[5] or 0, 2),
        "total_revenue": round(result[6] or 0, 2),
    }

@router.get("/{invoice_id}", response_model=InvoiceResponse)
def get_invoice(invoice_id: int, db: Session = Depends(get_db)):
    invoice = db.query(Invoice).filter(Invoice.id == invoice_id).first()
    if not invoice:
        raise HTTPException(status_code=404, detail="Invoice not found")
    return invoice

@router.delete("/{invoice_id}", status_code=204)
def delete_invoice(invoice_id: int, db: Session = Depends(get_db)):
    invoice = db.query(Invoice).filter(Invoice.id == invoice_id).first()
    if not invoice:
        raise HTTPException(status_code=404, detail="Invoice not found")
    db.delete(invoice)
    db.commit()