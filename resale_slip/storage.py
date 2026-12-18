"""Local JSON storage for orders."""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import List, Optional

from .models import Item, Order


class Storage:
    """Reads and writes orders to a local JSON file."""

    def __init__(self, path: str | os.PathLike[str]) -> None:
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)

    def _load(self) -> List[dict]:
        if not self.path.exists():
            return []
        with self.path.open("r", encoding="utf-8") as handle:
            data = json.load(handle)
        if not isinstance(data, list):
            return []
        return data

    def _save(self, orders: List[dict]) -> None:
        with self.path.open("w", encoding="utf-8") as handle:
            json.dump(orders, handle, indent=2)

    def add(self, order: Order) -> None:
        orders = self._load()
        for existing in orders:
            if existing.get("order_id") == order.order_id and existing.get("platform") == order.platform:
                raise ValueError(
                    f"Order {order.order_id} on {order.platform} already exists"
                )
        orders.append(self._order_to_dict(order))
        self._save(orders)

    def list(self) -> List[Order]:
        return [self._dict_to_order(item) for item in self._load()]

    def get(self, order_id: str, platform: str) -> Optional[Order]:
        for item in self._load():
            if item.get("order_id") == order_id and item.get("platform") == platform:
                return self._dict_to_order(item)
        return None

    @staticmethod
    def _order_to_dict(order: Order) -> dict:
        return {
            "order_id": order.order_id,
            "platform": order.platform,
            "buyer": order.buyer,
            "items": [
                {
                    "title": item.title,
                    "sku": item.sku,
                    "quantity": item.quantity,
                    "price": item.price,
                    "condition": item.condition,
                }
                for item in order.items
            ],
            "notes": order.notes,
            "created_at": order.created_at,
            "ship_date": order.ship_date,
        }

    @staticmethod
    def _dict_to_order(data: dict) -> Order:
        return Order(
            order_id=data.get("order_id", ""),
            platform=data.get("platform", ""),
            buyer=data.get("buyer", ""),
            items=[
                Item(
                    title=item.get("title", ""),
                    sku=item.get("sku", ""),
                    quantity=int(item.get("quantity", 1)),
                    price=item.get("price", "0.00"),
                    condition=item.get("condition", ""),
                )
                for item in data.get("items", [])
            ],
            notes=data.get("notes", ""),
            created_at=data.get("created_at", ""),
            ship_date=data.get("ship_date", ""),
        )
