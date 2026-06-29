<div align="center">

# 🧾 GST Invoice Management API

**A production-ready REST API for GST-compliant invoice management built for Indian businesses.**

Automatically calculates CGST, SGST, and IGST · Validates GSTIN format · Generates tax summaries

[![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=flat&logo=python&logoColor=white)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.138-009688?style=flat&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)
[![SQLAlchemy](https://img.shields.io/badge/SQLAlchemy-2.0-D71F00?style=flat)](https://sqlalchemy.org)
[![License](https://img.shields.io/badge/License-MIT-green?style=flat)](LICENSE)

</div>

---

## What it does

India's GST system requires every B2B invoice to correctly split tax into CGST + SGST (intrastate) or apply IGST (interstate) — and the split changes based on the tax slab. Doing this manually is error-prone and slow.

This API handles it automatically. Send item details → get a fully calculated, GST-compliant invoice back.

---

## Features

- **Auto GST calculation** — detects intrastate vs interstate, applies the right split across all 4 slabs (5%, 12%, 18%, 28%)
- **GSTIN validation** — regex-based format check for all 15-character GSTINs before they hit the database
- **Invoice CRUD** — create, retrieve, and delete invoices with persistent SQLite storage
- **Smart filtering** — filter invoices by tax slab or date range
- **Tax summary report** — aggregate CGST, SGST, IGST, and total revenue across all invoices
- **Swagger UI** — fully interactive API docs auto-generated at `/docs`, zero setup

---

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Framework | FastAPI |
| ORM | SQLAlchemy 2.0 |
| Database | SQLite |
| Validation | Pydantic v2 |
| Server | Uvicorn |
| Language | Python 3.10+ |

---

## Getting Started

### Prerequisites
- Python 3.10+
- pip

### Installation

```bash
# Clone the repository
git clone https://github.com/yourusername/gst-invoice-api.git
cd gst-invoice-api

# Create and activate virtual environment
python -m venv venv
venv\Scripts\activate        # Windows
source venv/bin/activate     # Mac/Linux

# Install dependencies
pip install fastapi uvicorn sqlalchemy pydantic python-dateutil
```

### Run

```bash
uvicorn app.main:app --reload
```

Open `http://localhost:8000/docs` — the Swagger UI loads with all endpoints ready to test.

---

## API Reference

### Invoices

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/invoices/` | Create a new GST invoice |
| `GET` | `/invoices/` | List all invoices |
| `GET` | `/invoices/summary` | Aggregate tax report |
| `GET` | `/invoices/{id}` | Fetch a single invoice |
| `DELETE` | `/invoices/{id}` | Delete an invoice |

### Utilities

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/validate-gstin/{gstin}` | Validate a GSTIN format |
| `GET` | `/` | Health check |

### Query Parameters (GET /invoices/)

| Parameter | Type | Description |
|-----------|------|-------------|
| `tax_slab` | int | Filter by slab: `5`, `12`, `18`, or `28` |
| `start_date` | date | Filter from date (`YYYY-MM-DD`) |
| `end_date` | date | Filter to date (`YYYY-MM-DD`) |

---

## Example

**Request — Create Invoice**

```bash
POST /invoices/
```

```json
{
  "seller_gstin": "27AAPFU0939F1ZV",
  "buyer_gstin": "29AAPFU0939F1ZV",
  "buyer_name": "Reliance Industries Ltd",
  "item_name": "Office Chair",
  "hsn_code": "9401",
  "quantity": 10,
  "unit_price": 5000,
  "tax_slab": 18,
  "is_interstate": true
}
```

**Response — 201 Created**

```json
{
  "id": 1,
  "invoice_number": "INV-7438EC6E",
  "seller_gstin": "27AAPFU0939F1ZV",
  "buyer_gstin": "29AAPFU0939F1ZV",
  "buyer_name": "Reliance Industries Ltd",
  "item_name": "Office Chair",
  "hsn_code": "9401",
  "quantity": 10,
  "unit_price": 5000.0,
  "tax_slab": 18,
  "is_interstate": true,
  "base_amount": 50000.0,
  "cgst": 0.0,
  "sgst": 0.0,
  "igst": 9000.0,
  "total_tax": 9000.0,
  "total_amount": 59000.0,
  "created_at": "2026-06-29T11:57:27"
}
```

---

## GST Calculation Logic

```
Intrastate transaction (same state):
  CGST = (base_amount × tax_slab%) / 2
  SGST = (base_amount × tax_slab%) / 2
  IGST = 0

Interstate transaction (different states):
  CGST = 0
  SGST = 0
  IGST = base_amount × tax_slab%
```

State is determined by the first 2 digits of the GSTIN (state code). The `is_interstate` flag lets the caller explicitly declare transaction type.

---

## Project Structure

```
gst-invoice-api/
├── app/
│   ├── main.py              # FastAPI app, route registration
│   ├── database.py          # SQLAlchemy engine and session
│   ├── models/
│   │   └── invoice.py       # Database table definition
│   ├── schemas/
│   │   └── invoice.py       # Pydantic request/response models
│   ├── routers/
│   │   └── invoices.py      # All invoice endpoints
│   └── utils/
│       └── gst.py           # GST calculation and GSTIN validation
└── README.md
```

---

## Validation Rules

- **GSTIN** — must match the official 15-character format: `[2-digit state][5-char PAN][4-digit][1-char][1-char]Z[1-char]`
- **Tax slab** — must be one of `5`, `12`, `18`, `28`
- **Quantity** — must be a positive integer
- **Unit price** — must be a positive number
- Invalid inputs return `422 Unprocessable Entity` with field-level error details

---

## Roadmap

- [ ] PDF invoice generation
- [ ] Multi-item invoices
- [ ] GSTR-1 return filing format export
- [ ] Authentication with API keys
- [ ] PostgreSQL support for production deployments

---

<div align="center">

Built with FastAPI · Designed for GSTN internship application

</div>