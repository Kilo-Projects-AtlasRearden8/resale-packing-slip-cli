"""End-to-end CLI tests."""

from __future__ import annotations

import subprocess
import sys

import pytest


def run_cli(*args: str, data_dir: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, "-m", "resale_slip.cli", "--data-dir", data_dir, *args],
        capture_output=True,
        text=True,
    )


def test_order_add_and_list(tmp_path):
    data_dir = str(tmp_path / "data")
    add = run_cli(
        "order-add",
        "--platform",
        "ebay",
        "--order-id",
        "ORD-1",
        "--buyer",
        "Dylan Asdale",
        "--item",
        "AI Book|BK-1|1|19.99|Like New",
        "--notes",
        "Thanks!",
        data_dir=data_dir,
    )
    assert add.returncode == 0, add.stderr
    assert "Order ORD-1 (ebay) added for Dylan Asdale" in add.stdout

    listed = run_cli("order-list", data_dir=data_dir)
    assert listed.returncode == 0
    assert "ebay" in listed.stdout
    assert "ORD-1" in listed.stdout
    assert "Dylan Asdale" in listed.stdout


def test_duplicate_add_fails(tmp_path):
    data_dir = str(tmp_path / "data")
    run_cli(
        "order-add",
        "--platform",
        "amazon",
        "--order-id",
        "ORD-2",
        "--buyer",
        "B",
        "--item",
        "Thing|SKU-1|1|5.00|New",
        data_dir=data_dir,
    )
    second = run_cli(
        "order-add",
        "--platform",
        "amazon",
        "--order-id",
        "ORD-2",
        "--buyer",
        "B",
        "--item",
        "Thing|SKU-1|1|5.00|New",
        data_dir=data_dir,
    )
    assert second.returncode == 1
    assert "already exists" in second.stderr


def test_slip_writes_html_file(tmp_path):
    data_dir = str(tmp_path / "data")
    run_cli(
        "order-add",
        "--platform",
        "amazon",
        "--order-id",
        "ORD-3",
        "--buyer",
        "Buyer",
        "--item",
        "Widget|W-1|3|2.50|New",
        data_dir=data_dir,
    )
    out = str(tmp_path / "slip.html")
    result = run_cli("slip", "--platform", "amazon", "--order-id", "ORD-3", "--out", out, data_dir=data_dir)
    assert result.returncode == 0, result.stderr
    assert "slip.html" in result.stdout
    content = __import__("pathlib").Path(out).read_text(encoding="utf-8")
    assert "<!DOCTYPE html>" in content
    assert "Packing Slip" in content
    assert "ORD-3" in content


def test_invoice_writes_html_file(tmp_path):
    data_dir = str(tmp_path / "data")
    run_cli(
        "order-add",
        "--platform",
        "amazon",
        "--order-id",
        "ORD-4",
        "--buyer",
        "Buyer",
        "--item",
        "Widget|W-1|3|2.50|New",
        data_dir=data_dir,
    )
    out = str(tmp_path / "invoice.html")
    result = run_cli("invoice", "--platform", "amazon", "--order-id", "ORD-4", "--out", out, data_dir=data_dir)
    assert result.returncode == 0, result.stderr
    content = __import__("pathlib").Path(out).read_text(encoding="utf-8")
    assert "Invoice" in content
    assert "Order total: 7.50" in content


def test_slip_missing_order_errors(tmp_path):
    data_dir = str(tmp_path / "data")
    result = run_cli("slip", "--platform", "ebay", "--order-id", "DOESNOTEXIST", data_dir=data_dir)
    assert result.returncode == 1
    assert "not found" in result.stderr


def test_invalid_item_format_errors(tmp_path):
    data_dir = str(tmp_path / "data")
    result = run_cli(
        "order-add",
        "--platform",
        "ebay",
        "--order-id",
        "ORD-BAD",
        "--buyer",
        "B",
        "--item",
        "Not enough fields",
        data_dir=data_dir,
    )
    assert result.returncode != 0
    assert "Invalid item" in result.stderr


def test_invalid_quantity_errors(tmp_path):
    data_dir = str(tmp_path / "data")
    result = run_cli(
        "order-add",
        "--platform",
        "ebay",
        "--order-id",
        "ORD-QTY",
        "--buyer",
        "B",
        "--item",
        "Thing|SKU-1|notanumber|5.00|New",
        data_dir=data_dir,
    )
    assert result.returncode != 0
    assert "Invalid quantity" in result.stderr


def test_missing_item_errors(tmp_path):
    data_dir = str(tmp_path / "data")
    result = run_cli(
        "order-add",
        "--platform",
        "ebay",
        "--order-id",
        "ORD-NOITEM",
        "--buyer",
        "B",
        data_dir=data_dir,
    )
    assert result.returncode != 0


def test_ship_date_defaults_to_today(tmp_path):
    from datetime import date

    data_dir = str(tmp_path / "data")
    run_cli(
        "order-add",
        "--platform",
        "amazon",
        "--order-id",
        "ORD-SD",
        "--buyer",
        "B",
        "--item",
        "Thing|SKU-1|1|5.00|New",
        data_dir=data_dir,
    )
    listed = run_cli("order-list", data_dir=data_dir)
    assert listed.returncode == 0
    assert date.today().isoformat() in listed.stdout
