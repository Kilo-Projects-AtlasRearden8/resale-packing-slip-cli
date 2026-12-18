"""Printable HTML packing slip rendering."""

from __future__ import annotations

import html

from .models import Order


def _item_rows(order: Order) -> str:
    rows: list[str] = []
    for index, item in enumerate(order.items, start=1):
        rows.append(
            f"<tr>"
            f"<td>{index}</td>"
            f"<td>{html.escape(item.title)}</td>"
            f"<td>{html.escape(item.sku)}</td>"
            f"<td style='text-align:center'>{item.quantity}</td>"
            f"<td>{html.escape(item.condition)}</td>"
            f"<td style='text-align:right'>{html.escape(item.price)}</td>"
            f"</tr>"
        )
    return "\n".join(rows)


def packing_slip_html(order: Order) -> str:
    """Return a printable HTML packing slip for an order."""
    items_html = _item_rows(order) if order.items else "<tr><td colspan='6'>No items recorded.</td></tr>"
    notes_html = (
        f"<p><strong>Notes:</strong> {html.escape(order.notes)}</p>" if order.notes else ""
    )
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Packing Slip - {html.escape(order.order_id)}</title>
<style>
  @media print {{
    body {{ margin: 0; }}
    .no-print {{ display: none; }}
  }}
  body {{ font-family: Arial, Helvetica, sans-serif; font-size: 12px; color: #111; padding: 20px; }}
  .slip {{ border: 2px solid #111; padding: 20px; max-width: 720px; }}
  .header {{ display: flex; justify-content: space-between; align-items: center; margin-bottom: 20px; }}
  .company {{ font-size: 18px; font-weight: bold; letter-spacing: 2px; text-transform: uppercase; }}
  .doc-type {{ font-size: 14px; font-weight: bold; border: 1px solid #111; padding: 6px 12px; }}
  .meta {{ display: flex; justify-content: space-between; margin-bottom: 16px; font-size: 12px; }}
  .meta div {{ margin-right: 24px; }}
  table {{ width: 100%; border-collapse: collapse; margin-bottom: 16px; }}
  th {{ background: #eee; border: 1px solid #999; text-align: left; padding: 6px 8px; font-size: 11px; text-transform: uppercase; }}
  td {{ border: 1px solid #999; padding: 6px 8px; font-size: 12px; }}
  .notes {{ margin-top: 16px; font-size: 12px; }}
  .footer {{ margin-top: 24px; font-size: 10px; color: #555; border-top: 1px solid #999; padding-top: 8px; }}
  .no-print {{ margin-top: 16px; text-align: center; }}
  .no-print button {{ padding: 8px 16px; font-size: 12px; cursor: pointer; }}
</style>
</head>
<body>
<div class="slip">
  <div class="header">
    <div class="company">Asdale Dynamics</div>
    <div class="doc-type">Packing Slip</div>
  </div>
  <div class="meta">
    <div><strong>Order ID:</strong> {html.escape(order.order_id)}</div>
    <div><strong>Platform:</strong> {html.escape(order.platform.title())}</div>
    <div><strong>Buyer:</strong> {html.escape(order.buyer)}</div>
    <div><strong>Date:</strong> {html.escape(order.created_at or order.ship_date or "")}</div>
    <div><strong>Ship Date:</strong> {html.escape(order.ship_date or "")}</div>
  </div>
  <table>
    <thead>
      <tr>
        <th>#</th>
        <th>Item</th>
        <th>SKU</th>
        <th>Qty</th>
        <th>Condition</th>
        <th>Price</th>
      </tr>
    </thead>
    <tbody>
      {items_html}
    </tbody>
  </table>
  {notes_html}
  <div class="footer">
    Packing slip generated locally by resale-slip. No data leaves this computer.
  </div>
</div>
<div class="no-print">
  <button onclick="window.print()">Print this packing slip</button>
</div>
</body>
</html>
"""
