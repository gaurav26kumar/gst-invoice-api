from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.invoice import Invoice
from app.models.transport import Transport
from app.schemas.transport import TransportCreate, TransportResponse

router = APIRouter(prefix="/api/invoice", tags=["Transport"])


@router.post("/{invoice_id}/transport", response_model=TransportResponse, status_code=201)
def add_transport(invoice_id: int, payload: TransportCreate, db: Session = Depends(get_db)):
    invoice = db.query(Invoice).filter(Invoice.id == invoice_id).first()
    if not invoice:
        raise HTTPException(status_code=404, detail="Invoice not found")

    existing = db.query(Transport).filter(Transport.invoice_id == invoice_id).first()
    if existing:
        raise HTTPException(status_code=400, detail="Transport details already exist for this invoice. Use PUT to update.")

    transport = Transport(invoice_id=invoice_id, **payload.dict())
    db.add(transport)
    db.commit()
    db.refresh(transport)
    return transport


@router.get("/{invoice_id}/transport", response_model=TransportResponse)
def get_transport(invoice_id: int, db: Session = Depends(get_db)):
    transport = db.query(Transport).filter(Transport.invoice_id == invoice_id).first()
    if not transport:
        raise HTTPException(status_code=404, detail="No transport details found for this invoice")
    return transport


@router.put("/{invoice_id}/transport", response_model=TransportResponse)
def update_transport(invoice_id: int, payload: TransportCreate, db: Session = Depends(get_db)):
    transport = db.query(Transport).filter(Transport.invoice_id == invoice_id).first()
    if not transport:
        raise HTTPException(status_code=404, detail="No transport details found for this invoice")

    for key, value in payload.dict().items():
        setattr(transport, key, value)
    db.commit()
    db.refresh(transport)
    return transport


@router.delete("/{invoice_id}/transport", status_code=204)
def delete_transport(invoice_id: int, db: Session = Depends(get_db)):
    transport = db.query(Transport).filter(Transport.invoice_id == invoice_id).first()
    if not transport:
        raise HTTPException(status_code=404, detail="No transport details found for this invoice")
    db.delete(transport)
    db.commit()
