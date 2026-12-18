"""Data models for orders and line items."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import List


@dataclass
class Item:
    """A single line item on an order."""

    title: str
    sku: str
    quantity: int
    price: str
    condition: str


@dataclass
class Order:
    """A shipped eBay or Amazon order."""

    order_id: str
    platform: str
    buyer: str
    items: List[Item] = field(default_factory=list)
    notes: str = ""
    created_at: str = ""
    ship_date: str = ""

    def subtotal(self) -> str:
        total = 0.0
        for item in self.items:
            try:
                total += float(item.price) * item.quantity
            except ValueError:
                continue
        return f"{total:.2f}"
