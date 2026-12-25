ReceiptEdit is a free receipt maker and invoice generator. This is its official Dify integration.

# ReceiptEdit

**Author:** receiptedit
**Version:** 0.1.0
**Type:** tool
**Source repository:** https://github.com/receiptedit/dify-plugin-receiptedit
**Contact:** hello@receiptedit.com

Make receipts and invoices from a Dify chatflow, workflow or agent, and look up the right tax rate first. Powered by the [ReceiptEdit receipt maker](https://receiptedit.com/receipt-maker) and its public API.

## Tools

| Tool | What it does | API key |
| --- | --- | --- |
| Create receipt | Makes a receipt (PDF or PNG) and returns a download link that works for 24 hours | needed (free) |
| Create invoice | Makes an invoice, quote, estimate, proforma invoice, credit note, purchase order or packing slip and returns a 24 hour download link | needed (free) |
| US sales tax by ZIP or state | Combined state and local sales tax for a ZIP code (with county, city and district parts), or a state's base and average rate | not needed |
| VAT and GST rates by country | Standard, reduced and zero rates of a country, and of a province or state where they differ (for example Quebec) | not needed |

## Setup

1. Install the ReceiptEdit plugin from the Dify Marketplace.
2. Optional: get a free API key at https://receiptedit.com/account/developer (300 documents a month). In Dify, open the ReceiptEdit plugin's authorization settings and paste the key as the **ReceiptEdit API key**. The two tax lookups work without a key; Create receipt and Create invoice need one.
3. Add the tools to an agent, a chatflow or a workflow.

Connection: the plugin connects only to the fixed HTTPS endpoint https://receiptedit.com (no base URL to configure, no proxy needed). Requests time out after 60 seconds and are retried only when the API says it is busy.

## Usage

### Create receipt

Required: **Seller name** and **Items**. Write items one per line as `description; quantity; unit price`:

```
Sourdough loaf; 2; 6.50
Latte; 1; 4.75
```

or as a JSON array: `[{"description": "Latte", "quantity": 2, "unit_price": 4.75}]`.

Optional: tax rate (%), tax label, currency (ISO code such as USD or EUR), date, time, number, paid by (for example Card or Cash), tip, amount handed over, customer name, receipt type (receipt, donation receipt, rent receipt), layout (thermal or simple), language and file type (PDF or PNG).

The tool returns a text message with the download link, a link message, and JSON with `download_url`, `expires_at`, `file_name`, `format`, `document_id`, `total`, `totals` and `documents_left_this_month`.

### Create invoice

Required: **Seller name** and **Items**. Optional: buyer name, address, email, phone and tax ID, number, date, due date, valid until, tax rate, discount, shipping, notes, terms, how to pay, document type (invoice, quote, estimate, proforma invoice, credit note, purchase order, packing slip), layout (classic or modern), language and file type. Returns the same fields as Create receipt.

Any other API field (for example `qr_code`, `custom_fields` or `logo`) can go in **Extra fields (JSON)**. All fields are listed in the [OpenAPI file](https://receiptedit.com/api/v1/openapi.json).

### US sales tax by ZIP or state

Give a ZIP code (5 digits or ZIP+4) or a state (name, slug or two-letter code). Returns a short text answer and the full JSON, including `rate_pct`, the parts in `rates`, `mixed` (when a ZIP crosses a boundary) and `accuracy`.

### VAT and GST rates by country

Give a two-letter country code, and a region for a province or state where rates differ. Returns the standard, reduced and zero rates with what they apply to, the tax number label and format, and coming changes.

### Example agent prompt

> Elm Street Bakehouse in Austin, TX 78701 sold 2 sourdough loaves at $6.50, paid by card. Look up the sales tax for that ZIP code and make a receipt.

## Data and attribution

Sales tax and VAT data is free for any use with a visible link to ReceiptEdit (https://receiptedit.com). Each answer has an `attribution` field.

## Privacy

See [PRIVACY.md](PRIVACY.md) and https://receiptedit.com/privacy. The plugin stores nothing itself.

## Support

- Developer docs: https://receiptedit.com/developers
- Issues: https://github.com/receiptedit/dify-plugin-receiptedit/issues
- Email: hello@receiptedit.com
