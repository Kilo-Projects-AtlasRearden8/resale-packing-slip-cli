"""Tests for local JSON storage."""

from __future__ import annotations

import json

import pytest

from resale_slip.models import Item, Order
from resale_slip.storage import Storage


@pytest.fixture
def store(tmp_path):
    return Storage(tmp_path / "orders.json")


def test_add_and_list(store):
    order = Order(
        order_id="111-2223334",
        platform="ebay",
        buyer="Dylan Asdale",
        items=[Item(title="Test Book", sku="BK-01", quantity=2, price="12.00", condition="Good")],
        notes="Thank you!",
        created_at="2026-10-01",
        ship_date="2026-10-02",
    )
    store.add(order)
    orders = store.list()
    assert len(orders) == 1
    assert orders[0].order_id == "111-2223334"
    assert orders[0].platform == "ebay"
    assert orders[0].items[0].title == "Test Book"
    assert orders[0].subtotal() == "24.00"


def test_get_returns_none_for_missing(store):
    assert store.get("nope", "ebay") is None


def test_get_roundtrips(store):
    order = Order(
        order_id="999",
        platform="amazon",
        buyer="Buyer One",
        items=[],
        notes="",
        created_at="2026-11-01",
        ship_date="",
    )
    store.add(order)
    fetched = store.get("999", "amazon")
    assert fetched is not None
    assert fetched.buyer == "Buyer One"
    assert fetched.platform == "amazon"


def test_duplicate_order_rejected(store):
    order = Order(
        order_id="DUPE",
        platform="ebay",
        buyer="Buyer",
        items=[],
        notes="",
        created_at="2026-11-01",
        ship_date="",
    )
    store.add(order)
    with pytest.raises(ValueError):
        store.add(order)
    # Same order id on a different platform is allowed.
    other = Order(
        order_id="DUPE",
        platform="amazon",
        buyer="Buyer",
        items=[],
        notes="",
        created_at="2026-11-01",
        ship_date="",
    )
    store.add(other)
    assert len(store.list()) == 2


def test_storage_creates_parent_directory(tmp_path):
    deep = tmp_path / "nested" / "dir" / "orders.json"
    store = Storage(deep)
    store.add(
        Order(
            order_id="X",
            platform="amazon",
            buyer="B",
            items=[],
            notes="",
            created_at="2026-11-01",
            ship_date="",
        )
    )
    assert deep.exists()
    with deep.open("r", encoding="utf-8") as handle:
        data = json.load(handle)
    assert isinstance(data, list) and len(data) == 1
