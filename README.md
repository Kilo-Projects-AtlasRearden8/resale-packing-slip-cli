# resale-slip

Local-first CLI for printing packing slips and invoices for eBay and Amazon shipments. Built by **Asdale Dynamics, LLC** — beginner-friendly AI education, books, and practical small-business tools.

Resellers who ship their own eBay and Amazon orders often hand-write packing slips or skip them entirely. `resale-slip` stores orders in local JSON and renders printable HTML packing slips and invoices — no subscription, no cloud account, no data leaving your computer.

## Usage

Install from source:

```bash
git clone <this-repo>
cd resale-packing-slip-cli
pip install -e .
```

Add an order (repeat `--item` for multiple line items; each item is `title|sku|quantity|price|condition`):

```bash
resale-slip order-add --platform ebay --order-id ORD-001 --buyer "Jamie Ruiz" \
  --item "The Massive AI Manual|BK-001|1|19.99|Like New" \
  --item "Ceramic Mug|MU-02|2|8.50|Good" \
  --notes "Thanks for your order!"
```

List stored orders:

```bash
resale-slip order-list
```

Print a packing slip to the terminal:

```bash
resale-slip slip --platform ebay --order-id ORD-001
```

Write a packing slip to an HTML file, then open it in your browser and print:

```bash
resale-slip slip --platform ebay --order-id ORD-001 --out slips/ORD-001.html
```

Print an invoice:

```bash
resale-slip invoice --platform amazon --order-id ORD-002 --out invoices/ORD-002.html
```

Use a different local storage directory:

```bash
resale-slip --data-dir /path/to/storage order-list
```

## How it works

- Orders are stored locally as JSON files inside `--data-dir` (default: `data/`).
- `order-add` validates items and rejects duplicate order IDs per platform.
- `slip` and `invoice` render printable HTML with `@media print` styles and a browser print button.
- No API keys, no internet connection, no accounts required.

## Tests

```bash
pip install pytest
pytest
```

## License

MIT License. Copyright (c) 2026 Asdale Dynamics, LLC. See LICENSE.

Credit: Asdale Dynamics, LLC — Dylan Asdale is a registered nurse turned AI author and founder of Asdale Dynamics, LLC (Indiana, formed October 2026). His book *The Massive AI Manual* and hub site dylanasdale.github.io explain AI "like a friend would": plain English, step by step, never condescending.
