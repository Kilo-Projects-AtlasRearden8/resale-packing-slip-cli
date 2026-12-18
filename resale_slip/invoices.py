"""Printable HTML invoice rendering."""

from __future__ import annotations

import html

from .models import Order


def _item_rows(order: Order) -> str:
    rows: list[str] = []
    for index, item in enumerate(order.items, start=1):
        try:
            unit = float(item.price)
        except ValueError:
            unit = 0.0
        line = unit * item.quantity
        rows.append(
            f"<tr>"
            f"<td>{index}</td>"
            f"<td>{html.escape(item.title)}</td>"
            f"<td>{html.escape(item.sku)}</td>"
            f"<td style='text-align:center'>{item.quantity}</td>"
            f"<td style='text-align:right'>{html.escape(f'{unit:.2f}')}</td>"
            f"<td style='text-align:right'>{html.escape(f'{line:.2f}')}</td>"
            f"</tr>"
        )
    return "\n".join(rows)


def invoice_html(order: Order) -> str:
    """Return a printable HTML invoice for an order."""
    items_html = _item_rows(order) if order.items else "<tr><td colspan='6'>No items recorded.</td></tr>"
    notes_html = (
        f"<p><strong>Notes:</strong> {html.escape(order.notes)}</p>" if order.notes else ""
    )
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Invoice - {html.escape(order.order_id)}</title>
<style>
  @media print {{
    body {{ margin: 0; }}
    .no-print {{ display: none; }}
  }}
  body {{ font-family: Arial, Helvetica, sans-serif; font-size: 12px; color: #111; padding: 20px; }}
  .invoice {{ border: 2px solid #111; padding: 20px; max-width: 720px; }}
  .header {{ display: flex; justify-content: space-between; align-items: center; margin-bottom: 20px; }}
  .company {{ font-size: 18px; font-weight: bold; letter-spacing: 2px; text-transform: uppercase; }}
  .doc-type {{ font-size: 16px; font-weight: bold; border: 1px solid #111; padding: 6px 12px; }}
  .meta {{ display: flex; justify-content: space-between; margin-bottom: 20px; font-size: 12px; }}
  .meta div {{ margin-right: 24px; }}
  table {{ width: 100%; border-collapse: collapse; margin-bottom: 16px; }}
  th {{ background: #eee; border: 1px solid #999; text-align: left; padding: 6px 8px; font-size: 11px; text-transform: uppercase; }}
  td {{ border: 1px solid #999; padding: 6px 8px; font-size: 12px; }}
  .total {{ display: flex; justify-content: flex-end; margin-bottom: 20px; font-size: 13px; font-weight: bold; }}
  .notes {{ margin-top: 16px; font-size: 12px; }}
  .footer {{ margin-top: 24px; font-size: 10px; color: #555; border-top: 1px solid #999; padding-top: 8px; }}
  .no-print {{ margin-top: 16px; text-align: center; }}
  .no-print button {{ padding: 8px 16px; font-size: 12px; cursor: pointer; }}
</style>
</head>
<body>
<div class="invoice">
  <div class="header">
    <div class="company">Asdale Dynamics</div>
    <div class="doc-type">Invoice</div>
  </div>
  <div class="meta">
    <div><strong>Invoice #:</strong> {html.escape(order.order_id)}</div>
    <div><strong>Platform:</strong> {html.escape(order.platform.title())}</div>
    <div><strong>Buyer:</strong> {html.escape(order.buyer)}</div>
    <div><strong>Date:</strong> {html.escape(order.created_at or order.ship_date or "")}</div>
  </div>
  <table>
    <thead>
      <tr>
        <th>#</th>
        <th>Item</th>
        <th>SKU</th>
        <th>Qty</th>
        <th>Unit Price</th>
        <th>Total</th>
      </tr>
    </thead>
    <tbody>
      {items_html}
    </tbody>
  </table>
  <div class="total">Order total: {html.escape(order.subtotal())}</div>
  {notes_html}
  <div class="footer">
    Invoice generated locally by resale-slip. No data leaves this computer.
  </div>
</div>
<div class="no-print">
  <button onclick="window.print()">Print this invoice</button>
</div>
</body>
</html>
"""
