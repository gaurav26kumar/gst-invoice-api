"""
Generates a GST-compliant invoice PDF using WeasyPrint (HTML/CSS -> PDF).
This mirrors the layout style used on official e-invoice/e-way bill portals:
clean table-based layout, no heavy graphics, fast to render.
"""

from weasyprint import HTML
from io import BytesIO


def _row(label: str, value: str) -> str:
    return f'<tr><td class="label">{label}</td><td class="value">{value}</td></tr>'


def _items_table(items) -> str:
    rows = ""
    for idx, item in enumerate(items, start=1):
        rows += f"""
        <tr>
            <td>{idx}</td>
            <td>{item.item_name}</td>
            <td>{item.hsn_code}</td>
            <td class="num">{item.quantity}</td>
            <td class="num">{item.unit_price:,.2f}</td>
            <td class="num">{item.base_amount:,.2f}</td>
            <td class="num">{item.tax_slab}%</td>
            <td class="num">{item.cgst:,.2f}</td>
            <td class="num">{item.sgst:,.2f}</td>
            <td class="num">{item.igst:,.2f}</td>
            <td class="num">{item.cess_amount:,.2f}</td>
            <td class="num">{item.line_total:,.2f}</td>
        </tr>"""
    return rows


def generate_invoice_pdf(invoice, transport=None) -> bytes:
    """Builds the HTML invoice and renders it to PDF bytes."""

    badge = ""
    if invoice.is_reverse_charge:
        badge = '<span class="badge badge-rcm">REVERSE CHARGE (RCM) — Tax payable by recipient</span>'
    elif invoice.is_export or invoice.is_sez:
        badge = f'<span class="badge badge-export">{invoice.tax_label}</span>'

    transport_section = ""
    if transport:
        transport_section = f"""
        <div class="section">
            <h3>Transport / e-Way Bill Details</h3>
            <table class="meta-table">
                {_row("Mode", transport.mode)}
                {_row("Vehicle No.", transport.vehicle_no or "—")}
                {_row("Vehicle Type", transport.vehicle_type or "—")}
                {_row("Transporter", f"{transport.transporter_name or '—'} ({transport.transporter_gstin or '—'})")}
                {_row("From &rarr; To", f"{transport.from_location} &rarr; {transport.to_location}")}
                {_row("Distance", f"{transport.distance_km} km" if transport.distance_km else "—")}
                {_row("e-Way Bill No.", transport.eway_bill_no or "—")}
                {_row("e-Way Bill Date", str(transport.eway_bill_date) if transport.eway_bill_date else "—")}
                {_row("Valid Until", str(transport.eway_bill_expiry) if transport.eway_bill_expiry else "—")}
            </table>
        </div>"""

    export_section = ""
    if invoice.is_export or invoice.is_sez:
        export_section = f"""
        <div class="section">
            <h3>Export / SEZ Details</h3>
            <table class="meta-table">
                {_row("Supply Type", invoice.supply_type or "—")}
                {_row("LUT Number", invoice.lut_number or "—")}
                {_row("Shipping Bill No.", invoice.shipping_bill_no or "—")}
                {_row("Port Code", invoice.port_code or "—")}
            </table>
        </div>"""

    html_content = f"""
    <html>
    <head>
    <style>
        @page {{ size: A4; margin: 1.5cm; }}
        body {{ font-family: 'DejaVu Sans', Arial, sans-serif; font-size: 10pt; color: #1a1a1a; }}
        .header {{ display: flex; justify-content: space-between; border-bottom: 2px solid #1a1a1a; padding-bottom: 10px; margin-bottom: 15px; }}
        .header h1 {{ font-size: 16pt; margin: 0; }}
        .header .inv-no {{ font-size: 11pt; color: #444; }}
        .badge {{ display: inline-block; padding: 4px 10px; font-size: 9pt; font-weight: bold; border-radius: 3px; margin-bottom: 10px; }}
        .badge-rcm {{ background: #fff3cd; color: #856404; border: 1px solid #ffe69c; }}
        .badge-export {{ background: #d1ecf1; color: #0c5460; border: 1px solid #bee5eb; }}
        .parties {{ display: flex; justify-content: space-between; margin-bottom: 15px; }}
        .party {{ width: 48%; }}
        .party h4 {{ margin: 0 0 5px 0; font-size: 9pt; text-transform: uppercase; color: #666; }}
        .party p {{ margin: 2px 0; font-size: 10pt; }}
        table.items {{ width: 100%; border-collapse: collapse; margin-bottom: 15px; }}
        table.items th, table.items td {{ border: 1px solid #ccc; padding: 5px 6px; font-size: 8.5pt; }}
        table.items th {{ background: #2c3e50; color: white; font-weight: 600; text-align: left; }}
        table.items td.num {{ text-align: right; }}
        .totals {{ width: 45%; margin-left: auto; border-collapse: collapse; }}
        .totals td {{ padding: 4px 8px; font-size: 9.5pt; }}
        .totals .label {{ text-align: left; color: #444; }}
        .totals .value {{ text-align: right; font-weight: 600; }}
        .totals .grand {{ border-top: 2px solid #1a1a1a; font-size: 12pt; }}
        .section {{ margin-top: 15px; }}
        .section h3 {{ font-size: 10pt; border-bottom: 1px solid #ccc; padding-bottom: 3px; }}
        table.meta-table {{ width: 100%; border-collapse: collapse; }}
        table.meta-table td {{ padding: 3px 6px; font-size: 9pt; }}
        table.meta-table .label {{ color: #666; width: 35%; }}
        .footer {{ margin-top: 25px; font-size: 8pt; color: #888; text-align: center; }}
    </style>
    </head>
    <body>
        <div class="header">
            <div>
                <h1>TAX INVOICE</h1>
                <div class="inv-no">Invoice No: {invoice.invoice_number}</div>
            </div>
            <div style="text-align:right;">
                <div>Date: {invoice.created_at.strftime('%d-%m-%Y') if invoice.created_at else '—'}</div>
                <div>Place of Supply: {invoice.place_of_supply or '—'}</div>
            </div>
        </div>

        {badge}

        <div class="parties">
            <div class="party">
                <h4>Seller (GSTIN)</h4>
                <p>{invoice.seller_gstin}</p>
            </div>
            <div class="party">
                <h4>Buyer</h4>
                <p>{invoice.buyer_name}</p>
                <p>GSTIN: {invoice.buyer_gstin}</p>
            </div>
        </div>

        <table class="items">
            <tr>
                <th>#</th><th>Item</th><th>HSN</th><th>Qty</th><th>Rate</th><th>Taxable Value</th>
                <th>Tax %</th><th>CGST</th><th>SGST</th><th>IGST</th><th>Cess</th><th>Total</th>
            </tr>
            {_items_table(invoice.items)}
        </table>

        <table class="totals">
            {_row("Taxable Value", f"&#8377; {invoice.base_amount:,.2f}")}
            {_row("CGST", f"&#8377; {invoice.cgst:,.2f}")}
            {_row("SGST", f"&#8377; {invoice.sgst:,.2f}")}
            {_row("IGST", f"&#8377; {invoice.igst:,.2f}")}
            {_row("Cess", f"&#8377; {invoice.cess:,.2f}")}
            <tr class="grand">
                <td class="label">Grand Total</td>
                <td class="value">&#8377; {invoice.grand_total:,.2f}</td>
            </tr>
        </table>

        {export_section}
        {transport_section}

        <div class="footer">This is a system-generated invoice and does not require a physical signature.</div>
    </body>
    </html>
    """

    pdf_bytes = HTML(string=html_content).write_pdf()
    return pdf_bytes
