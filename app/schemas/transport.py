from pydantic import BaseModel, field_validator
from typing import Optional
from datetime import date

TRANSPORT_MODES = ["Road", "Rail", "Air", "Ship"]
VEHICLE_TYPES = ["Regular", "ODC"]


class TransportCreate(BaseModel):
    mode: str
    vehicle_no: Optional[str] = None
    vehicle_type: Optional[str] = "Regular"

    transporter_gstin: Optional[str] = None
    transporter_name: Optional[str] = None
    transporter_place: Optional[str] = None

    distance_km: Optional[float] = None
    from_location: str
    to_location: str

    eway_bill_no: Optional[str] = None
    eway_bill_date: Optional[date] = None
    eway_bill_expiry: Optional[date] = None

    @field_validator('mode')
    @classmethod
    def valid_mode(cls, v):
        if v not in TRANSPORT_MODES:
            raise ValueError(f"mode must be one of {TRANSPORT_MODES}")
        return v

    @field_validator('vehicle_type')
    @classmethod
    def valid_vehicle_type(cls, v):
        if v is not None and v not in VEHICLE_TYPES:
            raise ValueError(f"vehicle_type must be one of {VEHICLE_TYPES}")
        return v


class TransportResponse(BaseModel):
    id: int
    invoice_id: int
    mode: str
    vehicle_no: Optional[str]
    vehicle_type: Optional[str]
    transporter_gstin: Optional[str]
    transporter_name: Optional[str]
    transporter_place: Optional[str]
    distance_km: Optional[float]
    from_location: str
    to_location: str
    eway_bill_no: Optional[str]
    eway_bill_date: Optional[date]
    eway_bill_expiry: Optional[date]

    class Config:
        from_attributes = True
