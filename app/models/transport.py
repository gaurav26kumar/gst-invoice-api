from sqlalchemy import Column, Integer, String, Float, ForeignKey, Date
from sqlalchemy.orm import relationship
from app.database import Base


class Transport(Base):
    """
    Transport / e-way bill details for an invoice.
    One invoice has at most one transport record (1:1) — matches how
    e-way bills work in practice, one per shipped consignment/invoice.
    """
    __tablename__ = "transport"

    id = Column(Integer, primary_key=True, index=True)
    invoice_id = Column(Integer, ForeignKey("invoices.id"), unique=True, nullable=False)

    mode = Column(String)              # Road | Rail | Air | Ship
    vehicle_no = Column(String, nullable=True)
    vehicle_type = Column(String, nullable=True)   # Regular | ODC (over dimensional cargo)

    transporter_gstin = Column(String(15), nullable=True)
    transporter_name = Column(String, nullable=True)
    transporter_place = Column(String, nullable=True)

    distance_km = Column(Float, nullable=True)
    from_location = Column(String)
    to_location = Column(String)

    eway_bill_no = Column(String, nullable=True, index=True)
    eway_bill_date = Column(Date, nullable=True)
    eway_bill_expiry = Column(Date, nullable=True)

    invoice = relationship("Invoice", back_populates="transport")
