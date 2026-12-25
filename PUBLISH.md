# Publish the ReceiptEdit Dify plugin 0.1.0

Built, packaged and checked locally on 2026-12-26. Nothing has been published, pushed or submitted.

## How the Dify Marketplace takes plugins now (checked 2026-12-26)

- Every Marketplace plugin is a PR to `langgenius/dify-plugins` that adds exactly one `.difypkg` file at `<author>/<plugin-name>/<plugin-name>-<version>.difypkg`. CI rejects a PR that changes any other file (`check-pkg-paths.py`, rule 1). Once merged, the plugin is listed automatically.
- The author directory must match `author` in `manifest.yaml`. Ours is `receiptedit`, the same as the GitHub account `receiptedit` that opens the PR. The author may not contain `dify` or `langgenius`.
- The PR body must follow `.github/pull_request_template.md` (checked by `check-pr-body.py`). The PR title and body must be in English.
- Required in the package: `manifest.yaml` with `repo`, `contact`, `privacy`, `tags` from the fixed list; a `PRIVACY.md` file (even when `privacy` is a URL); a README with setup, usage, credentials, connection details and the source repository link; a custom icon in `_assets/`; no binaries, secrets or caches.
- Source code lives in our own repository (`repo:` in the manifest). The Marketplace PR carries only the package.

Sources:
- https://github.com/langgenius/dify-plugins (README "Publishing to Dify Marketplace")
- https://github.com/langgenius/dify-plugins/blob/main/docs/plugin-submission-requirements.md
- https://github.com/langgenius/dify-plugins/blob/main/docs/marketplace-curation-policy.md
- https://github.com/langgenius/dify-plugins/blob/main/.github/workflows/pre-check-plugin.yaml
- https://github.com/langgenius/dify-plugins/blob/main/.github/pull_request_template.md
- https://github.com/langgenius/dify-marketplace-toolkit (the validators CI runs)

Name check (2026-12-26): https://marketplace.dify.ai/api/v1/plugins/receiptedit/receiptedit answers "plugin not found", there is no `receiptedit/` folder in `langgenius/dify-plugins`, and `github.com/receiptedit/dify-plugin-receiptedit` does not exist yet.

## What is here

| Path | In the package | What |
| --- | --- | --- |
| `manifest.yaml`, `main.py`, `requirements.txt`, `pyproject.toml` | yes | Plugin `receiptedit` 0.1.0 by `receiptedit`, Python 3.12, tags `business` and `finance`, network domain `receiptedit.com` |
| `provider/` | yes | Tool provider with an optional `api_key` credential (secret input) and key check |
| `tools/` | yes | `sales_tax`, `vat_rate`, `create_receipt`, `create_invoice` (YAML and Python) |
| `receiptedit_common.py` | yes | Shared code (client, item parsing, errors) |
| `_assets/icon.svg` | yes | Vector copy of the ReceiptEdit app icon (`listings/basecamp/receiptedit.png`) |
| `README.md`, `PRIVACY.md`, `LICENSE` | yes | Marketplace page, privacy policy (links https://receiptedit.com/privacy), MIT |
| `dist/receiptedit-0.1.0.difypkg` | | The package to submit (19 files, 42 KB) |
| `tests/`, `PR-BODY.md`, `PUBLISH.md`, `.github/` | no (`.difyignore`) | Tests, the PR text, this file, CI for the source repository |

Note: https://receiptedit.com/privacy answers with a 308 redirect to https://receiptedit.com/privacy-policy. It works in a browser; switch the links to `/privacy-policy` if a reviewer asks for the final URL.

## 1. Source repository

Use the `receiptedit` GitHub account (token from the keyring, `GH_TOKEN` per command).

1. Create the public repository `receiptedit/dify-plugin-receiptedit` (this exact name is in `manifest.yaml` `repo:` and in the README). Description: "Dify plugin for ReceiptEdit, the free receipt maker and invoice generator". Homepage: `https://receiptedit.com/receipt-maker`. Topics: `dify`, `dify-plugin`, `receipt-maker`, `invoice-generator`, `sales-tax`.
2. Push this folder to `main` (`.gitignore` leaves out `dist/` and caches). The Test workflow runs ruff, the tests and the CLI packaging.
3. Create the release `v0.1.0` and attach `dist/receiptedit-0.1.0.difypkg` (the curation policy keeps older versions as GitHub releases, not in the Marketplace repository).

## 2. Marketplace PR

1. Fork https://github.com/langgenius/dify-plugins to the `receiptedit` account.
2. In the fork, on a new branch `receiptedit-0.1.0`, add exactly one file:

   ```
   receiptedit/receiptedit/receiptedit-0.1.0.difypkg
   ```

   (copy of `dist/receiptedit-0.1.0.difypkg`; nothing else in the PR).
3. Commit message: `Add ReceiptEdit plugin 0.1.0`
4. Open the PR against `langgenius/dify-plugins` `main`.
   - Title: `Add ReceiptEdit plugin 0.1.0 (receipt maker, invoice generator, sales tax and VAT rates)`
   - Body: paste `PR-BODY.md` exactly (it follows the required template; `check-pr-body.py` and `check-pr-review-notes.py` pass on it locally). Before pasting, if you install the plugin in a Dify instance first (step 3), tick "I tested this plugin on Dify Community Edition and Dify Cloud" and remove the matching sentence under Reviewer notes.
5. Wait for "Pre Check Plugin". Every check it runs was run locally with the same toolkit and passed (see below), except the Marketplace version lookup, which needs the live PR. Reply to reviewer questions in the PR.

## 3. Recommended before the PR: one real Dify test

The PR template asks for a test on Dify Community Edition and Dify Cloud. To do it without publishing:

1. In Dify Cloud (or a self-hosted Dify 1.14 or newer): Plugins > Install plugin > Local package file > upload `dist/receiptedit-0.1.0.difypkg`. Self-hosted instances may need `FORCE_VERIFYING_SIGNATURE=false` for unsigned local packages.
2. Run "US sales tax by ZIP or state" with ZIP 98101 (no key). Then add a ReceiptEdit API key under Authorize and run "Create receipt" once with `Sourdough loaf; 2; 6.50`.
3. Then tick the test box in the PR body.

## Local results (2026-12-26)

- `dify plugin package` (dify-plugin-daemon CLI 0.6.20, darwin arm64 release binary, no install needed): packaged, 19 files.
- `validate-difypkg.py` from `langgenius/dify-marketplace-toolkit` (Python 3.12, with `--pr-body-file PR-BODY.md`): 0 blocking failures; 2 informational warnings (one outbound domain, receiptedit.com, declared in `network.domains`; version ranges instead of exact pins, so no OSV lookup).
- `check-pr-body.py`, `check-pr-review-notes.py`: passed. `check-pkg-paths.py` with the planned PR file list: passed.
- `test-plugin-install.py` in a fresh venv from `requirements.txt` (dify_plugin 0.11.2, serverless mode on 127.0.0.1:8080): success.
- `uploader --test`: packaged; security scan 1 domain, 0 undeclared, 0 vulnerability findings.
- `pytest tests`: 19 passed offline (stand-in API); with `RECEIPTEDIT_LIVE=1` 20 passed (free lookups against https://receiptedit.com, no documents made). A live check of the provider with a fake key was rejected as expected.
- `ruff check`: clean.
- Not done: running the plugin inside a Dify instance (needs an account or a local Dify install).
