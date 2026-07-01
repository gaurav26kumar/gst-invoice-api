from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware

from app.database import engine, Base
from app.routers import invoices, transport, credit_debit_notes

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="GST Invoice Management API",
    description="REST API for GST-compliant invoicing — multi-item invoices, CGST/SGST/IGST + Cess calculation, "
                "Reverse Charge, Export/SEZ, e-Way Bill transport details, and Credit/Debit Notes.",
    version="2.0.0",
    contact={"name": "Built for GSTN Internship"},
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(invoices.router)
app.include_router(transport.router)
app.include_router(credit_debit_notes.router)


@app.get("/api/health", tags=["Health"])
def health():
    return {"status": "running", "message": "GST Invoice Management API", "docs": "/docs"}


@app.get("/api/validate-gstin/{gstin}", tags=["Utilities"])
def validate_gstin_endpoint(gstin: str):
    from app.schemas.invoice import validate_gstin_format
    from app.utils.states import get_state_from_gstin
    valid = validate_gstin_format(gstin)
    return {
        "gstin": gstin,
        "valid": valid,
        "state": get_state_from_gstin(gstin) if valid else None,
        "message": "Valid GSTIN format" if valid else "Invalid GSTIN format",
    }


@app.get("/api/state-from-pin/{pin_code}", tags=["Utilities"])
def state_from_pin_endpoint(pin_code: str):
    from app.utils.states import get_state_from_pin
    return {"pin_code": pin_code, "state": get_state_from_pin(pin_code)}


# Serve the frontend dashboard (mounted last so it doesn't shadow /api routes)
app.mount("/", StaticFiles(directory="frontend", html=True), name="frontend")
