from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
import uuid

from app.database import get_db
from app.models.invoice import Invoice
from app.models.credit_debit_note import CreditDebitNote
from app.schemas.credit_debit_note import CreditDebitNoteCreate, CreditDebitNoteResponse

router = APIRouter(prefix="/api/notes", tags=["Credit/Debit Notes"])


def generate_note_number(note_type: str):
    prefix = "CN" if note_type == "Credit" else "DN"
    return f"{prefix}-{uuid.uuid4().hex[:8].upper()}"


@router.post("/", response_model=CreditDebitNoteResponse, status_code=201)
def create_note(payload: CreditDebitNoteCreate, db: Session = Depends(get_db)):
    invoice = db.query(Invoice).filter(Invoice.id == payload.reference_invoice_id).first()
    if not invoice:
        raise HTTPException(status_code=404, detail="Referenced invoice not found")

    # Credit note reduces buyer's liability -> negative amounts
    # Debit note increases buyer's liability -> positive amounts
    sign = -1 if payload.note_type == "Credit" else 1

    note = CreditDebitNote(
        note_number=generate_note_number(payload.note_type),
        note_type=payload.note_type,
        reference_invoice_id=payload.reference_invoice_id,
        reason=payload.reason,
        base_amount=sign * invoice.base_amount,
        cgst=sign * invoice.cgst,
        sgst=sign * invoice.sgst,
        igst=sign * invoice.igst,
        cess=sign * invoice.cess,
        total_tax=sign * invoice.total_tax,
        grand_total=sign * invoice.grand_total,
    )
    db.add(note)
    db.commit()
    db.refresh(note)
    return note


@router.get("/", response_model=List[CreditDebitNoteResponse])
def list_notes(db: Session = Depends(get_db)):
    return db.query(CreditDebitNote).order_by(CreditDebitNote.created_at.desc()).all()


@router.get("/{note_id}", response_model=CreditDebitNoteResponse)
def get_note(note_id: int, db: Session = Depends(get_db)):
    note = db.query(CreditDebitNote).filter(CreditDebitNote.id == note_id).first()
    if not note:
        raise HTTPException(status_code=404, detail="Note not found")
    return note


@router.delete("/{note_id}", status_code=204)
def delete_note(note_id: int, db: Session = Depends(get_db)):
    note = db.query(CreditDebitNote).filter(CreditDebitNote.id == note_id).first()
    if not note:
        raise HTTPException(status_code=404, detail="Note not found")
    db.delete(note)
    db.commit()
