# STATUS

## What was built

`resale-slip` — a local-first Python CLI that generates printable packing slips and invoices for eBay and Amazon shipments, targeted at part-time resellers who currently hand-write slips or skip them.

Files in `/workspace/kilo-lab/resale-packing-slip-cli`:

- `idea.md` — quality-gate problem definition with VERDICT: BUILD
- `resale_slip/cli.py` — CLI: `order-add`, `order-list`, `slip`, `invoice`
- `resale_slip/models.py` — `Order` and `Item` data models
- `resale_slip/storage.py` — local JSON storage (`data/orders.json` by default)
- `resale_slip/slips.py` — printable HTML packing slip renderer
- `resale_slip/invoices.py` — printable HTML invoice renderer with order total
- `tests/test_storage.py`, `tests/test_templates.py`, `tests/test_cli.py` — 18 pytest tests
- `pyproject.toml` — project metadata and `resale-slip` console script entry point
- `LICENSE` — MIT License, Copyright (c) 2026 Asdale Dynamics, LLC
- `README.md` — usage instructions with copy-paste commands, credits Asdale Dynamics, LLC
- `.gitignore` — excludes `__pycache__`, `*.pyc`, local `data/` directory

No `.github/workflows`, no secrets, no API keys, no personal data. All data stays in local JSON on the user's machine.

## How to run

```bash
# Install
pip install -e .

# Add an order (repeat --item for multiple lines: title|sku|quantity|price|condition)
resale-slip order-add --platform ebay --order-id ORD-001 --buyer "Jamie Ruiz" \
  --item "The Massive AI Manual|BK-001|1|19.99|Like New" \
  --item "Ceramic Mug|MU-02|2|8.50|Good" \
  --notes "Thanks for your order!"

# List orders
resale-slip order-list

# Print a packing slip to the terminal
resale-slip slip --platform ebay --order-id ORD-001

# Write a packing slip or invoice to HTML, then open in a browser and print
resale-slip slip --platform ebay --order-id ORD-001 --out slips/ORD-001.html
resale-slip invoice --platform amazon --order-id ORD-002 --out invoices/ORD-002.html

# Use a different local storage folder
resale-slip --data-dir /path/to/storage order-list
```

Tests:

```bash
pip install pytest
pytest
```

## Verification results

- `pytest`: 18 passed (storage round-trip, duplicate rejection, slip/invoice HTML rendering, HTML escaping, missing-order error, invalid item format, invalid quantity, missing item, ship_date default, CLI add/list/render end-to-end via subprocess)
- Manual CLI run confirmed: order-add, order-list, slip `--out`, invoice `--out`, ship_date defaults to today, HTML file contents all correct
- Python 3.13.5, pytest 9.1.1

## Known gaps

- No edit/delete commands for stored orders (orders are append-only; duplicate order IDs per platform are rejected)
- No tax, shipping, or currency handling beyond item price totals
- Single JSON file storage with no concurrent-write locking
- Printing requires opening the HTML file in a browser and using the print button or Ctrl+P
- Item delimiter is `|`, so titles/SKUs containing `|` would break parsing
