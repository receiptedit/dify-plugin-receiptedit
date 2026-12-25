# Plugin Submission

## Plugin information

- **Author**: receiptedit
- **Plugin name**: receiptedit
- **Version**: 0.1.0
- **Source repository**: https://github.com/receiptedit/dify-plugin-receiptedit
- **Contact**: hello@receiptedit.com

## Submission type

- [x] New plugin
- [ ] Version update

## What changed

New tool plugin for ReceiptEdit (https://receiptedit.com/receipt-maker), a free receipt maker and invoice generator. Four tools:

- Create receipt: makes a receipt PDF or PNG and returns a download link that works for 24 hours (free API key).
- Create invoice: makes an invoice, quote, estimate, proforma invoice, credit note, purchase order or packing slip and returns a 24 hour download link (free API key).
- US sales tax by ZIP or state: combined state and local rate for a ZIP code, or a state's base and average rate (no key).
- VAT and GST rates by country: standard, reduced and zero rates by country and region (no key).

The API key is optional in the provider credentials, so the two lookups work without an account.

## Risk level

- [ ] Low risk
- [x] Medium risk
- [ ] High risk

The plugin only calls the fixed, documented HTTPS API at https://receiptedit.com. It is marked medium because Create receipt and Create invoice send user-provided business contact details (names, addresses, emails) to ReceiptEdit to make the document.

## Required checks

- [x] I have read and followed the [Marketplace submission requirements](https://github.com/langgenius/dify-plugins/blob/main/docs/plugin-submission-requirements.md).
- [x] I have read and comply with the [Plugin Development Guidelines](https://docs.dify.ai/en/develop-plugin/publishing/standards/contributor-covenant-code-of-conduct).
- [ ] I tested this plugin on Dify Community Edition and Dify Cloud, or documented any limitation below.
- [x] The package contains only files needed at runtime.
- [x] The package does not contain secrets, local credentials, `.env` files, `.git` directories, virtual environments, caches, logs, or IDE files.
- [x] The package does not contain executables or bundled binaries, or I explained why they are required below.
- [x] The plugin README includes setup steps, usage instructions, required APIs or credentials, connection requirements, and the source repository link.
- [x] The plugin includes `PRIVACY.md` or a hosted privacy policy, and `manifest.yaml` references it.
- [x] All user-facing text is primarily in English, with any localized README files following the [i18n guidance](https://docs.dify.ai/en/develop-plugin/features-and-specs/plugin-types/multilingual-readme).

## Security and privacy notes

- Network: only https://receiptedit.com (declared in `manifest.yaml` under `network.domains`). No user-controlled URLs, no proxying, no file system access, no code or command execution.
- Data: Create receipt and Create invoice send the document details the user or model provides (business names, addresses, emails, phone numbers, tax numbers, items and prices) to ReceiptEdit. The made file is kept for 24 hours for the download link. The plugin stores and logs nothing itself.
- Credentials: the optional API key is a `secret-input` credential, sent only as a Bearer token to receiptedit.com and never included in tool output or error messages. Key validation sends an empty request that the API rejects before reading it, so no document is made.
- Requests use the official `receiptedit` Python client (standard library only): 60 second timeout, retries only on busy or rate limited answers, one Idempotency-Key per document.
- This is not a money-moving plugin: it makes receipt and invoice documents and looks up tax rates. It does not process charges, transfers or any financial transactions.

## Local validation

```
dify plugin package ./receiptedit -o receiptedit-0.1.0.difypkg   (dify-plugin-daemon CLI 0.6.20)
python3 validator/validate-difypkg.py receiptedit-0.1.0.difypkg --pr-body-file PR-BODY.md --output-dir report   (dify-marketplace-toolkit)
pytest tests   (19 offline tests with a stand-in API; with RECEIPTEDIT_LIVE=1, 20 including live free lookups)
```

Results:

- Packaging: `plugin packaged successfully` (19 files, 42 KB, no binaries).
- validate-difypkg.py: 0 blocking failures. Two informational warnings: the static scan found one outbound domain, receiptedit.com, which is declared in `network.domains`; and the two requirements use version ranges (`dify_plugin>=0.9.0,<0.12.0`, `receiptedit>=1.0.0,<2.0.0`) instead of exact pins.
- check-pr-body.py and check-pr-review-notes.py: passed.
- test-plugin-install.py (fresh Python 3.12 venv from requirements.txt, INSTALL_METHOD=serverless): success.
- uploader --test: packaged; security scan 1 domain, 0 undeclared, 0 vulnerability findings.
- Tool tests: 19 offline tests passed; with RECEIPTEDIT_LIVE=1, 20 passed (free live lookups, no documents made).

## Reviewer notes

- Tested locally with the Dify plugin SDK (`dify_plugin` 0.11.2) by calling each tool and the provider credential check, offline against a stand-in API and live against the free endpoints. It has not been run inside a Dify Community Edition or Dify Cloud instance yet.
- Written with help from an AI assistant; every check above was run.
