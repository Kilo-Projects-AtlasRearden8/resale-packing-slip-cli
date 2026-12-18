"""Command-line interface for resale-slip."""

from __future__ import annotations

import argparse
import sys
from datetime import date
from typing import List, Optional

from .models import Item, Order
from .slips import packing_slip_html
from .invoices import invoice_html
from .storage import Storage

VALID_PLATFORMS = ("ebay", "amazon")


def _parse_items(item_strings: List[str]) -> List[Item]:
    items: List[Item] = []
    for entry in item_strings:
        parts = entry.split("|")
        if len(parts) != 5:
            raise SystemExit(
                f"Invalid item '{entry}'. Use title|sku|quantity|price|condition"
            )
        title, sku, quantity, price, condition = parts
        try:
            quantity_int = int(quantity)
        except ValueError:
            raise SystemExit(f"Invalid quantity '{quantity}' in item '{entry}'")
        items.append(
            Item(
                title=title,
                sku=sku,
                quantity=quantity_int,
                price=price,
                condition=condition,
            )
        )
    return items


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="resale-slip",
        description="Local-first CLI for printing eBay and Amazon packing slips and invoices.",
    )
    parser.add_argument(
        "--data-dir",
        default="data",
        help="Directory for local JSON storage (default: data)",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    add_order = sub.add_parser("order-add", help="Add a new order")
    add_order.add_argument("--platform", required=True, choices=VALID_PLATFORMS)
    add_order.add_argument("--order-id", required=True)
    add_order.add_argument("--buyer", required=True)
    add_order.add_argument(
        "--item",
        action="append",
        default=[],
        help="Line item as title|sku|quantity|price|condition (repeatable)",
    )
    add_order.add_argument("--notes", default="")
    add_order.add_argument("--ship-date", default="")
    add_order.add_argument("--created-at", default="")

    sub.add_parser("order-list", help="List stored orders")

    show_slip = sub.add_parser("slip", help="Print a packing slip as HTML")
    show_slip.add_argument("--platform", required=True, choices=VALID_PLATFORMS)
    show_slip.add_argument("--order-id", required=True)
    show_slip.add_argument("--out", default="", help="Write HTML to this file instead of stdout")

    show_invoice = sub.add_parser("invoice", help="Print an invoice as HTML")
    show_invoice.add_argument("--platform", required=True, choices=VALID_PLATFORMS)
    show_invoice.add_argument("--order-id", required=True)
    show_invoice.add_argument("--out", default="", help="Write HTML to this file instead of stdout")

    return parser


def main(argv: Optional[List[str]] = None) -> int:
    parser = _build_parser()
    args = parser.parse_args(argv)
    storage = Storage(args.data_dir)

    if args.command == "order-add":
        if args.platform not in VALID_PLATFORMS:
            parser.error(f"Unknown platform: {args.platform}")
        items = _parse_items(args.item)
        if not items:
            parser.error("At least one --item is required")
        order = Order(
            order_id=args.order_id,
            platform=args.platform,
            buyer=args.buyer,
            items=items,
            notes=args.notes,
            created_at=args.created_at or date.today().isoformat(),
            ship_date=args.ship_date or date.today().isoformat(),
        )
        try:
            storage.add(order)
        except ValueError as exc:
            print(f"Error: {exc}", file=sys.stderr)
            return 1
        print(f"Order {args.order_id} ({args.platform}) added for {args.buyer}")
        return 0

    if args.command == "order-list":
        orders = storage.list()
        if not orders:
            print("No orders stored.")
            return 0
        for order in orders:
            item_summary = ", ".join(f"{i.quantity}x {i.title}" for i in order.items) or "no items"
            print(
                f"{order.platform}\t{order.order_id}\t{order.buyer}\t{item_summary}\t{order.created_at}"
            )
        return 0

    if args.command in ("slip", "invoice"):
        order = storage.get(args.order_id, args.platform)
        if order is None:
            print(f"Order {args.order_id} on {args.platform} not found", file=sys.stderr)
            return 1
        html_output = packing_slip_html(order) if args.command == "slip" else invoice_html(order)
        if args.out:
            with open(args.out, "w", encoding="utf-8") as handle:
                handle.write(html_output)
            print(f"Wrote {args.out}")
        else:
            sys.stdout.write(html_output)
        return 0

    parser.print_help()
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
