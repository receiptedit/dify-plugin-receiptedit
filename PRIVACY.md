# Privacy policy for the ReceiptEdit Dify plugin

The ReceiptEdit plugin itself does not collect, store or log any user data. It runs inside your Dify instance and sends requests only to the ReceiptEdit API at https://receiptedit.com.

## What is sent to ReceiptEdit

- Sales tax and VAT lookups: the ZIP code, state, country or region you give. No API key or account is sent.
- Create receipt and Create invoice: the document details you or the model fill in (seller and buyer names, addresses, email addresses, phone numbers, tax numbers, items, prices, dates and notes), and your ReceiptEdit API key as a Bearer token.

## What ReceiptEdit keeps

- The made document file is kept for 24 hours so the download link works, then it expires.
- Your API key is stored by Dify as an encrypted plugin credential. The plugin never writes it to logs or tool output.
- Nothing is shared with other third parties by the plugin.

ReceiptEdit handles all data it receives under its privacy policy: https://receiptedit.com/privacy

Questions: hello@receiptedit.com
