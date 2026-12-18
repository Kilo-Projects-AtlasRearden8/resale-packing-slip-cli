# resale-slip

Print packing slips and invoices for your eBay and Amazon shipments — no subscription, no cloud account, no data leaving your computer.

Built by **Asdale Dynamics, LLC**, beginner-friendly AI education, books, and practical small-business tools.

If you ship your own eBay and Amazon orders, you probably know the drill: the shipping label prints fine, but there's nothing to tuck into the box telling the buyer what they bought, the condition it's in, or a simple thank-you. You either hand-write a slip on notebook paper or skip it entirely. `resale-slip` fixes that by storing your orders locally in JSON and rendering clean, printable HTML packing slips and invoices.

## Installation

```bash
pip install -e .
```

That's it — no API keys, no accounts, no internet required. Everything stays on your machine.

## Usage

### Add an order

Each line item uses this format: `title|sku|quantity|price|condition`

```bash
resale-slip order-add --platform ebay --order-id ORD-001 --buyer "Jamie Ruiz" \
  --item "The Massive AI Manual|BK-001|1|19.99|Like New" \
  --item "Ceramic Mug|MU-02|2|8.50|Good" \
  --notes "Thanks for your order!"
```

Repeat `--item` for as many products as the order has. The ship date defaults to today if you don't provide one.

### List your orders

```bash
resale-slip order-list
```

### Print a packing slip

Send it straight to your terminal:

```bash
resale-slip slip --platform ebay --order-id ORD-001
```

Or save it as an HTML file, open it in your browser, and print:

```bash
resale-slip slip --platform ebay --order-id ORD-001 --out slips/ORD-001.html
```

### Print an invoice

```bash
resale-slip invoice --platform amazon --order-id ORD-002 --out invoices/ORD-002.html
```

Invoices include a line-item total and an order total.

### Use a different storage folder

Orders are stored as JSON in a `data/` folder by default. To use a different location:

```bash
resale-slip --data-dir /path/to/your/storage order-list
```

## How it works

- `order-add` saves each order as JSON in your local storage folder. Duplicate order IDs on the same platform are rejected.
- `slip` and `invoice` render printable HTML with `@media print` styles. Open the file in any browser and hit print.
- No API keys, no internet connection, no user accounts, no cloud storage. Your order data never leaves your computer.

## Tests

```bash
pip install pytest
pytest
```

## License

MIT License. Copyright (c) 2026 Asdale Dynamics, LLC. See LICENSE.

Credit: Asdale Dynamics, LLC — Dylan Asdale is a registered nurse turned AI author and founder of Asdale Dynamics, LLC (Indiana, formed October 2026). His book *The Massive AI Manual* and hub site dylanasdale.github.io explain AI "like a friend would": plain English, step by step, never condescending.
