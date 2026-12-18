"""Tests for HTML slip and invoice rendering."""

from __future__ import annotations

import pytest

from resale_slip.models import Item, Order
from resale_slip.invoices import invoice_html
from resale_slip.slips import packing_slip_html


def _sample_order() -> Order:
    return Order(
        order_id="EB-123",
        platform="ebay",
        buyer="Dylan Asdale",
        items=[
            Item(title="The Massive AI Manual", sku="BK-001", quantity=1, price="19.99", condition="Like New"),
            Item(title="Mug", sku="MU-02", quantity=2, price="8.50", condition="Good"),
        ],
        notes="Thanks for your order!",
        created_at="2026-10-01",
        ship_date="2026-10-02",
    )


def test_packing_slip_contains_key_fields():
    html = packing_slip_html(_sample_order())
    assert "Packing Slip" in html
    assert "EB-123" in html
    assert "Ebay" in html
    assert "Dylan Asdale" in html
    assert "The Massive AI Manual" in html
    assert "BK-001" in html
    assert "MU-02" in html
    assert "Thanks for your order!" in html
    assert "window.print()" in html
    assert "@media print" in html


def test_invoice_contains_key_fields():
    html = invoice_html(_sample_order())
    assert "Invoice" in html
    assert "EB-123" in html
    assert "Order total: 36.99" in html
    assert "19.99" in html
    assert "17.00" in html


def test_html_escapes_unsafe_input():
    order = Order(
        order_id='X<script>alert(1)</script>',
        platform="ebay",
        buyer="<b>Buyer</b>",
        items=[],
        notes="",
        created_at="2026-11-01",
        ship_date="",
    )
    html = packing_slip_html(order)
    assert "<script>" not in html
    assert "&lt;script&gt;" in html
    assert "&lt;b&gt;Buyer&lt;/b&gt;" in html


def test_empty_order_renders():
    order = Order(
        order_id="EMPTY",
        platform="amazon",
        buyer="Buyer",
        items=[],
        notes="",
        created_at="2026-11-01",
        ship_date="",
    )
    assert "No items recorded." in packing_slip_html(order)
    assert "No items recorded." in invoice_html(order)
