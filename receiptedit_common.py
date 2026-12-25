"""Shared code for the ReceiptEdit Dify tools.

ReceiptEdit is a free receipt maker and invoice generator: https://receiptedit.com/receipt-maker
All calls go to the fixed host https://receiptedit.com through the official
`receiptedit` client (standard library only, 60 second timeout, retries only on
busy or rate limited answers with one Idempotency-Key per document).
"""

from __future__ import annotations

import json
import re
import urllib.parse
from collections.abc import Mapping
from typing import Any

from receiptedit import DocumentLink, ReceiptEdit, ReceiptEditError

BASE_URL = "https://receiptedit.com"
KEY_URL = "https://receiptedit.com/account/developer"
TIMEOUT = 60
_COUNTRY_RE = re.compile(r"^[A-Za-z]{2}$")


class InputError(ValueError):
    """Input the tool can explain to the user or the model."""


def make_client(credentials: Mapping[str, Any] | None, *, max_retries: int = 2) -> ReceiptEdit:
    key = str((credentials or {}).get("api_key") or "").strip()
    return ReceiptEdit(api_key=key, base_url=BASE_URL, timeout=TIMEOUT, max_retries=max_retries)


def error_text(error: ReceiptEditError) -> str:
    text = f"ReceiptEdit API error {error.code}: {error.message}"
    if error.field:
        text += f" (field: {error.field})"
    if error.details:
        rules = "; ".join(str(item.get("message") or item) for item in error.details[:5])
        text += f" Rules: {rules}"
    if error.status in (401, 403) or error.code in ("KEY_REQUIRED", "INVALID_KEY"):
        text += f" Add a free API key from {KEY_URL} in the ReceiptEdit plugin settings."
    return text


def text_or_none(value: Any) -> str | None:
    if value is None:
        return None
    text = str(value).strip()
    return text or None


def number_or_none(value: Any, name: str) -> float | None:
    if value is None or (isinstance(value, str) and not value.strip()):
        return None
    try:
        return float(value)
    except (TypeError, ValueError) as error:
        raise InputError(f"{name} must be a number, for example 8.25.") from error


def tax_rates(client: ReceiptEdit, country: str, region: str | None) -> Any:
    code = (country or "").strip()
    if not _COUNTRY_RE.match(code):
        raise InputError('country must be a two-letter code, for example "DE", "GB" or "CA".')
    path = f"/api/v1/tax-rates/{urllib.parse.quote(code.upper(), safe='')}"
    if region:
        path += "/" + urllib.parse.quote(region, safe="")
    # receiptedit 1.0.0 has no method for /tax-rates yet; this uses the client's
    # request helper so retries and errors work the same way.
    return client._json("GET", path)


def parse_items(value: Any) -> list[dict[str, Any]]:
    """Items as a JSON array, or one item per line: description; quantity; unit price.

    A line with two parts is description; unit price (quantity 1).
    """
    if isinstance(value, list):
        raw: Any = value
    else:
        text = str(value or "").strip()
        if not text:
            raise InputError("items is required: at least one line with a description and a price.")
        if text.startswith("["):
            try:
                raw = json.loads(text)
            except ValueError as error:
                raise InputError(f"items is not valid JSON: {error}") from error
        else:
            raw = [_parse_line(line) for line in text.splitlines() if line.strip()]
    if not isinstance(raw, list) or not raw:
        raise InputError("items must be a list with at least one item.")
    items: list[dict[str, Any]] = []
    for index, entry in enumerate(raw):
        if not isinstance(entry, dict) or not entry.get("description"):
            raise InputError(f"item {index + 1} needs a description.")
        item: dict[str, Any] = {"description": str(entry["description"])}
        for key in ("quantity", "unit_price", "tax_rate", "discount"):
            if entry.get(key) not in (None, ""):
                item[key] = number_or_none(entry[key], f"item {index + 1} {key}")
        if entry.get("unit"):
            item["unit"] = str(entry["unit"])
        if "unit_price" not in item:
            raise InputError(f"item {index + 1} needs a unit_price.")
        items.append(item)
    return items


def _parse_line(line: str) -> dict[str, Any]:
    parts = [p.strip() for p in re.split(r"[;|]", line)]
    if len(parts) == 2:
        return {"description": parts[0], "quantity": 1, "unit_price": parts[1]}
    if len(parts) >= 3:
        return {"description": parts[0], "quantity": parts[1], "unit_price": parts[2]}
    raise InputError(f'Cannot read item line "{line}". Use: description; quantity; unit price')


def party(params: Mapping[str, Any], prefix: str) -> dict[str, Any] | None:
    fields = {
        "name": text_or_none(params.get(f"{prefix}_name")),
        "address": text_or_none(params.get(f"{prefix}_address")),
        "email": text_or_none(params.get(f"{prefix}_email")),
        "phone": text_or_none(params.get(f"{prefix}_phone")),
        "tax_id": text_or_none(params.get(f"{prefix}_tax_id")),
    }
    fields = {k: v for k, v in fields.items() if v is not None}
    if fields.get("address"):
        # Models often send "\n" as two characters; the API wants real line breaks.
        fields["address"] = fields["address"].replace("\\n", "\n")
    if not fields:
        return None
    if "name" not in fields:
        raise InputError(f"{prefix}_name is required when other {prefix} fields are given.")
    return fields


def extra_fields(value: Any) -> dict[str, Any]:
    text = text_or_none(value)
    if text is None:
        return {}
    try:
        data = json.loads(text)
    except ValueError as error:
        raise InputError(f"extra_fields must be a JSON object: {error}") from error
    if not isinstance(data, dict):
        raise InputError("extra_fields must be a JSON object.")
    data.pop("output", None)
    return data


def document_body(
    params: Mapping[str, Any], text_fields: tuple[str, ...], number_fields: tuple[str, ...]
) -> dict[str, Any]:
    seller = party(params, "seller")
    if seller is None:
        raise InputError("seller_name is required.")
    body: dict[str, Any] = extra_fields(params.get("extra_fields"))
    body["seller"] = seller
    buyer = party(params, "buyer")
    if buyer is not None:
        body["buyer"] = buyer
    body["items"] = parse_items(params.get("items"))
    for name in text_fields:
        value = text_or_none(params.get(name))
        if value is not None:
            body[name] = value
    for name in number_fields:
        value = number_or_none(params.get(name), name)
        if value is not None:
            body[name] = value
    if "currency" in body:
        body["currency"] = str(body["currency"]).upper()
    return body


def link_summary(link: DocumentLink) -> dict[str, Any]:
    result: dict[str, Any] = {
        "download_url": link.download_url,
        "expires_at": link.expires_at,
        "link_valid_for": "24 hours",
        "file_name": link.file_name,
        "format": link.format,
        "document_id": link.document_id,
        "total": link.total,
        "totals": link.totals,
        "documents_left_this_month": link.remaining,
    }
    return {k: v for k, v in result.items() if v not in (None, "")}
