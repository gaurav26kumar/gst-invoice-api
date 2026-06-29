from fastapi import FastAPI
from app.database import engine, Base
from app.routers import invoices

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="GST Invoice Management API",
    description="REST API for creating and managing GST-compliant invoices with automatic CGST/SGST/IGST calculation",
    version="1.0.0",
    contact={"name": "Built for GSTN Internship"}
)

app.include_router(invoices.router)

@app.get("/", tags=["Health"])
def root():
    return {
        "status": "running",
        "message": "GST Invoice Management API",
        "docs": "/docs"
    }

@app.get("/validate-gstin/{gstin}", tags=["Utilities"])
def validate_gstin_endpoint(gstin: str):
    from app.utils.gst import validate_gstin
    valid = validate_gstin(gstin)
    return {
        "gstin": gstin,
        "valid": valid,
        "message": "Valid GSTIN format" if valid else "Invalid GSTIN format"
    }